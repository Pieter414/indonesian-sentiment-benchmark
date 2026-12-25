"""Frozen Track B public evaluation. Only the explicitly budgeted run predicts."""

import argparse
import json
import math
import multiprocessing as mp
import os
import subprocess
from dataclasses import replace
from multiprocessing.connection import wait
from pathlib import Path
from time import monotonic

from . import benchmark, two_stage
from .adapters.sklearn_classifier import Classical
from .adapters.track_b import predict
from .artifacts import digest, fingerprint, write_json
from .datasets.loaders import prepare
from .evaluation.seed_statistics import analyze
from .fieldwork import record
from .public_layers import Rules, markers, save_report
from .registry import load_config
from .reporting import number
from .schemas import LABELS, Prediction
from .training import classical, final, pilots, preflight
from .training import public_check as check
from .training.public_check import CHECKS, ROOT, read

QUESTIONS = Path("private/evaluation/questions-v1/prepared/spec.json")
QUESTIONS_SHA = "882305ce138f1c8f23c8850a09ff4aac6ac0ebbdffad0aa7a9368d3068ae42f8"
CHECKS_SHA = "8e7a79e64cbd94ac3f9b931baecc7c6f9b391d46f9a68c9fb41e6ebcda094611"
EXECUTION = ROOT / "execution"


def inventory():
    """Prove exact reuse by source, ID and text. Keep each split's own gold and groups."""
    previous = read(QUESTIONS)
    rules = load_config("benchmarks", "public-layers", Rules)
    configs = benchmark.experiments(benchmark.suite())
    if (
        digest(previous) != QUESTIONS_SHA
        or configs.keys() != previous["runs"].keys()
        or digest(previous["marker_rules"]) != digest(rules.model_dump())
    ):
        raise ValueError("Changed question inventory")
    official, cohorts, runs = {}, {}, {}
    for key, config in configs.items():
        _, _, protocol, source = key.split("-")
        actual, dataset = benchmark.resolve_reference(key)
        inputs, gold = prepare(dataset)
        pop = two_stage._population(key, dataset, rules, {})
        scoring = config.scoring.model_dump(mode="json")
        if actual != config or digest({**pop.specification(), "scoring": scoring}) != digest(
            previous["runs"][key]
        ):
            raise ValueError(f"{key}: population, question markers or scoring changed")
        flags = markers(inputs, rules)
        pop = replace(pop, partitions=dict(pop.partitions))
        for lang in sorted({r.language for r in gold}):
            local = {r.example_id: flags[r.example_id] for r in gold if r.language == lang}
            pop.partitions[f"{lang}:short_vs_long"] = {
                k: int(f["long"]) for k, f in local.items() if f["short"] or f["long"]
            }
            if lang == "ind":
                pop.partitions["ind:contrast_marker"] = {
                    k: int(not f["contrast_marker"]) for k, f in local.items()
                }
        name = f"{protocol}-{source}"
        if protocol == "official":
            official[source] = inputs
        cohorts[name] = (pop, gold, config.scoring)
        runs[name] = {**pop.specification(), "scoring": scoring}
    for source, inputs in official.items():
        index = {r.example_id: r for r in inputs}
        pop, gold, _ = cohorts[f"controlled-{source}"]
        if (
            len(index) != len(inputs)
            or any(r.example_id not in index for r in gold)
            or digest([index[r.example_id].model_dump() for r in gold]) != pop.inputs
        ):
            raise ValueError(f"{source}: controlled inputs differ from official inputs")
    return runs, official, cohorts


