"""Fixed-setting Track B retraining and model-free validation replay."""

import argparse
import json
import math
import os
import subprocess
import sys
import tomllib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean, median, stdev
from threading import Event
from time import monotonic

from ..artifacts import digest, write_json
from ..roster import catalog
from . import pilots, preflight, search

ROOT = Path("private/training/track-b-final-v1")
RUNS = ROOT / "runs"


def read(path):
    return json.loads(path.read_bytes())


def make_schedule(cfg, pins, selection, reports, seconds):
    grid = search.matrix(cfg)
    if (
        pins["name"] != ROOT.name
        or pins["seeds"] != catalog()["training"]["encoders"]["final_seeds"]
        or digest(cfg) != pins["search_plan"]
        or digest(selection) != pins["selection"]
        or digest(reports) != pins["reports"]
        or reports.keys() != grid.keys()
    ):
        raise ValueError("Final seeds or verified search inputs changed")
    winners = search.choose(cfg, {name: r["history"] for name, r in reports.items()})
    if winners != selection["winners"]:
        raise ValueError("Selected settings differ from the search histories")
    runs = {}
    costs = {}
    for code, row in winners.items():
        rate, epoch = row["learning_rate"], row["epoch"]
        source = reports[search.trial_id(code, rate)]
        times = [seconds[n] for n, (c, _) in grid.items() if c == code]
        if not all(math.isfinite(t) and t > 0 for t in times):
            raise ValueError("Invalid search timing")
        for seed in pins["seeds"]:
            name = f"{code}-{seed}"
            runs[name] = {
                "code": code,
                "seed": seed,
                "learning_rate": rate,
                "epoch": epoch,
                "train": source["train"],
                "validation": source["validation"],
                "device": source["gpu"]["device"],
                "cuda": source["gpu"]["cuda"],
            }
            costs[name] = (
                median(times) * epoch / cfg["epochs"],
                max(times) * epoch / cfg["epochs"],
            )
    queues = [[], []]
    loads = [0.0, 0.0]
    for name in sorted(runs, key=lambda k: -costs[k][1]):
        index = loads.index(min(loads))
        queues[index].append(name)
        loads[index] += costs[name][1]
    return {
        "pins": pins,
        "runs": runs,
        "queues": queues,
        "estimated_hours": sum(t[0] for t in costs.values()) / 3600,
        "recommended_hours": math.ceil(max(loads) * 2 * (1 + cfg["reserve_fraction"]) / 360) / 10,
    }


def prepare():
    cfg = preflight.plan()
    pins = tomllib.loads(Path("configs/benchmarks/track-b-final.toml").read_text())
    info = pilots.runtime()
    checks, budget = preflight.readiness(cfg)
    selection = read(search.ROOT / "selection.json")
    if selection["budget"] != digest(budget) or any(
        r["runtime"] | {"revision": info["revision"]} != info for r in checks.values()
    ):
        raise ValueError("Search environment changed")
    pilots.supervision(cfg["freeze"])
    reports = {}
    seconds = {}
    for name in search.matrix(cfg):
        reports[name] = read(search.ROOT / "trials" / name / "report.json")
        seconds[name] = read(search.ROOT / "dispatch" / f"{name}.json")["seconds"]
    schedule = make_schedule(cfg, pins, selection, reports, seconds)
    schedule["runtime"] = info
    ROOT.mkdir(parents=True, mode=0o700)
    write_json(ROOT / "prepared.json", schedule)
    return {
        "spec": digest(schedule),
        "runs": len(schedule["runs"]),
        "epochs": sum(r["epoch"] for r in schedule["runs"].values()),
        **{k: schedule[k] for k in ("queues", "estimated_hours", "recommended_hours")},
    }


def checked_plan(spec):
    schedule = read(ROOT / "prepared.json")
    cfg = preflight.plan()
    if (
        digest(schedule) != spec
        or schedule["runtime"] != pilots.runtime()
        or digest(cfg) != schedule["pins"]["search_plan"]
        or digest(read(search.ROOT / "selection.json")) != schedule["pins"]["selection"]
    ):
        raise ValueError("Use the prepared final run revision and settings")
    return cfg, schedule


def verify(folder, gold, spec, run, cfg):
    report = pilots.replay(folder, gold, spec)
    updates = math.ceil(pilots.SIZES["train"] / cfg["effective_batch"])
    horizon = updates * cfg["epochs"]
    if (
        read(folder / "settings.json") != run
        or folder.name != run["code"]
        or any(report[k] != run[k] for k in ("seed", "epoch", "learning_rate"))
        or report["steps"] != updates * run["epoch"]
        or report["schedule_steps"] != horizon
        or report["warmup_steps"] != math.ceil(cfg["warmup"] * horizon)
        or report["examples"] != pilots.SIZES["train"] * run["epoch"]
        or report["train"] != run["train"]
        or report["validation"] != run["validation"]
        or not 0 <= report["max_reload_delta"] <= 1e-6
        or report["checkpoint"] != pilots.sha256(folder / "model.safetensors")
    ):
        raise ValueError("Final checkpoint, tokenization or schedule mismatch")
    return report


