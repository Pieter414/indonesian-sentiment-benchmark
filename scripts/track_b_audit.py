"""Independently check development selection and render aggregate results only."""

import json
import math
import os
from collections import Counter

from sentbench.artifacts import digest
from sentbench.schemas import LABELS
from sentbench.training import pilots
from sentbench.training.preflight import CODES, ROOT, plan, readiness
from sentbench.training.search import matrix, verify_trial


def read(path):
    return json.loads(path.read_bytes())


def check_epoch(gold, rows, entry):
    counts = [[0] * len(LABELS) for _ in LABELS]
    for item in gold:
        probs = rows[item.example_id]
        predicted = max(range(len(LABELS)), key=probs.__getitem__)
        counts[LABELS.index(item.label)][predicted] += 1
    f1 = sum(
        2 * row[i] / (sum(row) + sum(column))
        for i, (row, column) in enumerate(zip(counts, zip(*counts), strict=True))
    ) / len(LABELS)
    metrics = entry["metrics"]
    if (
        len(rows) != len(gold)
        or metrics["scored"] != len(gold)
        or metrics["failed"]
        or metrics["excluded"]
        or counts != metrics["confusion"]["counts"]
        or not math.isclose(f1, metrics["macro_f1"], rel_tol=0, abs_tol=1e-12)
    ):
        raise ValueError("Validation coverage, confusion or macro-F1 mismatch")


def audit():
    cfg = plan()
    checks, budget = readiness(cfg)
    dispatch = ROOT / "dispatch"
    approval = read(dispatch / "approval.json")
    summary = read(dispatch / "summary.json")
    selection = read(ROOT / "selection.json")
    grid = matrix(cfg)
    queues = {name: i for i, queue in enumerate(budget["queues"]) for name in queue}
    if (
        approval["budget"] != digest(budget)
        or approval["hours"] != 3.8
        or approval["runtime"] != checks["B02"]["runtime"]
        or selection["budget"] != digest(budget)
        or set(selection["winners"]) != set(CODES)
        or set(queues) != set(grid)
        or summary["trials"] != len(grid)
        or {d.name for d in (ROOT / "trials").iterdir()} != set(grid)
    ):
        raise ValueError("Approval, selection or trial inventory mismatch")

    train, dev = pilots.supervision(cfg["freeze"])
    steps = math.ceil(len(train[0]) / cfg["effective_batch"]) * cfg["epochs"]
    usage = Counter()
    reports = {}
    validation = {}
    for name, (code, rate) in grid.items():
        identity = {"trial": name, "budget": digest(budget)}
        folder = ROOT / "trials" / name
        report = verify_trial(folder, dev[1], identity)
        elapsed = read(dispatch / f"{name}.json")
        stats = report["training"]
        if (
            (folder / "failed.json").exists()
            or digest(report) != read(folder / "completed.json")
            or read(folder / "reservation.json")
            != {"identity": identity, "hours": approval["hours"]}
            or int(report["gpu"]["index"]) != queues[name]
            or elapsed["gpu"] != queues[name]
            or not 0 < report["seconds"] <= elapsed["seconds"]
            or stats["steps"] != steps
            or stats["examples"] != len(train[0]) * cfg["epochs"]
            or report["train"] != checks[code]["training_audit"]
            or report["validation"]["rows"] != len(dev[0])
            or validation.setdefault(code, report["validation"]) != report["validation"]
            or len(report["history"]) != cfg["epochs"]
        ):
            raise ValueError(f"{name}: run record or execution mismatch")
        usage[queues[name]] += elapsed["seconds"]
        best = -1
        for row in report["history"]:
            if row["learning_rate"] != rate:
                raise ValueError(f"{name}: changed learning rate")
            check_epoch(dev[1], read(folder / f"epoch-{row['epoch']}.json"), row)
            if row["metrics"]["macro_f1"] > best:
                if not 0 <= row["reload_delta"] <= 1e-6:
                    raise ValueError(f"{name}: invalid checkpoint reload")
                best = row["metrics"]["macro_f1"]
        reports[name] = report

    for code in CODES:
        candidates = [r for n, (c, _) in grid.items() if code == c for r in reports[n]["history"]]
        winner = max(
            candidates, key=lambda r: (r["metrics"]["macro_f1"], -r["epoch"], -r["learning_rate"])
        )
        if winner != selection["winners"][code]:
            raise ValueError(f"{code}: selected setting mismatch")
    if (
        not math.isclose(sum(usage.values()), summary["gpu_seconds"], rel_tol=1e-10)
        or sum(usage.values()) > 3600 * approval["hours"]
        or max(usage.values()) > summary["elapsed_seconds"]
    ):
        raise ValueError("Budget reconciliation failed")
    return reports, selection, usage, summary


def render(reports, selection, usage, summary):
    print("# Track B · controlled SmSA development search\n")
    print("Seed 42. Each cell is validation macro-F1. Bold marks the setting selected")
    print("for that encoder using unrounded scores, then earlier epoch and lower rate.")
    print("These scores were used for selection and cannot establish a test ranking.\n")
    print("| Encoder | Rate | Epoch 1 | Epoch 2 | Epoch 3 | Epoch 4 | Epoch 5 |")
    print("| --- | ---: | ---: | ---: | ---: | ---: | ---: |")
    cfg = plan()
    for name, (code, rate) in matrix(cfg).items():
        scores = []
        for row in reports[name]["history"]:
            value = f"{row['metrics']['macro_f1']:.4f}"
            scores.append(f"**{value}**" if row == selection["winners"][code] else value)
        print(f"| {code} {cfg['models'][code]['name']} | {rate:.0e} | " + " | ".join(scores) + " |")
    print("\n## Execution\n")
    print(f"GPU 0: {usage[0] / 3600:.4f} h. GPU 1: {usage[1] / 3600:.4f} h.")
    print(f"Total: {summary['gpu_seconds'] / 3600:.4f} GPU-hours.")
    print(f"Elapsed: {summary['elapsed_seconds'] / 60:.2f} minutes.")
    print(f"\nCanonical selection SHA-256: `{digest(selection)}`.")
    print(f"\nCanonical trial reports SHA-256: `{digest(reports)}`.")


if __name__ == "__main__":
    if os.environ.get("CUDA_VISIBLE_DEVICES") != "":
        raise ValueError("Hide CUDA for offline verification")
    render(*audit())
