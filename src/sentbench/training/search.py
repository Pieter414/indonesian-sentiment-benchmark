"""Track B readiness, explicitly authorized single trials, and offline selection."""

import argparse
import fcntl
import json
import math
import os
from time import perf_counter

from ..artifacts import digest, write_json
from ..schemas import LABELS
from . import pilots
from .preflight import CODES, ROOT, check, gpu, plan, readiness


def trial_id(code, rate):
    return f"{code}-{rate:.0e}"


def matrix(cfg):
    return {trial_id(c, r): (c, r) for c in CODES for r in cfg["learning_rates"]}


def rank(row):
    return (-row["metrics"]["macro_f1"], row["epoch"], row["learning_rate"])


def choose(cfg, trials):
    expected = matrix(cfg)
    if trials.keys() != expected.keys():
        raise ValueError("Incomplete search: require all 21 trials")
    grouped = {code: [] for code in CODES}
    for name, (code, rate) in expected.items():
        rows = trials[name]
        if len(rows) != cfg["epochs"] or any(
            row["epoch"] != epoch
            or row["learning_rate"] != rate
            or row["metrics"]["scored"] != pilots.SIZES["validation"]
            or row["metrics"]["macro_f1"] is None
            for epoch, row in enumerate(rows, 1)
        ):
            raise ValueError(f"{name}: incomplete validation history")
        grouped[code].extend(rows)
    return {code: min(rows, key=rank) for code, rows in grouped.items()}


def train_trial(folder, code, cfg, tokenizer, model, train, dev, audit, device):
    from .encoders import encode, fit, probabilities, verify_reload

    ids, train_stats = encode(tokenizer, train[0], cfg["length"])
    if train_stats != audit:
        raise ValueError("Training tokenization changed since preflight")
    dev_ids, dev_stats = encode(tokenizer, dev[0], cfg["length"])
    labels = [LABELS.index(g.label) for g in train[1]]
    pad = tokenizer.pad_token_id
    history = []
    best = None
    checkpoint = folder / "best.safetensors"

    def evaluate(epoch):
        nonlocal best
        pred = probabilities(model, dev_ids, pad, cfg["micro_batch"], device)
        rows = {x.example_id: row for x, row in zip(dev[0], pred.tolist(), strict=True)}
        metrics = pilots.score(dev[1], rows)
        row = {
            "epoch": epoch,
            "learning_rate": cfg["learning_rate"],
            "metrics": metrics,
            "predictions": digest(rows),
        }
        write_json(folder / f"epoch-{epoch}.json", rows)
        if best is None or rank(row) < rank(best):
            # Fresh reload construction reseeds Torch. Keep it outside the training RNG stream.
            import torch

            with torch.random.fork_rng(devices=[device] if device.type == "cuda" else []):
                row["reload_delta"] = verify_reload(
                    code, model, cfg, checkpoint, dev_ids, pad, device, pred
                )
            best = row
        history.append(row)
        write_json(folder / "history.json", history)

    stats = fit(model, ids, labels, pad, cfg, device, on_epoch=evaluate)
    return {
        "training": stats,
        "train": train_stats,
        "validation": dev_stats,
        "history": history,
        "best_epoch": best["epoch"],
        "checkpoint": pilots.sha256(checkpoint),
    }


def verify_trial(folder, gold, spec):
    report = json.loads((folder / "report.json").read_bytes())
    if (
        report["identity"] != spec
        or report["checkpoint"] != pilots.sha256(folder / "best.safetensors")
        or report["history"] != json.loads((folder / "history.json").read_bytes())
        or report["best_epoch"] != min(report["history"], key=rank)["epoch"]
    ):
        raise ValueError("Search checkpoint or run identity mismatch")
    for epoch, entry in enumerate(report["history"], 1):
        rows = json.loads((folder / f"epoch-{epoch}.json").read_bytes())
        if (
            entry["epoch"] != epoch
            or entry["predictions"] != digest(rows)
            or digest(entry["metrics"]) != digest(pilots.score(gold, rows))
            or (epoch == report["best_epoch"] and not 0 <= entry["reload_delta"] <= 1e-6)
        ):
            raise ValueError("Search validation replay mismatch")
    return report


