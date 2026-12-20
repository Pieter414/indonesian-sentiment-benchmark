"""Freeze question diagnostics independently, then replay complete saved classifiers."""

from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from pydantic import TypeAdapter

from . import layer_review
from . import reference_v0 as ref
from .artifacts import digest
from .datasets.loaders import prepare
from .datasets.overlap import connected_groups
from .datasets.public import LANGUAGES
from .evaluation.questions import Partitions, diagnostics
from .fieldwork import record
from .public_layers import Rules, markers, save_report
from .registry import load_config
from .reporting import number
from .schemas import LABELS, Dataset, DatasetManifest, Name, labels_for

Step = Literal["sample", "packets", "compare", "prepare", "score"]


@dataclass(frozen=True)
class Population:
    manifest: DatasetManifest
    inputs: str
    gold: str
    partitions: Partitions
    judgments: dict[str, dict[str, str]]
    support: dict

    def specification(self) -> dict:
        binary = self.manifest.task == "sentiment_binary"
        return {
            "dataset": self.manifest.model_dump(),
            "target": "author_sentiment",
            "gold_labels": labels_for(self.manifest.task),
            "primary_rule": "unrestricted" if binary else "argmax",
            "sensitivity_rule": "polarity_only" if binary else None,
            "input_fingerprint": self.inputs,
            "gold_fingerprint": self.gold,
            "membership_sha256": digest(self.partitions),
            "judgments_sha256": digest(self.judgments),
            "support": self.support,
        }


def _population(name: str, dataset: Dataset, rules: Rules, reviews: dict) -> Population:
    inputs, gold = prepare(dataset)
    ref.check_support(name, gold)
    source = name.split("-")[-1]
    flags = markers(inputs, rules)
    languages = LANGUAGES if source == "nusax" else ("ind",)
    if {r.language for r in gold} != set(languages):
        raise ValueError("Unexpected language coverage in question evaluation")
    partitions = {}
    for language in languages:
        for feature in ("question_mark", "question_marker"):
            if language != "ind" and feature == "question_marker":
                continue
            partitions[f"{language}:{feature}"] = {
                r.example_id: int(not flags[r.example_id][feature])
                for r in gold
                if r.language == language
            }
    judgments = {
        r.example_id: reviews[key]
        for r in inputs
        if (key := layer_review.item_id(source, r)) in reviews
    }
    support = {
        "eligible": len(gold),
        "groups": len(connected_groups(gold)),
        "gold_counts": dict(Counter(r.label for r in gold)),
        "markers": {
            k: {"present": sum(i == 0 for i in v.values()), "absent": sum(v.values())}
            for k, v in partitions.items()
        },
        "reviewed": len(judgments),
        "indeterminate": sum(t["sentiment"] == "indeterminate" for t in judgments.values()),
    }
    return Population(
        dataset.manifest,
        digest([r.model_dump() for r in inputs]),
        digest([r.model_dump() for r in gold]),
        partitions,
        judgments,
        support,
    )


def _score(spec, models, populations, fingerprint):
    verified = {}
    for name, pop in populations.items():
        saved = ref.check_saved(name, spec, models, (pop.inputs, pop.gold))
        if saved[0].dataset != pop.manifest:
            raise ValueError("Saved dataset differs from the prepared evaluation")
        verified[name] = saved
    return analyze_verified(verified, populations, fingerprint)


def analyze_verified(verified, populations, fingerprint):
    reports = {}
    for name, (manifest, gold, systems) in verified.items():
        pop = populations[name]
        settings = manifest.experiment.scoring
        rules = ("unrestricted", "polarity_only") if settings.binary_rule else (None,)
        reports[name] = {
            "original": {
                rule or "argmax": ref.analyze(manifest, gold, systems, rule) for rule in rules
            },
            **diagnostics(
                gold, systems, pop.manifest.task, settings, pop.partitions, pop.judgments
            ),
        }
    return {"spec_sha256": fingerprint, "track": "A", "analysis": "exploratory", "runs": reports}


