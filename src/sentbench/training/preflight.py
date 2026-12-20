"""Track B readiness checks. All forward and backward passes here use invented inputs."""

import json
import math
import os
import tomllib
from pathlib import Path
from random import Random
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter

from ..artifacts import digest, write_json
from ..roster import catalog
from . import pilots

ROOT = Path("private/training/track-b-search-v1")
CODES = ("B02", "B03", "B04", "B05", "B06", "B07", "B08")


def plan():
    cfg = pilots.plan()
    cfg.pop("learning_rate")
    search = tomllib.loads(Path("configs/benchmarks/track-b-search.toml").read_text())
    if search.keys() & cfg.keys() != {"name", "epochs", "seed", "micro_batch"}:
        raise ValueError("Search cannot override the supervision or optimizer settings")
    cfg.update(search)
    pins = json.loads(Path("manifests/public/track-b-search-files.json").read_bytes())
    roster = catalog()
    defaults = roster["training"]["encoders"]
    if (
        cfg["name"] != ROOT.name
        or set(pins) != set(CODES) - set(pilots.CODES)
        or cfg["epochs"] != defaults["max_epochs"]
        or cfg["learning_rates"] != defaults["learning_rates"]
        or cfg["seed"] != defaults["search_seed"]
        or cfg["selection"] != "validation_macro_f1"
        or cfg["ties"] != ["earlier_epoch", "lower_learning_rate"]
        or cfg["micro_batch"] <= 0
        or cfg["effective_batch"] % cfg["micro_batch"]
    ):
        raise ValueError("Search differs from the seven-encoder protocol")
    cfg["files"].update(pins)
    cfg["models"] = {code: roster["track_b"][code] for code in CODES}
    return cfg


def gpu():
    import torch

    visible = os.environ.get("CUDA_VISIBLE_DEVICES")
    if (
        os.environ.get("HF_HUB_OFFLINE") != "1"
        or visible not in ("0", "1")
        or torch.cuda.device_count() != 1
        or not torch.cuda.is_bf16_supported(including_emulation=False)
    ):
        raise ValueError("Use one BF16 GPU with Hub access disabled")
    return {"index": visible, "device": torch.cuda.get_device_name(), "cuda": torch.version.cuda}


def synthetic_ids(lengths, vocab, first, cfg):
    """Sample lengths only. Never copy corpus token IDs or gold into the timing run."""
    rng = Random(cfg["seed"])
    count = cfg["updates_per_window"] * cfg["effective_batch"]
    return [
        [first] + [rng.randrange(5, vocab) for _ in range(rng.choice(lengths) - 1)]
        for _ in range(count)
    ]


def check(code, cfg, inputs, runtime):
    import torch

    from .encoders import encode, fit, load, probabilities, smoke, verify_reload

    path = ROOT / "checks" / code
    hardware = gpu()
    device = torch.device("cuda")
    path.mkdir(parents=True, mode=0o700)
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    start = perf_counter()
    tokenizer, model = load(code, cfg)
    model.to(device)
    train, audit = encode(tokenizer, inputs, cfg["length"])
    lengths = list(map(len, train))
    del train
    torch.cuda.synchronize()
    setup = perf_counter() - start
    settings = {**cfg, "learning_rate": cfg["learning_rates"][1]}
    pad = tokenizer.pad_token_id
    ids = synthetic_ids(lengths, len(tokenizer), tokenizer.cls_token_id, cfg)
    labels = [i % 3 for i in range(len(ids))]
    overfit = smoke(code, tokenizer, model, settings, device)
    longest = synthetic_ids([cfg["length"]], len(tokenizer), tokenizer.cls_token_id, cfg)
    n = cfg["effective_batch"]
    fit(model, longest[:n], labels[:n], pad, {**settings, "epochs": 1}, device)
    samples = []
    last = None

    def measure(epoch):
        nonlocal last
        torch.cuda.synchronize()
        now = perf_counter()
        if epoch > 1:
            samples.append((now - last) / cfg["updates_per_window"])
        last = now

    timing = {**settings, "epochs": cfg["timing_windows"] + 1}
    stats = fit(model, ids, labels, pad, timing, device, on_epoch=measure)
    start = perf_counter()
    pred = probabilities(model, ids, pad, cfg["micro_batch"], device)
    validation = perf_counter() - start
    with TemporaryDirectory(dir=path) as tmp:
        checkpoint = Path(tmp) / "synthetic.safetensors"
        start = perf_counter()
        delta = verify_reload(code, model, cfg, checkpoint, ids, pad, device, pred)
        reload_seconds = perf_counter() - start
        checkpoint_bytes = checkpoint.stat().st_size
    report = {
        "code": code,
        "plan": digest(cfg),
        "runtime": runtime,
        "gpu": hardware,
        "training_audit": audit,
        "smoke": overfit,
        "max_reload_delta": delta,
        "stress_length": cfg["length"],
        "timing_steps": stats["steps"],
        "peak_reserved_bytes": torch.cuda.max_memory_reserved(),
        "peak_allocated_bytes": torch.cuda.max_memory_allocated(),
        "checkpoint_bytes": checkpoint_bytes,
        "setup_seconds": setup,
        "update_seconds": samples,
        "validation_seconds_per_row": validation / len(ids),
        "reload_overhead_seconds": max(0, reload_seconds - validation),
    }
    write_json(path / "verified.json", report)
    return report


