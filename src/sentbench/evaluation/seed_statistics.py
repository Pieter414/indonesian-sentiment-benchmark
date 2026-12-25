"""Paired public comparisons conditional on the complete set of fitted seeds."""

from functools import partial
from itertools import combinations
from statistics import mean, stdev

import numpy as np

from ..datasets.overlap import connected_groups
from ..datasets.public import LANGUAGES
from ..schemas import labels_for
from .metrics import confusion, decision, metrics
from .questions import diagnostics
from .slice_gaps import _estimates, contrast

MEASURES = ("macro_f1", "accuracy", "negative_recall", "negative_fpr", "neutral_prediction_rate")


def summarize(values):
    defined = None not in values
    return {
        "values": values,
        "mean": mean(values) if defined else None,
        "sd": stdev(values) if defined and len(values) > 1 else None,
    }


def aggregate(models, families):
    return {
        code: {key: summarize([models[n][key] for n in names]) for key in MEASURES}
        for code, names in families.items()
    }


def rankings(scores):
    """Competition ranks within encoders only, retaining exact ties."""
    encoders = {
        code: row["macro_f1"] for code, row in scores.items() if len(row["macro_f1"]["values"]) > 1
    }
    if not encoders or any(s["mean"] is None for s in encoders.values()):
        return None

    def rank(values):
        return {k: 1 + sum(other > v for other in values.values()) for k, v in values.items()}

    return {
        "mean": rank({k: s["mean"] for k, s in encoders.items()}),
        "by_seed": [
            rank({k: s["values"][i] for k, s in encoders.items()})
            for i in range(len(next(iter(encoders.values()))["values"]))
        ],
    }


def draws(matrix, settings):
    """Sample original group indices in fixed order, shared across languages and fits."""
    rng = np.random.default_rng(settings.bootstrap_seed)
    count = len(matrix)
    blocks = matrix.reshape(count, -1).astype(float)
    for start in range(0, settings.bootstrap_draws, 128):
        size = min(128, settings.bootstrap_draws - start)
        indices = rng.integers(count, size=(size, count))
        weights = np.stack([np.bincount(row, minlength=count) for row in indices])
        yield _estimates((weights @ blocks).reshape(size, *matrix.shape[1:]))


def compare(groups, partition, decisions, task, settings, scores, *, families):
    """One side estimates a gap; two sides estimate the change in that gap."""
    names = [name for members in families.values() for name in members]
    if len(set(names)) != len(names) or set(names) != decisions.keys():
        raise ValueError("Incomplete or duplicate seed roster")
    columns = [[names.index(n) for n in members] for members in families.values()]
    blocks = []
    for group in groups:
        sides = [[] for _ in scores]
        for row in group:
            if row.example_id in partition:
                sides[partition[row.example_id]].append(row)
        if any(sides):
            blocks.append([[confusion(rows, decisions[n], task) for n in names] for rows in sides])
    result = {
        "groups": len(blocks),
        "requested_draws": settings.bootstrap_draws,
        "seed": settings.bootstrap_seed,
        "pairs": [],
    }
    for side in scores:
        side["families"] = aggregate(side["models"], families)
        side["groups_by_class"] = dict.fromkeys(labels_for(task), 0)
    if not blocks:
        return result
    matrix = np.asarray(blocks)
    support = matrix[:, :, 0].sum(axis=-1) > 0
    for i, side in enumerate(scores):
        side["groups_by_class"] = dict(
            zip(labels_for(task), support[:, i].sum(axis=0).tolist(), strict=True)
        )
    enough = {
        "macro_f1": bool((support.sum(axis=0) >= 2).all()),
        "negative_recall": bool((support[..., 0].sum(axis=0) >= 2).all()),
        "negative_fpr": bool((support[..., 1:].any(axis=-1).sum(axis=0) >= 2).all()),
    }
    parts = {key: [] for key in enough}
    if any(enough.values()):
        for batch in draws(matrix, settings):
            for key, values in batch.items():
                if enough[key]:
                    valid = values[np.isfinite(values).all(axis=(1, 2))]
                    parts[key].append(
                        np.stack([valid[:, :, cols].mean(axis=2) for cols in columns], axis=2)
                    )
    for metric, batches in parts.items():
        samples = np.concatenate(batches) if batches else []
        for (i, a), (j, b) in combinations(enumerate(families), 2):
            gaps = []
            paired = []
            for side in scores:
                left, right = (side["families"][code][metric] for code in (a, b))
                x, y = left["mean"], right["mean"]
                gaps.append(None if None in (x, y) else x - y)
                if None not in (x, y):
                    paired.append(np.subtract(left["values"], right["values"]))
            seed_sd = None
            if None not in gaps and len(paired[0]) > 1:
                seed_sd = stdev((paired[0] if len(paired) == 1 else paired[0] - paired[1]).tolist())
            interval = None
            if len(samples) >= 2:
                diffs = samples[:, :, i] - samples[:, :, j]
                delta = diffs[:, 0] if len(scores) == 1 else diffs[:, 0] - diffs[:, 1]
                interval = np.quantile(delta, [0.025, 0.975]).tolist()
            result["pairs"].append(
                {
                    "metric": metric,
                    "left": a,
                    "right": b,
                    "gaps": gaps,
                    "change": gaps[0] - gaps[1] if len(gaps) == 2 and None not in gaps else None,
                    "supported_groups": enough[metric],
                    "valid_draws": len(samples),
                    "ci95": interval,
                    "paired_seed_sd": seed_sd,
                }
            )
    return result


