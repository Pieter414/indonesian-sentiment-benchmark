"""Ensemble aggregation across aligned example IDs and class scores."""

from statistics import fmean

from ..schemas import Prediction, Task, labels_for


def average(name: str, task: Task, systems: list[list[Prediction]]) -> list[Prediction]:
    members = [{row.example_id: row for row in rows} for rows in systems]
    if any(
        len(index) != len(rows) or index.keys() != members[0].keys()
        for index, rows in zip(members, systems, strict=True)
    ):
        raise ValueError("Ensemble members have duplicate or mismatched IDs")
    results = []
    labels = labels_for(task)
    for key in members[0]:
        rows = [index[key] for index in members]
        if any(row.status == "failed" for row in rows):
            results.append(
                Prediction(example_id=key, model=name, status="failed", error="component_failed")
            )
            continue
        probs = tuple(fmean(col) for col in zip(*(row.probabilities for row in rows), strict=True))
        results.append(
            Prediction(
                example_id=key,
                model=name,
                status="ok",
                probabilities=probs,
                label=labels[probs.index(max(probs))],
                truncated=any(row.truncated for row in rows),
            )
        )
    return results
