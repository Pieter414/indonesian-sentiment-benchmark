"""Task-specific class metrics and coverage denominators."""

from collections import Counter

import numpy as np

from ..schemas import BinaryRule, Gold, Label, Prediction, Task, labels_for


def decision(row: Prediction, rule: BinaryRule | None) -> Label | None:
    if row.status == "ok" and rule == "polarity_only":
        return "negative" if row.probabilities[0] >= row.probabilities[2] else "positive"
    return row.label


def ratio(n: int, d: int) -> float | None:
    return n / d if d else None


def macro_f1(matrix: np.ndarray) -> float | None:
    # Binary tasks may have a third prediction column for unrestricted neutral.
    support = matrix.sum(axis=1)
    if not support.all():
        return None
    predicted = matrix.sum(axis=0)[: len(support)]
    return float(np.mean(2 * matrix.diagonal() / (support + predicted)))


def confusion(rows: list[Gold], decisions: dict[str, Label | None], task: Task) -> np.ndarray:
    labels = labels_for(task)
    columns = labels if "neutral" in labels else labels + ("neutral",)
    matrix = np.zeros((len(labels), len(columns)), dtype=np.int64)
    for row in rows:
        predicted = decisions[row.example_id]
        if row.annotation_status == "eligible" and predicted is not None:
            matrix[labels.index(row.label), columns.index(predicted)] += 1
    return matrix


def metrics(rows: list[Gold], decisions: dict[str, Label | None], task: Task) -> dict:
    labels = labels_for(task)
    matrix = confusion(rows, decisions, task)
    eligible = sum(row.annotation_status == "eligible" for row in rows)
    scored = int(matrix.sum())
    failures = sum(decisions[row.example_id] is None for row in rows)
    per_class = {}
    for i, label in enumerate(labels):
        tp = int(matrix[i, i])
        support = int(matrix[i].sum())
        predicted = int(matrix[:, i].sum())
        per_class[label] = {
            "support": support,
            "precision": ratio(tp, predicted),
            "recall": ratio(tp, support),
            "f1": ratio(2 * tp, support + predicted),
        }
    return {
        "requested": len(rows),
        "failed": failures,
        "excluded": len(rows) - eligible,
        "eligible": eligible,
        "scored": scored,
        "gold_counts": dict(Counter(r.label for r in rows if r.annotation_status == "eligible")),
        "accuracy": ratio(int(matrix.trace()), scored),
        "macro_f1": macro_f1(matrix) if scored == eligible else None,
        "negative_recall": per_class["negative"]["recall"],
        "negative_fpr": ratio(int(matrix[1:, 0].sum()), int(matrix[1:].sum())),
        "neutral_prediction_rate": ratio(
            int(matrix[:, 1 if len(labels) == 3 else 2].sum()), scored
        ),
        "per_class": per_class,
        "confusion": {
            "actual": labels,
            "predicted": labels if "neutral" in labels else labels + ("neutral",),
            "counts": matrix.tolist(),
        },
    }
