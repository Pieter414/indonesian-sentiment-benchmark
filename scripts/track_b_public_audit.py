"""Return only aggregate readiness or independently checked public coverage."""

import argparse
import math
import os
from statistics import mean, stdev

from sentbench import track_b as public
from sentbench.artifacts import digest
from sentbench.schemas import LABELS, labels_for
from sentbench.training.public_check import CHECKS, ROOT, read


def check_scores(gold, rows, task, rule, saved):
    labels = labels_for(task)
    columns = labels if len(labels) == 3 else (*labels, "neutral")
    counts = [[0] * 3 for _ in labels]
    for item in gold:
        p = rows[item.example_id].probabilities
        allowed = (0, 2) if rule == "polarity_only" else range(3)
        choice = LABELS[max(allowed, key=p.__getitem__)]
        counts[labels.index(item.label)][columns.index(choice)] += 1
    f1 = mean(2 * row[i] / (sum(row) + sum(c[i] for c in counts)) for i, row in enumerate(counts))
    if (
        counts != saved["confusion"]["counts"]
        or saved["scored"] != len(gold)
        or saved["excluded"]
        or saved["failed"]
        or not math.isclose(f1, saved["macro_f1"], abs_tol=1e-12, rel_tol=0)
    ):
        raise ValueError("Independent confusion or macro-F1 mismatch")
    return f1


def audit_scores(plan, inputs, cohorts):
    summary = public.completion(plan, inputs)
    saved = read(ROOT / "scored/scores.json")
    if (
        saved["spec"] != digest(plan)
        or saved["execution"] != digest(summary)
        or saved["runs"].keys() != cohorts.keys()
        or saved["track"] != "B"
    ):
        raise ValueError("Public summary identity mismatch")
    total = 0
    for source, rows in inputs.items():
        systems = public.restore(source, rows, summary, plan["inference"]["length"])
        for protocol in ("official", "controlled"):
            key = f"{protocol}-{source}"
            pop, gold, settings = cohorts[key]
            original = saved["runs"][key]["original"]
            total += len(gold) * len(systems)
            for rule in ("unrestricted", "polarity_only") if settings.binary_rule else ("argmax",):
                table = original[rule]["pooled"]
                for code, names in plan["families"].items():
                    values = [
                        check_scores(gold, systems[n], pop.manifest.task, rule, table["models"][n])
                        for n in names
                    ]
                    stats = table["families"][code]["macro_f1"]
                    for a, b in zip(
                        [*values, mean(values), stdev(values) if len(values) > 1 else 0],
                        [*stats["values"], stats["mean"], stats["sd"] or 0],
                        strict=True,
                    ):
                        if not math.isclose(a, b, abs_tol=1e-12, rel_tol=0):
                            raise ValueError("Family statistics mismatch")
    if total != plan["logical_predictions"]:
        raise ValueError("Logical coverage mismatch")
    print("Verified logical predictions:", total, "aggregate SHA-256:", digest(saved))


def audit(stage):
    if os.environ.get("CUDA_VISIBLE_DEVICES") != "":
        raise ValueError("Hide CUDA for independent replay")
    public.check.safe_root()
    runs, inputs, cohorts = public.inventory()
    plan = read(ROOT / "prepared/spec.json")
    if digest(plan["runs"]) != digest(runs) or plan["families"] != public.check.families():
        raise ValueError("Changed comparison inventory")
    if stage == "scored":
        return audit_scores(plan, inputs, cohorts)
    if public.EXECUTION.exists() or digest(public.specification(runs, inputs)) != digest(plan):
        raise ValueError("Spent execution or changed preparation")
    checks = {n: read(CHECKS / "validation" / f"{n}.json") for n in plan["checkpoints"]}
    count = sum(map(len, inputs.values()))
    budget = plan["budget"]
    queues = budget["queues"]
    if (
        sorted(n for q in queues for n in q) != sorted(checks)
        or len(queues) != 2
        or len(checks) != 21
        or count * 23 != plan["physical_predictions"]
        or sum(len(gold) for _, gold, _ in cohorts.values()) * 23 != plan["logical_predictions"]
    ):
        raise ValueError("Invalid trial or population counts")
    typical, stress = [], []
    for queue in queues:
        dev_cost = stress_cost = 0.0
        for name in queue:
            r = checks[name]
            rate = r["validation_seconds"] / r["validation"]
            dev_cost += r["setup_seconds"] + count * rate
            stress_cost += r["setup_seconds"] + count * max(
                rate, r["stress_seconds"] / r["stress_rows"]
            )
        typical.append(dev_cost)
        stress.append(stress_cost)
    if (
        not math.isclose(sum(typical), budget["estimated_hours"] * 3600)
        or not math.isclose(sum(stress), budget["stress_hours"] * 3600)
        or budget["recommended_hours"] != math.ceil((1.25 * max(stress) + 10) / 180) / 10
    ):
        raise ValueError("GPU cost mismatch")
    print("Unspent specification:", digest(plan))
    print(
        "Classical validation:",
        {n: v["metrics"]["macro_f1"] for n, v in read(CHECKS / "classical.json")["models"].items()},
    )
    print(
        "Validation predictions:",
        sum(r["validation"] for r in checks.values()),
        "max delta:",
        max(r["max_delta"] for r in checks.values()),
    )
    print("Queue seconds (validation / stress):", typical, stress)
    print(
        "GPU-hours (validation / stress / proposed):",
        sum(typical) / 3600,
        sum(stress) / 3600,
        budget["recommended_hours"],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepared", "scored"))
    audit(parser.parse_args().stage)