def estimate(cfg, reports):
    if set(reports) != set(CODES):
        raise ValueError("All seven verified encoders are required")
    costs = {}
    steps = math.ceil(pilots.SIZES["train"] / cfg["effective_batch"])
    for code, report in reports.items():
        samples = report["update_seconds"]
        smoke = report["smoke"]
        if (
            report["code"] != code
            or report["plan"] != digest(cfg)
            or report["runtime"] != reports["B02"]["runtime"]
            or report["gpu"]["device"] != reports["B02"]["gpu"]["device"]
            or report["gpu"]["cuda"] != reports["B02"]["gpu"]["cuda"]
            or report["training_audit"]["rows"] != pilots.SIZES["train"]
            or report["stress_length"] != cfg["length"]
            or not 0 <= report["max_reload_delta"] <= 1e-6
            or not 0 <= smoke["max_reload_delta"] <= 1e-6
            or not smoke["final_loss"] < smoke["initial_loss"]
            or smoke["steps"] != cfg["smoke_steps"]
            or report["timing_steps"] != (1 + cfg["timing_windows"]) * cfg["updates_per_window"]
            or len(samples) != cfg["timing_windows"]
            or not all(s > 0 for s in samples)
        ):
            raise ValueError(f"{code}: incomplete or incompatible readiness checks")
        validation = report["validation_seconds_per_row"] * pilots.SIZES["validation"]
        # Budget a new best and a full reload validation at every epoch.
        overhead = 2 * validation + report["reload_overhead_seconds"]
        costs[code] = {
            key: (report["setup_seconds"] + cfg["epochs"] * (steps * stat(samples) + overhead))
            * len(cfg["learning_rates"])
            / 3600
            for key, stat in (("low", min), ("median", median), ("high", max))
        }
    totals = {key: sum(cost[key] for cost in costs.values()) for key in ("low", "median", "high")}
    queues = [[], []]
    loads = [0.0, 0.0]
    for code in sorted(CODES, key=lambda k: -costs[k]["median"]):
        for rate in cfg["learning_rates"]:
            lane = loads.index(min(loads))
            queues[lane].append(f"{code}-{rate:.0e}")
            loads[lane] += costs[code]["median"] / len(cfg["learning_rates"])
    return {
        "checks": digest(reports),
        "plan": digest(cfg),
        "hours": costs,
        "total": totals,
        "queues": queues,
        "queue_hours": loads,
        "recommended_hours": math.ceil(totals["high"] * (1 + cfg["reserve_fraction"]) * 10) / 10,
    }


def readiness(cfg):
    checks = {
        code: json.loads((ROOT / "checks" / code / "verified.json").read_bytes()) for code in CODES
    }
    return checks, estimate(cfg, checks)