def readiness():
    cfg, policy = preflight.plan(), check.config()
    schedule = check.final_inventory(cfg, policy)
    runtime = pilots.runtime()
    protocol = read(CHECKS / "protocol.json")
    completed = read(CHECKS / "completed.json")
    if digest(completed) != CHECKS_SHA or digest(protocol) != completed["protocol"]:
        raise ValueError("Unverified readiness revision")
    baseline = read(CHECKS / "classical.json")
    checks = {n: read(CHECKS / "validation" / f"{n}.json") for n in schedule["runs"]}
    subprocess.run(
        [
            "git",
            "diff",
            "--quiet",
            protocol["runtime"]["revision"],
            "HEAD",
            "--",
            "src/sentbench/adapters",
            "src/sentbench/training",
            "scripts/track-b-classical.txt",
            "uv.lock",
            "pyproject.toml",
        ],
        check=True,
    )
    if (
        protocol["config"] != policy
        or protocol["training"] != digest(cfg)
        or protocol["runtime"] | {"revision": runtime["revision"]} != runtime
        or protocol["dependencies"] != classical.environment()
        or completed["checks"] != digest(checks)
        or completed["classical"] != digest(baseline)
        or baseline["sha256"] != pilots.sha256(CHECKS / "classical.npz")
        or [r["C"] for r in baseline["trials"]] != policy["lexical"]["strengths"]
        or baseline["selected_C"]
        != max(baseline["trials"], key=lambda r: (r["macro_f1"], -r["C"]))["C"]
        or baseline["models"]["B01"]["metrics"]["macro_f1"]
        != max(r["macro_f1"] for r in baseline["trials"])
    ):
        raise ValueError("Changed readiness record or dependencies")
    _, dev = pilots.supervision(cfg["freeze"])
    for code in ("B00", "B01"):
        rows = read(CHECKS / f"{code}.json")
        info = baseline["models"][code]
        if (
            digest(rows) != info["predictions"]
            or digest(pilots.score(dev[1], rows)) != digest(info["metrics"])
            or not 0 <= info["reload_delta"] <= 1e-12
        ):
            raise ValueError("Classical validation replay mismatch")
    for name, r in checks.items():
        path = final.RUNS / name / schedule["runs"][name]["code"]
        if (
            r["checkpoint"] != read(path / "report.json")["checkpoint"]
            or not 0 <= r["max_delta"] <= policy["reload_atol"]
            or r["validation"] != len(dev[0])
            or r["stress_rows"] != cfg["micro_batch"] * policy["synthetic_batches"]
            or r["peak_bytes"] <= 0
        ):
            raise ValueError(f"{name}: invalid checkpoint verification")
    if len({r["checkpoint"] for r in checks.values()}) != len(checks):
        raise ValueError("Repeated checkpoint")
    return (
        cfg,
        checks,
        {
            "runtime": runtime,
            "policy": policy,
            "readiness": completed,
            "classical": baseline["sha256"],
            "dependencies": protocol["dependencies"],
            "checkpoints": {n: r["checkpoint"] for n, r in checks.items()},
        },
    )


def specification(runs, inputs):
    cfg, checks, identity = readiness()
    families = check.families()
    count = sum(map(len, families.values()))
    rows = sum(map(len, inputs.values()))
    return {
        **identity,
        "track": "B",
        "families": families,
        "runs": runs,
        "questions": QUESTIONS_SHA,
        "markers": load_config("benchmarks", "public-layers", Rules).model_dump(mode="json"),
        "inference": {
            "device": "cuda",
            "precision": "float32",
            "length": cfg["length"],
            "batch": cfg["micro_batch"],
            "labels": list(LABELS),
            "retry": False,
        },
        "physical_predictions": rows * count,
        "logical_predictions": sum(r["support"]["eligible"] for r in runs.values()) * count,
        "budget": check.estimate(checks, rows, identity["policy"]["reserve_fraction"]),
    }


def snapshot(name, adapter, inputs, lane, spec):
    folder = EXECUTION / name
    folder.mkdir(mode=0o700)
    write_json(folder / "reservation.json", {"spec": spec, "name": name, "device": lane})
    results = {}
    for source, rows in inputs.items():
        try:
            index = predict(name, adapter, rows)
        except Exception as error:
            write_json(
                folder / "failure.json",
                {"source": source, "requested": len(rows), "error": type(error).__name__},
            )
            raise
        write_json(folder / f"{source}.json", [p.model_dump() for p in index.values()])
        results[source] = {
            "sha256": fingerprint(list(index.values())),
            "requested": len(rows),
            "successful": len(index),
            "missing": 0,
            "failed": 0,
        }
    write_json(folder / "completed.json", results)


