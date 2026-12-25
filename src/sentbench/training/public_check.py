"""Train the two references and time inference without resolving any test split."""

import argparse
import json
import math
import os
import tomllib
from pathlib import Path
from time import perf_counter

from ..adapters.track_b import Checkpoint, predict
from ..artifacts import digest, write_json
from ..roster import catalog
from ..schemas import LABELS
from . import classical, final, pilots, preflight

ROOT = Path("private/evaluation/track-b-public-v1")
CHECKS = ROOT / "checks"
read = final.read


def config():
    return tomllib.loads(Path("configs/benchmarks/track-b-public.toml").read_text())


def families():
    seeds = catalog()["training"]["encoders"]["final_seeds"]
    return {
        "B00": ["B00"],
        "B01": ["B01"],
        **{code: [f"{code}-{seed}" for seed in seeds] for code in preflight.CODES},
    }


def safe_root():
    if any(p.is_symlink() for p in (*ROOT.parents, ROOT, CHECKS)):
        raise ValueError("Use an isolated public evaluation directory")


def final_inventory(cfg, policy):
    summary = final.replay()
    schedule = read(final.ROOT / "prepared.json")
    if (
        summary["spec"] != policy["final_spec"]
        or summary["reports"] != policy["final_reports"]
        or digest(cfg) != schedule["pins"]["search_plan"]
        or set(schedule["runs"]) != {n for code in preflight.CODES for n in families()[code]}
    ):
        raise ValueError("Changed final training records")
    return schedule


def checkpoint(name, cfg, expected):
    import torch

    code, seed = name.split("-")
    path = final.RUNS / name / code / "model.safetensors"
    return Checkpoint(code, int(seed), cfg, path, expected, torch.device("cuda"))


def check(name, cfg, policy, dev, run):
    import torch

    from .encoders import probabilities

    folder = final.RUNS / name / run["code"]
    report = read(folder / "report.json")
    reference = read(folder / "probabilities.json")
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    torch.cuda.synchronize()
    start = perf_counter()
    adapter = checkpoint(name, cfg, report["checkpoint"])
    torch.cuda.synchronize()
    loaded = perf_counter()
    rows = predict(name, adapter, dev[0])
    torch.cuda.synchronize()
    elapsed = perf_counter() - loaded
    probs = {k: list(p.probabilities) for k, p in rows.items()}
    delta = max(
        abs(a - b) for k, vals in probs.items() for a, b in zip(vals, reference[k], strict=True)
    )
    if (
        delta > policy["reload_atol"]
        or any(p.label != LABELS[reference[k].index(max(reference[k]))] for k, p in rows.items())
        or digest(pilots.score(dev[1], probs)) != digest(report["metrics"])
        or sum(p.truncated for p in rows.values()) != run["validation"]["truncated"]
    ):
        raise ValueError(f"{name}: validation differs from final training")
    tok = adapter.tokenizer
    micro = cfg["micro_batch"]
    profile = {**cfg, "updates_per_window": policy["synthetic_batches"], "effective_batch": micro}
    ids = preflight.synthetic_ids([cfg["length"]], len(tok), tok.cls_token_id, profile)
    probabilities(adapter.model, ids[:micro], tok.pad_token_id, micro, adapter.device)
    torch.cuda.synchronize()
    start_stress = perf_counter()
    out = probabilities(adapter.model, ids, tok.pad_token_id, micro, adapter.device)
    torch.cuda.synchronize()
    stress = perf_counter() - start_stress
    if len(out) != len(ids):
        raise ValueError("Incomplete synthetic profile")
    return {
        "checkpoint": report["checkpoint"],
        "max_delta": delta,
        "validation": len(rows),
        "setup_seconds": loaded - start,
        "validation_seconds": elapsed,
        "stress_rows": len(ids),
        "stress_seconds": stress,
        "peak_bytes": torch.cuda.max_memory_reserved(),
    }


def run(action):
    safe_root()
    cfg, policy = preflight.plan(), config()
    info = pilots.runtime()
    train, dev = pilots.supervision(cfg["freeze"])
    record = {
        "runtime": info,
        "dependencies": classical.environment(),
        "config": policy,
        "training": digest(cfg),
    }
    if action == "fit":
        if os.environ.get("CUDA_VISIBLE_DEVICES") != "":
            raise ValueError("Hide CUDA for the classical fit")
        CHECKS.mkdir(parents=True, mode=0o700)
        write_json(CHECKS / "protocol.json", record)
        result = classical.fit(CHECKS, policy["lexical"], train, dev)
        write_json(CHECKS / "classical.json", result)
        return {
            "features": result["features"],
            "trials": result["trials"],
            "C": result["selected_C"],
            "validation": {n: m["metrics"]["macro_f1"] for n, m in result["models"].items()},
            "reload_delta": max(m["reload_delta"] for m in result["models"].values()),
            "seconds": result["seconds"],
        }
    if read(CHECKS / "protocol.json") != record:
        raise ValueError("Classical protocol changed")
    hardware = preflight.gpu()
    schedule = final_inventory(cfg, policy)
    if schedule["runtime"] | {"revision": info["revision"]} != info:
        raise ValueError("Final runtime changed")
    targets = CHECKS / "validation"
    targets.mkdir(mode=0o700)
    results = {}
    for name, run in schedule["runs"].items():
        if any(hardware[k] != run[k] for k in ("device", "cuda")):
            raise ValueError("Changed validation GPU")
        results[name] = check(name, cfg, policy, dev, run)
        write_json(targets / f"{name}.json", results[name])
        print(name, "verified", flush=True)
    result = {
        "gpu": hardware,
        "checks": digest(results),
        "classical": digest(read(CHECKS / "classical.json")),
        "protocol": digest(record),
    }
    write_json(CHECKS / "completed.json", result)
    return result


def estimate(checks, rows, reserve):
    """Balance from the slower profile and cover both queues to a common deadline."""
    loads = [0.0, 0.0]
    queues = [[], []]
    typical, stress = {}, {}
    for name, r in checks.items():
        dev = r["validation_seconds"] / r["validation"]
        longest = r["stress_seconds"] / r["stress_rows"]
        if not all(math.isfinite(v) and v > 0 for v in (dev, longest, r["setup_seconds"])):
            raise ValueError("Invalid timing")
        typical[name] = r["setup_seconds"] + dev * rows
        stress[name] = r["setup_seconds"] + max(dev, longest) * rows
    for name in sorted(stress, key=lambda n: (-stress[n], n)):
        lane = loads.index(min(loads))
        queues[lane].append(name)
        loads[lane] += stress[name]
    return {
        "queues": queues,
        "estimated_hours": sum(typical.values()) / 3600,
        "stress_hours": sum(loads) / 3600,
        "queue_seconds": loads,
        "recommended_hours": math.ceil((max(loads) * (1 + reserve) + 10) / 180) / 10,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("fit", "validate"))
    os.umask(0o077)
    print(json.dumps(run(parser.parse_args().action), indent=2))