def analyze(pop, gold, systems, families, settings):
    task = pop.manifest.task
    paired = partial(compare, families=families)
    result = diagnostics(
        gold,
        systems,
        task,
        settings,
        pop.partitions,
        {},
        compare_slices=partial(contrast, compare=paired),
    )
    groups = connected_groups(gold)
    truncated = {
        r.example_id for r in gold if any(idx[r.example_id].truncated for idx in systems.values())
    }
    for key, partition in pop.partitions.items():
        if key.endswith(":short_vs_long"):
            common = {k: side for k, side in partition.items() if k not in truncated}
            result["markers"][key + ":common_untruncated"] = (
                result["markers"][key]
                if len(common) == len(partition)
                else diagnostics(
                    gold,
                    systems,
                    task,
                    settings,
                    {key: common},
                    {},
                    compare_slices=partial(contrast, compare=paired),
                )["markers"][key]
            )
    slices = {
        "pooled": gold,
        "common_untruncated": [r for r in gold if r.example_id not in truncated],
        "any_truncated": [r for r in gold if r.example_id in truncated],
    }
    parallel = pop.manifest.name.endswith("-nusax-test")
    if parallel:
        for lang in LANGUAGES:
            slices[lang] = [r for r in gold if r.language == lang]
    result["original"] = {}
    for rule in ("unrestricted", "polarity_only") if settings.binary_rule else (None,):
        labels = {
            name: {k: decision(p, rule) for k, p in idx.items()} for name, idx in systems.items()
        }
        tables = {}
        for key, rows in slices.items():
            models = {}
            for name, index in systems.items():
                score = metrics(rows, labels[name], task)
                score["truncated"] = sum(index[r.example_id].truncated for r in rows)
                models[name] = score
            table = {"rows": len(rows), "models": models}
            if key == "pooled" or key in LANGUAGES:
                table["comparisons"] = paired(
                    groups, {r.example_id: 0 for r in rows}, labels, task, settings, [table]
                )
                table["encoder_ranks"] = rankings(table["families"])
            else:
                table["families"] = aggregate(models, families)
            tables[key] = table
        if parallel:
            averages = {
                name: summarize([tables[lang]["models"][name]["macro_f1"] for lang in LANGUAGES])[
                    "mean"
                ]
                for name in systems
            }
            tables["equal_language_macro_f1"] = {
                code: summarize([averages[n] for n in names]) for code, names in families.items()
            }
        result["original"][rule or "argmax"] = tables
    return result