def reserve(folder, identity, budget, approval, hours):
    if (
        approval != digest(budget)
        or not math.isfinite(hours)
        or hours < budget["recommended_hours"]
    ):
        raise ValueError("Require explicit approval of this budget and sufficient GPU-hours")
    folder.mkdir(parents=True, mode=0o700)
    write_json(folder / "reservation.json", {"identity": identity, "hours": hours})


def run_trial(cfg, name, approval, hours):
    index = os.environ.get("CUDA_VISIBLE_DEVICES")
    if index not in ("0", "1"):
        raise ValueError("Choose one GPU")
    with (ROOT / f"gpu-{index}.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return _run_on_device(cfg, name, approval, hours)


def _run_on_device(cfg, name, approval, hours):
    import torch

    from .encoders import load

    code, rate = matrix(cfg)[name]
    checks, budget = readiness(cfg)
    hardware = gpu()
    prior = checks[code]
    if pilots.runtime() != prior["runtime"] or any(
        hardware[k] != prior["gpu"][k] for k in ("device", "cuda")
    ):
        raise ValueError("Use the verified training revision and environment")
    train, dev = pilots.supervision(cfg["freeze"])
    folder = ROOT / "trials" / name
    identity = {"trial": name, "budget": digest(budget)}
    reserve(folder, identity, budget, approval, hours)
    start = perf_counter()
    settings = {**cfg, "learning_rate": rate}
    try:
        device = torch.device("cuda")
        tokenizer, model = load(code, settings)
        result = train_trial(
            folder,
            code,
            settings,
            tokenizer,
            model.to(device),
            train,
            dev,
            prior["training_audit"],
            device,
        )
        result.update(
            identity=identity,
            gpu=hardware,
            seconds=perf_counter() - start,
            peak_reserved_bytes=torch.cuda.max_memory_reserved(),
        )
        write_json(folder / "report.json", result)
        verified = verify_trial(folder, dev[1], identity)
        write_json(folder / "completed.json", digest(verified))
        return {"trial": name, "best_epoch": result["best_epoch"], "seconds": result["seconds"]}
    except Exception as exc:
        write_json(
            folder / "failed.json", {"error": type(exc).__name__, "seconds": perf_counter() - start}
        )
        raise


def select(cfg):
    _, budget = readiness(cfg)
    _, dev = pilots.supervision(cfg["freeze"])
    trials = {}
    for name in matrix(cfg):
        folder = ROOT / "trials" / name
        identity = {"trial": name, "budget": digest(budget)}
        report = verify_trial(folder, dev[1], identity)
        if digest(report) != json.loads((folder / "completed.json").read_bytes()):
            raise ValueError(f"{name}: unverified trial")
        trials[name] = report["history"]
    winners = choose(cfg, trials)
    write_json(ROOT / "selection.json", {"budget": digest(budget), "winners": winners})
    return winners


def main():
    cfg = plan()
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("check").add_argument("codes", nargs="+", choices=CODES)
    commands.add_parser("budget")
    commands.add_parser("select")
    trial = commands.add_parser("trial")
    trial.add_argument("name", choices=matrix(cfg))
    trial.add_argument("--approved-budget", required=True)
    trial.add_argument("--hours", type=float, required=True)
    args = parser.parse_args()
    os.umask(0o077)
    if any(
        p.is_symlink()
        for p in (ROOT.parent.parent, ROOT.parent, ROOT, ROOT / "checks", ROOT / "trials")
    ):
        raise ValueError("Use isolated private output directories")
    if args.action == "check":
        info = pilots.runtime()
        train, _ = pilots.supervision(cfg["freeze"])
        for code in args.codes:
            report = check(code, cfg, train[0], info)
            print(code, "verified", digest(report), flush=True)
        return
    if args.action == "budget":
        _, result = readiness(cfg)
        result = {**result, "sha256": digest(result)}
    elif args.action == "select":
        result = select(cfg)
    else:
        result = run_trial(cfg, args.name, args.approved_budget, args.hours)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