def _binary_report(markers):
    lines = [
        "",
        "### Polarity-only sensitivity",
        "",
        "The two counts split unrestricted neutral predictions by agreement with binary gold.",
        "Δ is polarity-only minus unrestricted macro-F1 on the same rows.",
        "",
        "| Population | Model | Forced correct | Forced wrong | Δ macro-F1 |",
        "|---|---|---:|---:|---:|",
    ]
    for marker, scores in markers.items():
        for side, title in (("selected", "present"), ("reference", "absent")):
            for model, changes in scores["unrestricted"][side]["sensitivity"].items():
                lines.append(
                    f"| {marker} {title} | {model} | {changes['neutral_to_correct']} "
                    f"| {changes['neutral_to_wrong']} | {number(changes['macro_f1_change'])} |"
                )
    return lines


def _report(results):
    lines = [
        "# Question forms and label-space compatibility · Track A",
        "",
        f"Prepared specification: `{results['spec_sha256']}`",
        "",
        "Exploratory. Official and controlled rows overlap. Nuansa reports exposure to all sources.",
        "A question mark or word is a surface cue. Only the independent review assigns intent.",
        "Binary gold counts neutral output as an error. Polarity-only uses the same probabilities.",
        "A dash means unavailable. See scores.json for support, confusion and paired gap changes.",
    ]
    for name, run in results["runs"].items():
        lines.extend(
            [
                "",
                f"## {name}",
                "",
                "### Original labels",
                "",
                "| Population | Rule | Model | N | Macro-F1 | Accuracy | Neutral output |",
                "|---|---|---|---:|---:|---:|---:|",
            ]
        )
        for rule, baseline in run["original"].items():
            slices = {"full": baseline["scores"]["pooled"]}
            for marker, scores in run["markers"].items():
                for side in ("selected", "reference"):
                    title = "present" if side == "selected" else "absent"
                    slices[f"{marker} {title}"] = scores[rule][side]["models"]
            for title, models in slices.items():
                for model, row in models.items():
                    lines.append(
                        f"| {title} | {rule} | {model} | {row['scored']} | {number(row['macro_f1'])} "
                        f"| {number(row['accuracy'])} | {number(row['neutral_prediction_rate'])} |"
                    )
        if "polarity_only" in run["original"]:
            lines.extend(_binary_report(run["markers"]))
        review = run["review"]
        if review is None:
            lines.extend(["", "No independent judgments for this population."])
            continue
        lines.extend(
            [
                "",
                "### Independent three-class judgments",
                "",
                (
                    f"Reviewed: {review['reviewed']}. Eligible: {review['eligible']}. "
                    f"Indeterminate: {review['indeterminate']} (including {review['insufficient_context']} "
                    "with insufficient context). Neutral detection requires neutral and polar gold."
                ),
                "The last three columns describe only predictions of neutral. Marker subsets overlap.",
                "",
                "| Subset | Reviewed | Model | Predicted neutral | Reviewed neutral | Reviewed polar | Indeterminate |",
                "|---|---:|---|---:|---:|---:|---:|",
            ]
        )
        for key, subset in {"all": review, **review["by_marker"]}.items():
            for model, counts in subset["neutral_audit"].items():
                lines.append(
                    f"| {key} | {subset['reviewed']} | {model} | {counts['predicted_neutral']} "
                    f"| {counts['reviewed_neutral']} | {counts['reviewed_polar']} "
                    f"| {counts['indeterminate']} |"
                )
        lines.extend(
            [
                "",
                "| Subset | Model | N | Macro-F1 | Accuracy | Neutral precision | Neutral recall | Neutral F1 |",
                "|---|---|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for key, subset in review["slices"].items():
            for model, row in subset["models"].items():
                neutral = row["neutral_detection"] or {}
                rates = " | ".join(number(neutral.get(k)) for k in ("precision", "recall", "f1"))
                lines.append(
                    f"| {key} | {model} | {subset['rows']} | {number(row['macro_f1'])} "
                    f"| {number(row['accuracy'])} | {rates} |"
                )
    return "\n".join([*lines, ""])


def run(name: str, step: Step, *, review: bool = False) -> dict:
    from .roster import catalog

    step = TypeAdapter(Step).validate_python(step)
    folder = Path("private/evaluation") / TypeAdapter(Name).validate_python(name)
    if name == "data" or any(p.is_symlink() for p in (folder.parent.parent, folder.parent, folder)):
        raise ValueError("Use a private evaluation folder without symlinks")
    preparing_review = step in ("sample", "packets", "compare")
    if preparing_review and (folder / "prepared").exists():
        raise ValueError("This evaluation is frozen; use a new name for review")
    if step == "score" and not (folder / "prepared").is_dir():
        raise ValueError("Run prepare before score")
    if not (review or preparing_review) and (folder / "plan.json").exists():
        raise ValueError("Review plan present: use --review or a separate automatic run")
    plan = layer_review.read_plan(folder, questions=True) if review or preparing_review else None
    spec, models = ref.locked_suite()
    configs = ref.experiments(spec)
    datasets = {}
    official = {}
    for key, config in configs.items():
        _, _, protocol, source = key.split("-")
        requested = plan and protocol == "official" and source in plan.sources
        if preparing_review and not requested:
            continue
        resolved, dataset, registered = ref.resolve(key)
        if config != resolved or registered != models:
            raise ValueError("Reference configuration changed")
        datasets[key] = dataset
        if requested:
            ref.check_support(key, dataset.examples)
            official[source] = dataset
    reviews, summary = {}, None
    if plan:
        reviews, summary = layer_review.review(
            folder,
            step if preparing_review else "reviewed",
            plan,
            official,
            questions=True,
            verify_only=step == "score",
        )
        if preparing_review:
            return summary
        summary.update(
            plan_sha256=digest(plan.model_dump(mode="json")),
            guide_sha256=plan.assignment.guide_sha256,
            seed=plan.assignment.seed,
            sampling={
                source: budget.model_dump(include={"groups", "question_mark_groups"})
                for source, budget in plan.sources.items()
            },
        )

    rules = load_config("benchmarks", "public-layers", Rules)
    populations = {k: _population(k, ds, rules, reviews) for k, ds in datasets.items()}
    if sum(p.support["reviewed"] for k, p in populations.items() if "-official-" in k) != len(
        reviews
    ):
        raise ValueError("Reviewed items do not match the official inventory")
    track_a = catalog()["track_a"]
    if {r["name"] for r in track_a.values() if r["status"] == "reference"} != set(spec.models):
        raise ValueError("Only the registered reference classifiers may enter this replay")
    policy = {
        "version": "questions-v1",
        "track": "A",
        "suite": spec.model_dump(),
        "models": [m.model_dump(mode="json") for m in models],
        "output_labels": LABELS,
        "tie": "first_eligible",
        "incomplete_coverage": "block",
        "indeterminate": "exclude_from_review_only",
        "marker_rules": rules.model_dump(),
        "review": summary,
        "runs": {
            k: {**p.specification(), "scoring": configs[k].scoring.model_dump()}
            for k, p in populations.items()
        },
    }
    fingerprint = digest(policy)
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    record(folder, "prepared", {"spec": policy}, create=step == "prepare")
    status = {"runs": len(populations), "spec_sha256": fingerprint}
    if step == "prepare":
        return {**status, "spec": str(folder / "prepared/spec.json")}
    results = _score(spec, models, populations, fingerprint)
    target = folder / "scored"
    save_report(target, results, _report(results))
    return {**status, "report": str(target / "report.md"), "sha256": digest(results)}
