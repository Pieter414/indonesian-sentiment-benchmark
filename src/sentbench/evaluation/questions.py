"""Question diagnostics on original labels and on a separate human reading."""

from collections import Counter

from ..datasets.overlap import connected_groups
from ..schemas import Gold, Label, Prediction, ScoringSettings, Task, labels_for
from .metrics import decision, metrics
from .slice_gaps import contrast

Systems = dict[str, dict[str, Prediction]]
Decisions = dict[str, dict[str, Label | None]]
Partitions = dict[str, dict[str, int]]


def _neutral_detection(row: dict) -> dict | None:
    support = row["gold_counts"].get("neutral", 0)
    if not 0 < support < row["scored"]:
        return None
    return row["per_class"]["neutral"]


def _sensitivity(rows, primary, restricted, decisions, forced):
    """Account for every changed decision under the binary sensitivity rule."""
    result = {}
    for name, labels in decisions.items():
        neutral = [r for r in rows if labels[r.example_id] == "neutral"]
        recovered = sum(forced[name][r.example_id] == r.label for r in neutral)
        before = primary[name]["macro_f1"]
        after = restricted[name]["macro_f1"]
        result[name] = {
            "neutral_to_correct": recovered,
            "neutral_to_wrong": len(neutral) - recovered,
            "macro_f1_change": None if before is None or after is None else after - before,
        }
    return result


def _neutral_audit(tags, decisions):
    result = {}
    for model, labels in decisions.items():
        readings = Counter(t["sentiment"] for key, t in tags.items() if labels[key] == "neutral")
        result[model] = {
            "predicted_neutral": readings.total(),
            "reviewed_neutral": readings["neutral"],
            "reviewed_polar": readings["positive"] + readings["negative"],
            "indeterminate": readings["indeterminate"],
        }
    return result


def _reviewed(groups, tags, systems, decisions, task, settings, markers):
    """Keep ambiguous readings in the audit, outside sentiment scoring."""
    counts = Counter()
    by_form = Counter()
    by_function = Counter()
    reviewed_groups = []
    matched = []
    for group in groups:
        eligible = []
        for row in group:
            tag = tags.get(row.example_id)
            if tag is None:
                continue
            sentiment = tag["sentiment"]
            counts[row.label, sentiment] += 1
            by_form[tag["form"]] += 1
            by_function[tag["function"]] += 1
            if sentiment != "indeterminate" and tag["context"] == "sufficient":
                matched.append(row)
                eligible.append(row.model_copy(update={"label": sentiment}))
        if eligible:
            reviewed_groups.append(eligible)
    rows = [r for group in reviewed_groups for r in group]
    slices = {"all": rows}
    by_marker = {}
    for marker, sides in markers.items():
        if not marker.startswith("ind:"):
            continue
        if not tags.keys() <= sides.keys():
            raise ValueError("Reviewed items missing from the Indonesian marker inventory")
        for side, suffix in enumerate(("present", "absent")):
            key = f"{marker}:{suffix}"
            subset = {k: v for k, v in tags.items() if sides[k] == side}
            by_marker[key] = {
                "reviewed": len(subset),
                "forms": dict(Counter(t["form"] for t in subset.values())),
                "sentiments": dict(Counter(t["sentiment"] for t in subset.values())),
                "neutral_audit": _neutral_audit(subset, decisions),
            }
            slices[key] = [r for r in rows if r.example_id in subset]
    for field, values in (("form", by_form), ("function", by_function)):
        for value in sorted(values):
            slices[f"{field}:{value}"] = [r for r in rows if tags[r.example_id][field] == value]
    scores = {}
    for key, subset in slices.items():
        models = {m: metrics(subset, labels, "sentiment_3class") for m, labels in decisions.items()}
        for name, score in models.items():
            score["neutral_detection"] = _neutral_detection(score)
            score["truncated"] = sum(systems[name][r.example_id].truncated for r in subset)
        scores[key] = {"rows": len(subset), "models": models}

    partition = {
        r.example_id: int(tags[r.example_id]["form"] == "absent")
        for r in rows
        if tags[r.example_id]["form"] != "uncertain"
    }
    return {
        "reviewed": len(tags),
        "eligible": len(rows),
        "indeterminate": len(tags) - len(rows),
        "insufficient_context": sum(t["context"] == "insufficient" for t in tags.values()),
        "forms": dict(by_form),
        "functions": dict(by_function),
        "neutral_audit": _neutral_audit(tags, decisions),
        "by_marker": by_marker,
        "original_on_matched_rows": {
            name: metrics(matched, labels, task) for name, labels in decisions.items()
        },
        "native_by_review": {
            label: {
                value: counts[label, value]
                for value in (*labels_for("sentiment_3class"), "indeterminate")
            }
            for label in sorted({k[0] for k in counts})
        },
        "slices": scores,
        "question_vs_absent": contrast(
            reviewed_groups, partition, systems, decisions, "sentiment_3class", settings
        ),
    }


def diagnostics(
    gold: list[Gold],
    systems: Systems,
    task: Task,
    settings: ScoringSettings,
    partitions: Partitions,
    tags: dict[str, dict[str, str]],
    *,
    compare_slices=contrast,
) -> dict:
    """Compare canonical predictions on the same IDs under each compatible rule."""
    ids = {r.example_id for r in gold}
    if not systems or len(ids) != len(gold) or not tags.keys() <= ids:
        raise ValueError("Invalid question evaluation inventory")
    binary = task == "sentiment_binary"
    if settings.binary_rule != ("unrestricted" if binary else None):
        raise ValueError("Scoring policy differs from the task's reference rule")
    if any(r.annotation_status != "eligible" or r.label not in labels_for(task) for r in gold):
        raise ValueError("Freeze eligible rows with compatible gold before question scoring")
    for name, index in systems.items():
        if index.keys() != ids or any(
            p.example_id != key
            or p.model != name
            or p.status != "ok"
            or p.truncated is None
            or len(p.probabilities) != 3
            or p.label
            != labels_for("sentiment_3class")[p.probabilities.index(max(p.probabilities))]
            for key, p in index.items()
        ):
            raise ValueError("Require complete aligned three-class predictions before comparison")
    groups = connected_groups(gold)
    primary: Decisions = {
        name: {key: p.label for key, p in index.items()} for name, index in systems.items()
    }
    rules = {"unrestricted" if binary else "argmax": primary}
    if binary:
        rules["polarity_only"] = {
            name: {key: decision(p, "polarity_only") for key, p in index.items()}
            for name, index in systems.items()
        }
    results = {}
    for key, partition in partitions.items():
        if not partition.keys() <= ids or not set(partition.values()) <= {0, 1}:
            raise ValueError("Invalid marker partition")
        scores = {
            rule: compare_slices(groups, partition, systems, labels, task, settings)
            for rule, labels in rules.items()
        }
        for i, side in enumerate(("selected", "reference")):
            if binary:
                rows = [r for r in gold if partition.get(r.example_id) == i]
                scores["unrestricted"][side]["sensitivity"] = _sensitivity(
                    rows,
                    scores["unrestricted"][side]["models"],
                    scores["polarity_only"][side]["models"],
                    primary,
                    rules["polarity_only"],
                )
            else:
                for score in scores["argmax"][side]["models"].values():
                    score["neutral_detection"] = _neutral_detection(score)
        results[key] = scores
    return {
        "markers": results,
        "review": _reviewed(groups, tags, systems, primary, task, settings, partitions)
        if tags
        else None,
    }
