"""Rebuild the final-seed validation table from the private training records."""

import os
import statistics

from track_b_audit import check_epoch

from sentbench.artifacts import digest
from sentbench.training import final, pilots, preflight, search


def audit():
    if os.environ.get("CUDA_VISIBLE_DEVICES") != "":
        raise ValueError("Hide CUDA for the final-seed audit")
    summary = final.replay()
    saved = final.read(final.ROOT / "summary.json")
    elapsed = saved.pop("elapsed_seconds")
    schedule = final.read(final.ROOT / "prepared.json")
    cfg = preflight.plan()
    _, dev = pilots.supervision(cfg["freeze"])
    selection = final.read(search.ROOT / "selection.json")
    if (
        saved != summary
        or digest(selection) != schedule["pins"]["selection"]
        or not max(summary["gpu_seconds"]) <= elapsed <= 2.8 * 1800
    ):
        raise ValueError("Final summary, selection or elapsed time changed")

    rows = []
    checkpoints = set()
    steps = 0
    deltas = []
    for code in preflight.CODES:
        winner = selection["winners"][code]
        scores = []
        for seed in (13, 37, 71):
            folder = final.RUNS / f"{code}-{seed}" / code
            report = final.read(folder / "report.json")
            if (
                report["epoch"] != winner["epoch"]
                or report["learning_rate"] != winner["learning_rate"]
                or report["seed"] != seed
                or report["checkpoint"] in checkpoints
                or report["schedule_steps"] != 1645
                or report["warmup_steps"] != 165
                or report["peak_reserved_bytes"] <= 0
                or report["peak_gradient_norm"] <= 0
            ):
                raise ValueError(f"Unexpected training record: {code} seed {seed}")
            check_epoch(dev[1], final.read(folder / "probabilities.json"), report)
            checkpoints.add(report["checkpoint"])
            steps += report["steps"]
            deltas.append(report["max_reload_delta"])
            scores.append(report["metrics"]["macro_f1"])
        stats = summary["scores"][code]
        if scores != stats["values"] or (statistics.mean(scores), statistics.stdev(scores)) != (
            stats["mean"],
            stats["sd"],
        ):
            raise ValueError("Seed score mismatch")
        values = " | ".join(f"{x:.4f}" for x in (*scores, stats["mean"], stats["sd"]))
        rows.append(
            f"| {code} {cfg['models'][code]['name']} | {winner['learning_rate']:.0e} | "
            f"{winner['epoch']} | {values} |"
        )

    print("# Track B · final seeds on controlled SmSA validation\n")
    print("Macro-F1 on the 1,252 development examples used for tuning. SD is the")
    print("sample standard deviation across the three fresh seeds. This measures")
    print("training variability conditional on the selected settings and split.\n")
    print("| Encoder | Rate | Epoch | Seed 13 | Seed 37 | Seed 71 | Mean | SD |")
    print("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    print("\n".join(rows))
    scores = summary["scores"]
    leaders = [max(scores, key=lambda k: scores[k]["values"][i]) for i in range(3)]
    gaps = [x - y for x, y in zip(scores["B03"]["values"], scores["B05"]["values"], strict=True)]
    print(
        "\nHighest observed scores for seeds 13, 37 and 71 respectively: "
        + ", ".join(leaders)
        + "."
    )
    print(
        f"IndoBERTweet minus XLM-R: mean paired difference {statistics.mean(gaps):+.4f}, "
        f"sample SD {statistics.stdev(gaps):.4f}."
    )
    print("\n## Verification\n")
    print(f"{len(checkpoints)} distinct checkpoint hashes, {steps:,} optimizer updates.")
    print(f"Maximum absolute probability change after reload: {max(deltas):.8g}.\n")
    hours = [x / 3600 for x in summary["gpu_seconds"]]
    print(f"GPU 0: {hours[0]:.4f} h. GPU 1: {hours[1]:.4f} h.")
    print(f"Total: {sum(hours):.4f} GPU-hours. Elapsed: {elapsed / 60:.2f} minutes.\n")
    print(f"Prepared specification SHA-256: `{summary['spec']}`.\n")
    print(f"Canonical reports SHA-256: `{summary['reports']}`.")


if __name__ == "__main__":
    audit()
