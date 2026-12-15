"""Behavioural measures for validated transformation pairs."""

from collections import defaultdict

from ..schemas import Gold, Label
from .metrics import ratio


def pair_metrics(rows: list[Gold], decisions: dict[str, Label | None]) -> dict:
    pairs = defaultdict(list)
    for row in rows:
        if row.pair_id:
            pairs[row.pair_id].append(row)
    result = {}
    for kind in ("preserving", "changing"):
        total = correct = consistent = failed = 0
        for left, right in pairs.values():
            if left.annotation_status != "eligible" or right.annotation_status != "eligible":
                continue
            if (left.label == right.label) != (kind == "preserving"):
                continue
            total += 1
            a, b = decisions[left.example_id], decisions[right.example_id]
            if a is None or b is None:
                failed += 1
                continue
            correct += (a, b) == (left.label, right.label)
            consistent += a == b
        result[kind] = {
            "eligible": total,
            "failed": failed,
            "both_correct": ratio(correct, total),
            "consistency": ratio(consistent, total - failed),
        }
    return result