def gpu_queue(index, plan, inputs, stop):
    os.environ.update(
        CUDA_VISIBLE_DEVICES=str(index),
        OMP_NUM_THREADS="2",
        HF_HUB_OFFLINE="1",
        TRANSFORMERS_OFFLINE="1",
    )
    try:
        gpu = preflight.gpu()
        if gpu != plan["readiness"]["gpu"] | {"index": str(index)}:
            raise ValueError("Unexpected GPU environment")
        cfg = preflight.plan()
        for name in plan["budget"]["queues"][index]:
            if stop.is_set():
                return
            adapter = check.checkpoint(name, cfg, plan["checkpoints"][name])
            snapshot(name, adapter, inputs, index, digest(plan))
            del adapter
            print(index, name, "completed", flush=True)
    except BaseException:
        stop.set()
        raise


def dispatch(plan, inputs, approval, hours):
    if (
        approval != digest(plan)
        or hours is None
        or not math.isfinite(hours)
        or hours != plan["budget"]["recommended_hours"]
    ):
        raise ValueError(
            "Require explicit approval of the prepared specification and exact allowance"
        )
    EXECUTION.mkdir(mode=0o700)
    write_json(EXECUTION / "authorization.json", {"spec": approval, "hours": hours})
    for code in ("B00", "B01"):
        adapter = Classical(CHECKS / "classical.npz", plan["policy"]["lexical"], code)
        snapshot(code, adapter, inputs, "cpu", approval)
    context = mp.get_context("spawn")
    stop = context.Event()
    start = monotonic()
    deadline = start + hours * 1800 - 10
    running = {}
    times = {}
    try:
        for i in range(2):
            if stop.is_set():
                raise RuntimeError("GPU queue failed during startup")
            worker = context.Process(target=gpu_queue, args=(i, plan, inputs, stop))
            worker.start()
            running[worker.sentinel] = (i, worker)
        while running:
            ready = wait(list(running), timeout=max(0, deadline - monotonic()))
            if not ready:
                raise TimeoutError("Public GPU allowance exhausted")
            for key in ready:
                i, worker = running.pop(key)
                worker.join()
                times[str(i)] = monotonic() - start
                if worker.exitcode or stop.is_set():
                    raise RuntimeError("Interrupted GPU queue; preserve partial results")
    finally:
        stop.set()
        for _, worker in running.values():
            if worker.is_alive():
                worker.kill()
            worker.join()
        write_json(
            EXECUTION / "timing.json", {"completed_seconds": times, "elapsed": monotonic() - start}
        )
    return completion(plan, inputs, create=True)


def completion(plan, inputs, *, create=False):
    spec = digest(plan)
    budget_approval = read(EXECUTION / "authorization.json")
    timing = read(EXECUTION / "timing.json")
    times = timing["completed_seconds"]
    if (
        budget_approval != {"spec": spec, "hours": plan["budget"]["recommended_hours"]}
        or set(times) != {"0", "1"}
        or not 0
        < min(times.values())
        <= max(times.values())
        <= timing["elapsed"]
        <= budget_approval["hours"] * 1800
    ):
        raise ValueError("Incomplete or over-budget execution")
    devices = {"B00": "cpu", "B01": "cpu"}
    for lane, queue in enumerate(plan["budget"]["queues"]):
        devices.update(dict.fromkeys(queue, lane))
    if (
        set(devices) != {name for names in plan["families"].values() for name in names}
        or {p.name for p in EXECUTION.iterdir() if p.is_dir()} != devices.keys()
    ):
        raise ValueError("Incomplete execution inventory")
    reports = {}
    for name, lane in devices.items():
        path = EXECUTION / name
        if (
            path.is_symlink()
            or (path / "failure.json").exists()
            or read(path / "reservation.json") != {"spec": spec, "name": name, "device": lane}
        ):
            raise ValueError("Unreserved or reassigned model")
        reports[name] = read(path / "completed.json")
        if reports[name].keys() != inputs.keys():
            raise ValueError("Missing population")
    result = {"spec": spec, "timing": timing, "reports": reports}
    if create:
        for source, rows in inputs.items():
            restore(source, rows, result, plan["inference"]["length"])
    record(ROOT, "completed", {"summary": result}, create=create)
    return result


