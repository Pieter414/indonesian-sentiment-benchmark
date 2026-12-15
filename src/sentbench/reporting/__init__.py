"""Tables, figures, and reports from versioned evaluation artifacts."""

import polars as pl

from ..artifacts import run_dir


def number(value: float | None) -> str:
    return "—" if value is None else f"{value:.4f}"


def report(result: dict) -> str:
    folder = run_dir(result["run_id"])
    lines = [
        f"# SentBench: {result['run_id']}",
        "",
        f"Dataset: `{result['dataset']}` · Task: `{result['task']}` · Track: `{result['track']}`",
        f"Decision: {result['settings']['binary_rule'] or 'argmax'}",
        "",
    ]
    if result["track"] == "synthetic" or result["population"] == "synthetic":
        lines.extend(["**Synthetic pipeline check only. These are not benchmark results.**", ""])
    lines.extend(
        [
            "## Coverage and metrics",
            "",
            (
                "Accuracy and recalls use successfully scored eligible examples. "
                "A dash indicates an undefined or withheld metric."
            ),
            "",
            "| System | Requested | Failed | Matched / expected errors | Excluded | Scored | Truncated | Macro-F1 | Accuracy | Negative recall | Negative FPR |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for name, row in result["models"].items():
        lines.append(
            f"| {name} | {row['requested']} | {row['failed']} | "
            f"{row['matched_failures']} / {row['expected_failures']} | {row['excluded']} | "
            f"{row['scored']} | {row['truncated']} | {number(row['macro_f1'])} | "
            f"{number(row['accuracy'])} | {number(row['negative_recall'])} | {number(row['negative_fpr'])} |"
        )
    lines.extend(
        [
            "",
            "## Paired cases",
            "",
            "| System | Relation | Eligible pairs | Failed | Both correct | Consistency |",
            "|---|---|---:|---:|---:|---:|",
        ]
    )
    for name, row in result["models"].items():
        for kind, pair in row["pairs"].items():
            if pair["eligible"]:
                lines.append(
                    f"| {name} | {kind} | {pair['eligible']} | {pair['failed']} | "
                    f"{number(pair['both_correct'])} | {number(pair['consistency'])} |"
                )
    comp = result["comparisons"]
    lines.extend(
        [
            "",
            "## Paired macro-F1 differences",
            "",
            (
                f"Descriptive group bootstrap: {comp['groups']} groups, "
                f"{comp['requested_draws']} draws, seed {comp['seed']}. "
                "Draws missing a gold class are invalid."
            ),
            "",
        ]
    )
    if comp["withheld"]:
        lines.append(
            "Incomplete coverage or absent class; comparison withheld: "
            + ", ".join(comp["withheld"])
        )
    for pair in comp["pairs"]:
        interval = ", ".join(map(number, pair["ci95"])) if pair["ci95"] else "unavailable"
        lines.append(
            f"- {pair['left']} minus {pair['right']}: {number(pair['macro_f1_delta'])} "
            f"(95% CI: {interval}; {pair['valid_draws']} valid draws)"
        )
    lines.extend(
        [
            "",
            "## Slices",
            "",
            "| System | Field | Value | Requested | Eligible | Failed | Scored | Truncated | Accuracy | Macro-F1 |",
            "|---|---|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for row in pl.read_parquet(folder / "slices.parquet").iter_rows(named=True):
        value = row["value"].replace("|", r"\|").replace("\n", " ")
        lines.append(
            f"| {row['model']} | {row['field']} | {value} | {row['requested']} | {row['eligible']} | "
            f"{row['failed']} | {row['scored']} | {row['truncated']} | {number(row['accuracy'])} | {number(row['macro_f1'])} |"
        )
    text = "\n".join(lines) + "\n"
    (folder / "report.md").write_text(text, encoding="utf-8")
    return text