def train(name, spec):
    import torch

    from .encoders import load, train_fixed

    cfg, schedule = checked_plan(spec)
    run = schedule["runs"][name]
    index = int(os.environ["CUDA_VISIBLE_DEVICES"])
    reservation = read(RUNS / name / "reservation.json")
    if (
        read(ROOT / "authorization.json")["spec"] != spec
        or name not in schedule["queues"][index]
        or reservation != {"name": name, "spec": spec, "gpu": index}
        or preflight.gpu() != {"index": str(index), "device": run["device"], "cuda": run["cuda"]}
    ):
        raise ValueError("Unreserved final run or incompatible GPU")
    folder = RUNS / name / run["code"]
    folder.mkdir(mode=0o700)
    write_json(folder / "settings.json", run)
    train_split, dev = pilots.supervision(cfg["freeze"])
    settings = {**cfg, "seed": run["seed"], "learning_rate": run["learning_rate"]}
    torch.manual_seed(run["seed"])
    tokenizer, model = load(run["code"], settings)
    device = torch.device("cuda")
    train_fixed(
        folder,
        tokenizer,
        model.to(device),
        settings,
        train_split,
        dev,
        run["train"],
        spec,
        device,
        stop_after=run["epoch"],
    )
    report = verify(folder, dev[1], spec, run, cfg)
    write_json(folder / "completed.json", digest(report))


def worker(index, queue, spec, deadline, stop):
    env = dict(
        os.environ,
        CUDA_VISIBLE_DEVICES=str(index),
        HF_HUB_OFFLINE="1",
        TRANSFORMERS_OFFLINE="1",
        OMP_NUM_THREADS="2",
    )
    for name in queue:
        if stop.is_set():
            return
        start = monotonic()
        path = RUNS / name
        try:
            if start >= deadline:
                raise TimeoutError("Final-seed GPU budget exhausted")
            path.mkdir(mode=0o700)
            write_json(path / "reservation.json", {"name": name, "spec": spec, "gpu": index})
            print(index, name, "started", flush=True)
            with (path / "output.log").open("x") as log:
                subprocess.run(
                    [sys.executable, "-m", "sentbench.training.final", "worker", name, spec],
                    env=env,
                    stdout=log,
                    stderr=subprocess.STDOUT,
                    timeout=deadline - monotonic(),
                    check=True,
                )
            folder = path / name.split("-")[0]
            if read(folder / "completed.json") != digest(read(folder / "report.json")):
                raise ValueError("Incomplete final run")
            elapsed = monotonic() - start
            write_json(path / "seconds.json", elapsed)
            print(index, name, "verified", round(elapsed, 2), flush=True)
        except BaseException as exc:
            stop.set()
            write_json(
                ROOT / f"failure-{index}.json",
                {
                    "name": name,
                    "error": type(exc).__name__,
                    "seconds": monotonic() - start,
                },
            )
            raise


def dispatch(spec, hours):
    cfg, schedule = checked_plan(spec)
    if not math.isfinite(hours) or hours < schedule["recommended_hours"]:
        raise ValueError("Require an approved final-seed budget covering both queues")
    pilots.supervision(cfg["freeze"])
    RUNS.mkdir(mode=0o700)
    write_json(ROOT / "authorization.json", {"spec": spec, "hours": hours})
    start = monotonic()
    deadline = start + hours * 1800 - 10
    stop = Event()
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [
            pool.submit(worker, i, q, spec, deadline, stop)
            for i, q in enumerate(schedule["queues"])
        ]
        for job in jobs:
            job.result()
    elapsed = monotonic() - start
    summary = replay()
    summary["elapsed_seconds"] = elapsed
    write_json(ROOT / "summary.json", summary)
    return summary


def replay():
    auth = read(ROOT / "authorization.json")
    spec = auth["spec"]
    schedule = read(ROOT / "prepared.json")
    cfg = preflight.plan()
    if digest(schedule) != spec or digest(cfg) != schedule["pins"]["search_plan"]:
        raise ValueError("Changed final-seed specification")
    if {p.name for p in RUNS.iterdir()} != set(schedule["runs"]):
        raise ValueError("Incomplete final-seed inventory")
    _, dev = pilots.supervision(cfg["freeze"])
    reports = {}
    usage = [0.0, 0.0]
    for index, queue in enumerate(schedule["queues"]):
        for name in queue:
            run = schedule["runs"][name]
            path = RUNS / name
            folder = path / run["code"]
            report = verify(folder, dev[1], spec, run, cfg)
            seconds = read(path / "seconds.json")
            if (
                read(path / "reservation.json") != {"name": name, "spec": spec, "gpu": index}
                or read(folder / "completed.json") != digest(report)
                or not 0 < report["training_seconds"] <= seconds
            ):
                raise ValueError(f"Invalid final execution record: {name}")
            reports[name] = report
            usage[index] += seconds
    if len(reports) != 21 or sum(usage) > auth["hours"] * 3600:
        raise ValueError("Incomplete or over-budget final training")
    scores = {}
    for code in preflight.CODES:
        values = [reports[f"{code}-{s}"]["metrics"]["macro_f1"] for s in schedule["pins"]["seeds"]]
        scores[code] = {"values": values, "mean": mean(values), "sd": stdev(values)}
    return {"spec": spec, "reports": digest(reports), "gpu_seconds": usage, "scores": scores}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("prepare")
    commands.add_parser("replay")
    launcher = commands.add_parser("dispatch")
    launcher.add_argument("--spec", required=True)
    launcher.add_argument("--hours", required=True, type=float)
    child = commands.add_parser("worker")
    child.add_argument("name")
    child.add_argument("spec")
    args = parser.parse_args()
    os.umask(0o077)
    if any(p.is_symlink() for p in (ROOT.parent.parent, ROOT.parent, ROOT, RUNS)):
        raise ValueError("Use an isolated final-seed output directory")
    if args.action == "worker":
        train(args.name, args.spec)
        return
    if args.action == "prepare":
        result = prepare()
    elif args.action == "dispatch":
        result = dispatch(args.spec, args.hours)
    else:
        result = replay()
        saved = read(ROOT / "summary.json")
        result["elapsed_seconds"] = saved["elapsed_seconds"]
        if result != saved:
            raise ValueError("Final-seed summary changed")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
