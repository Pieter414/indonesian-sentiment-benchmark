"""Paired model differences across two disjoint subsets of the same population."""

from itertools import combinations

import numpy as np

from ..schemas import Gold, Label, ScoringSettings, Task, labels_for
from .metrics import confusion, metrics


def contrast(groups, partition, systems, decisions, task, settings, *, compare=None):
    """Score a predeclared split without reconnecting groups after filtering."""
    scores = []
    for side in (0, 1):
        rows = [r for g in groups for r in g if partition.get(r.example_id) == side]
        models = {}
        for model, labels in decisions.items():
            models[model] = metrics(rows, labels, task)
            models[model]["truncated"] = sum(systems[model][r.example_id].truncated for r in rows)
        scores.append({"rows": len(rows), "models": models})
    comparisons = (compare or changes)(groups, partition, decisions, task, settings, scores)
    return {"selected": scores[0], "reference": scores[1], "comparisons": comparisons}


def _estimates(counts: np.ndarray) -> dict[str, np.ndarray]:
    # Dimensions: draw, side, model, gold, prediction (including unrestricted neutral).
    support = counts.sum(axis=-1)
    predicted = counts.sum(axis=-2)[..., : counts.shape[-2]]
    tp = counts.diagonal(axis1=-2, axis2=-1)
    with np.errstate(invalid="ignore", divide="ignore"):
        f1 = (2 * tp / (support + predicted)).mean(axis=-1)
        return {
            "macro_f1": np.where((support > 0).all(axis=-1), f1, np.nan),
            "negative_recall": tp[..., 0] / support[..., 0],
            "negative_fpr": counts[..., 1:, 0].sum(axis=-1) / support[..., 1:].sum(axis=-1),
        }


def changes(
    groups: list[list[Gold]],
    sides: dict[str, int],
    decisions: dict[str, dict[str, Label | None]],
    task: Task,
    settings: ScoringSettings,
    scores: list[dict],
) -> dict:
    """Use one multiplicity per original group, including groups spanning both sides."""
    names = list(decisions)
    blocks = []
    for group in groups:
        members = [[], []]
        for row in group:
            if row.example_id in sides:
                members[sides[row.example_id]].append(row)
        if any(members):
            blocks.append(
                [[confusion(rows, decisions[m], task) for m in names] for rows in members]
            )
    result = {
        "groups": len(blocks),
        "seed": settings.bootstrap_seed,
        "requested_draws": settings.bootstrap_draws,
        "pairs": [],
    }
    if not blocks:
        for side in scores:
            side["groups_by_class"] = dict.fromkeys(labels_for(task), 0)
        return result
    matrix = np.asarray(blocks)
    by_class = matrix[:, :, 0].sum(axis=-1) > 0
    enough = {
        "macro_f1": (by_class.sum(axis=0) >= 2).all(),
        "negative_recall": (by_class[..., 0].sum(axis=0) >= 2).all(),
        "negative_fpr": (by_class[..., 1:].any(axis=-1).sum(axis=0) >= 2).all(),
    }
    for side in range(2):
        scores[side]["groups_by_class"] = dict(
            zip(labels_for(task), by_class[:, side].sum(axis=0).tolist(), strict=True)
        )
    draws = {metric: [] for metric in enough}
    if any(enough.values()):
        # Identical group contributions are exchangeable under sampling with replacement.
        patterns, counts = np.unique(matrix.reshape(len(blocks), -1), axis=0, return_counts=True)
        rng = np.random.default_rng(settings.bootstrap_seed)
        for start in range(0, settings.bootstrap_draws, 256):
            n = min(256, settings.bootstrap_draws - start)
            weights = rng.multinomial(len(blocks), counts / len(blocks), size=n)
            samples = _estimates((weights @ patterns).reshape(n, *matrix.shape[1:]))
            for metric, values in samples.items():
                draws[metric].append(values)
    for metric, parts in draws.items():
        valid = np.empty((0, 2, len(names)))
        if enough[metric] and parts:
            values = np.concatenate(parts)
            valid = values[np.isfinite(values).all(axis=(1, 2))]
        for i, j in combinations(range(len(names)), 2):
            a, b = names[i], names[j]
            gaps = []
            for side in scores:
                x, y = (side["models"][key][metric] for key in (a, b))
                gaps.append(None if x is None or y is None else x - y)
            change = None if None in gaps else gaps[0] - gaps[1]
            interval = None
            if len(valid) >= 2:
                paired = valid[:, :, i] - valid[:, :, j]
                interval = np.quantile(paired[:, 0] - paired[:, 1], [0.025, 0.975]).tolist()
            result["pairs"].append(
                {
                    "left": a,
                    "right": b,
                    "metric": metric,
                    "gaps": gaps,
                    "change": change,
                    "ci95": interval,
                    "supported_groups": bool(enough[metric]),
                    "valid_draws": len(valid),
                }
            )
    return result