def restore(source, inputs, summary, limit):
    ids = {r.example_id for r in inputs}
    systems = {}
    for name, report in summary["reports"].items():
        rows = [Prediction.model_validate(p) for p in read(EXECUTION / name / f"{source}.json")]
        index = {p.example_id: p for p in rows}
        if (
            len(rows) != len(ids)
            or index.keys() != ids
            or report[source]
            != {
                "sha256": fingerprint(rows),
                "requested": len(ids),
                "successful": len(ids),
                "missing": 0,
                "failed": 0,
            }
            or any(
                p.model != name
                or p.status != "ok"
                or len(p.probabilities) != len(LABELS)
                or p.label != LABELS[p.probabilities.index(max(p.probabilities))]
                or p.token_count is None
                or p.truncated != ("-" in name and p.token_count > limit)
                for p in rows
            )
        ):
            raise ValueError(f"{name}: prediction identity or coverage mismatch")
        systems[name] = index
    return systems


def render(result):
    lines = [
        "# Track B · descriptive public evaluation",
        "",
        "Macro-F1 by fitted seed, arithmetic mean and sample SD. Baselines have one fit.",
        "Official and controlled rows overlap. Question markers are surface cues.",
        "Controlled NusaX has only three positive groups. Interpret descriptively.",
        "",
    ]
    for name, run in result["runs"].items():
        for rule, tables in run["original"].items():
            lines.extend(
                [
                    f"## {name} · {rule}",
                    "",
                    "| Family | Single fit or seeds 13, 37, 71 | Mean | SD |",
                    "|---|---|---:|---:|",
                ]
            )
            for code, scores in tables["pooled"]["families"].items():
                m = scores["macro_f1"]
                lines.append(
                    f"| {code} | {', '.join(map(number, m['values']))} | {number(m['mean'])} | {number(m['sd'])} |"
                )
            lines.append("")
    return "\n".join(lines)


def replay(plan, inputs, cohorts, verify):
    summary = completion(plan, inputs)
    results = {
        "track": "B",
        "analysis": "exploratory",
        "spec": digest(plan),
        "execution": digest(summary),
        "runs": {},
    }
    for source, rows in inputs.items():
        systems = restore(source, rows, summary, plan["inference"]["length"])
        for protocol in ("official", "controlled"):
            name = f"{protocol}-{source}"
            pop, gold, settings = cohorts[name]
            subset = {
                key: {r.example_id: index[r.example_id] for r in gold}
                for key, index in systems.items()
            }
            results["runs"][name] = analyze(pop, gold, subset, plan["families"], settings)
    if verify and not (ROOT / "scored").is_dir():
        raise ValueError("Score once before verification")
    save_report(ROOT / "scored", results, render(results))
    return {"sha256": digest(results), "populations": len(results["runs"])}


def run(action, approval=None, hours=None):
    check.safe_root()
    if action not in ("prepare", "run", "score", "verify") or EXECUTION.is_symlink():
        raise ValueError("Invalid public evaluation action or directory")
    runs, inputs, cohorts = inventory()
    if action in ("score", "verify"):
        plan = read(ROOT / "prepared/spec.json")
        if digest(runs) != digest(plan["runs"]) or plan["families"] != check.families():
            raise ValueError("Changed frozen populations or roster")
        return replay(plan, inputs, cohorts, action == "verify")
    if EXECUTION.exists():
        raise ValueError("Execution already reserved; no automatic retries")
    plan = specification(runs, inputs)
    record(ROOT, "prepared", {"spec": plan}, create=action == "prepare")
    if action == "prepare":
        return {
            "spec": digest(plan),
            "populations": len(runs),
            "checkpoints": len(plan["checkpoints"]),
            **{k: plan[k] for k in ("physical_predictions", "logical_predictions", "budget")},
        }
    completed = dispatch(plan, inputs, approval, hours)
    return {"execution": digest(completed), "timing": completed["timing"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    for cmd in ("prepare", "score", "verify"):
        actions.add_parser(cmd)
    launch = actions.add_parser("run")
    launch.add_argument("--approved-spec", required=True)
    launch.add_argument("--hours", type=float, required=True)
    args = parser.parse_args()
    os.umask(0o077)
    if os.environ.get("CUDA_VISIBLE_DEVICES") != "" or os.environ.get("HF_HUB_OFFLINE") != "1":
        raise ValueError("Hide CUDA in the parent and disable Hub access")
    print(
        json.dumps(
            run(args.action, getattr(args, "approved_spec", None), getattr(args, "hours", None)),
            indent=2,
        )
    )
