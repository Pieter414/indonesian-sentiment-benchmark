"""Grouped uncertainty estimates and paired model comparisons."""

from itertools import combinations

import numpy as np

from ..datasets.overlap import connected_groups
from ..schemas import Gold, Label, ScoringSettings, Task
from .metrics import confusion, macro_f1


def compare(
    gold: list[Gold],
    decisions: dict[str, dict[str, Label | None]],
    task: Task,
    settings: ScoringSettings,
    scores: dict,
) -> dict:
    groups = connected_groups(gold)
    groups = [g for g in groups if any(x.annotation_status == "eligible" for x in g)]
    names = [
        key
        for key in decisions
        if scores[key]["macro_f1"] is not None
        and scores[key]["failed"]
        == scores[key]["matched_failures"]
        == scores[key]["expected_failures"]
    ]
    result = {
        "groups": len(groups),
        "seed": settings.bootstrap_seed,
        "requested_draws": settings.bootstrap_draws,
        "withheld": [name for name in decisions if name not in names],
        "pairs": [],
    }
    if len(names) < 2:
        return result
    blocks = np.array(
        [[confusion(group, decisions[name], task) for name in names] for group in groups]
    )
    rng = np.random.default_rng(settings.bootstrap_seed)
    draws = []
    if len(groups) > 1:
        for _ in range(settings.bootstrap_draws):
            indices = rng.integers(len(groups), size=len(groups))
            estimates = [macro_f1(m) for m in blocks[indices].sum(axis=0)]
            if None not in estimates:
                draws.append(estimates)
    samples = np.asarray(draws)
    for i, j in combinations(range(len(names)), 2):
        a, b = names[i], names[j]
        interval = None
        if len(draws) > 1:
            interval = np.quantile(samples[:, i] - samples[:, j], [0.025, 0.975]).tolist()
        result["pairs"].append(
            {
                "left": a,
                "right": b,
                "macro_f1_delta": scores[a]["macro_f1"] - scores[b]["macro_f1"],
                "valid_draws": len(draws),
                "ci95": interval,
            }
        )
    return result
