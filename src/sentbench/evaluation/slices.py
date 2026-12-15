"""Evaluation by domain, language, and linguistic phenomenon."""

from collections import defaultdict

from ..schemas import Gold, Prediction, Slice


def group_slices(
    rows: list[Gold], systems: dict[str, dict[str, Prediction]], fields: tuple[Slice, ...]
) -> dict[tuple[str, str], list[Gold]]:
    groups = defaultdict(list)
    for row in rows:
        for field in dict.fromkeys(fields):
            values = row.phenomena if field == "phenomena" else (getattr(row, field),)
            for value in set(values):
                groups[field, value].append(row)
        if all(index[row.example_id].truncated is False for index in systems.values()):
            groups["context", "common_untruncated"].append(row)
    return groups
