"""Read-only replay of reference v0 and exploratory subsets of the same test rows."""

import os
import re
import unicodedata
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Literal, get_args

import polars as pl
from pydantic import Field, TypeAdapter, model_validator

from . import layer_review
from . import reference_v0 as ref
from .artifacts import digest, write_json
from .datasets.loaders import prepare
from .datasets.overlap import connected_groups
from .datasets.public import LANGUAGES
from .evaluation.metrics import decision, metrics
from .evaluation.slice_gaps import changes
from .registry import load_config
from .reporting import number
from .schemas import Contract, ModelInput, Name, Text

Step = Literal["auto", "sample", "packets", "compare", "reviewed"]
Lexicon = Literal[
    "negation_marker",
    "contrast_marker",
    "slang_marker",
    "question_marker",
    "indonesian_anchor",
    "english_anchor",
]
EMOJI = r"\p{Emoji_Presentation}|\p{Extended_Pictographic}\uFE0F|[0-9#*]\uFE0F?\u20E3"


class Rules(Contract):
    name: Literal["public-layers"]
    version: Literal[1]
    short_max: int = Field(gt=0)
    long_min: int
    indonesian: dict[Lexicon, tuple[Text, ...]]

    @model_validator(mode="after")
    def check_rules(self):
        if self.long_min <= self.short_max or self.indonesian.keys() != set(get_args(Lexicon)):
            raise ValueError("Require all lexicons and non-overlapping length limits")
        for terms in self.indonesian.values():
            if not terms or any(not re.fullmatch("[a-z]+", t) for t in terms):
                raise ValueError("Use nonempty lists of lowercase lexical tokens")
        if set(self.indonesian["english_anchor"]).intersection(
            self.indonesian["indonesian_anchor"]
        ):
            raise ValueError("Language markers must be disjoint")
        return self


def markers(inputs: list[ModelInput], rules: Rules) -> dict[str, dict[str, bool]]:
    """Only text and identity enter the marker extraction step."""
    emoji = pl.Series([r.text for r in inputs]).str.contains(EMOJI)
    result = {}
    for row, has_emoji in zip(inputs, emoji, strict=True):
        text = unicodedata.normalize("NFKC", row.text).casefold()
        words = re.findall(r"[^\W_]+", text)
        tokens = set(words)
        hits = {k: not tokens.isdisjoint(v) for k, v in rules.indonesian.items()}
        ind, eng = hits.pop("indonesian_anchor"), hits.pop("english_anchor")
        result[row.example_id] = {
            "emoji": has_emoji,
            "question_mark": "?" in text,
            "short": len(words) <= rules.short_max,
            "long": len(words) >= rules.long_min,
            **hits,
            "mixed_lexicon": ind and eng,
        }
    return result


def _contrast(groups, partition, systems, decisions, task, settings):
    scores = []
    for side in (0, 1):
        rows = [r for g in groups for r in g if partition.get(r.example_id) == side]
        models = {}
        for model, labels in decisions.items():
            models[model] = metrics(rows, labels, task)
            models[model]["truncated"] = sum(systems[model][r.example_id].truncated for r in rows)
        scores.append({"rows": len(rows), "models": models})
    comparisons = changes(groups, partition, decisions, task, settings, scores)
    return {"selected": scores[0], "reference": scores[1], "comparisons": comparisons}


def _partitions(rows, flags, reviewed):
    for name in next(iter(flags.values())):
        if name not in ("emoji", "question_mark", "short", "long") and rows[0].language != "ind":
            continue
        yield f"marker:{name}", {r.example_id: int(not flags[r.example_id][name]) for r in rows}
    yield (
        "length:short_vs_long",
        {
            r.example_id: int(flags[r.example_id]["long"])
            for r in rows
            if flags[r.example_id]["short"] or flags[r.example_id]["long"]
        },
    )
    if not reviewed:
        return
    for key in ("register", *get_args(layer_review.Feature)):
        yes = "informal" if key == "register" else "yes"
        yield (
            f"review:{key}",
            {
                r.example_id: int(reviewed[r.example_id][key] != yes)
                for r in rows
                if r.example_id in reviewed and reviewed[r.example_id][key] != "uncertain"
            },
        )


def _analyze(inputs, saved, rules, reviews):
    manifest, gold, systems = saved
    source = manifest.run_id.split("-")[-1]
    flags = markers(inputs, rules)
    reviewed = {
        r.example_id: reviews[key]
        for r in inputs
        if (key := layer_review.item_id(source, r)) in reviews
    }
    groups = connected_groups(gold)
    languages = LANGUAGES if source == "nusax" else ("ind",)
    output = {}
    scoring = manifest.experiment.scoring
    for rule in ("unrestricted", "polarity_only") if scoring.binary_rule else (None,):
        baseline = ref.analyze(manifest, gold, systems, rule)
        decisions = {
            name: {k: decision(p, rule) for k, p in predictions.items()}
            for name, predictions in systems.items()
        }
        slices = {}
        for language in languages:
            blocks = [[r for r in g if r.language == language] for g in groups]
            blocks = [g for g in blocks if g]
            rows = [r for g in blocks for r in g]
            local_reviews = {
                r.example_id: reviewed[r.example_id] for r in rows if r.example_id in reviewed
            }
            contrasts = {}
            for key, partition in _partitions(rows, flags, local_reviews):
                contrasts[key] = _contrast(
                    blocks, partition, systems, decisions, manifest.dataset.task, scoring
                )
            slices[language] = {"reviewed_rows": len(local_reviews), "contrasts": contrasts}
        output[baseline["rule"]] = {"layer_a": baseline, "layer_b": slices}
    return {"input_fingerprint": manifest.input_fingerprint, "rules": output}


def _report(results):
    policy = results["policy"]
    lines = [
        "# Public benchmark and exploratory diagnostics",
        "",
        (
            "Reference v0, Track A. Nuansa reports training exposure to all four sources. "
            "Official and controlled populations overlap. PRDECT-ID covers the full corpus."
        ),
        "",
        (
            "Layer B compares a marker with its absence, or a reviewed feature with its "
            "reviewed absence. Register compares informal with formal. Unknown and unreviewed "
            "items enter neither side. Markers describe wording only."
        ),
        "",
        (
            "Negative FPR uses neutral and positive gold on three-class tasks and positive "
            "gold on binary tasks. A dash means undefined or withheld. No confirmatory tests."
        ),
        "",
        "## Layer A: full test populations",
        "",
        "| Run | Rule | Slice | Model | Rows | Macro-F1 | Accuracy | Negative recall | Negative FPR | Neutral output |",
        "|---|---|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    diagnostic = [
        "",
        "## Layer B: within-language subsets",
        "",
        (
            f"Short: ≤{policy['short_max']} tokens. Long: ≥{policy['long_min']} tokens. "
            f"The direct length comparison omits intermediate lengths."
        ),
        (
            "Each cell gives selected / reference. Group counts are by gold class in canonical order. "
            "The JSON report contains class scores, truncation counts and paired changes for every model pair."
        ),
    ]
    gap_rows = [
        "",
        "## Changes in macro-F1 gaps",
        "",
        (
            "Gap = left minus right. Change = selected gap minus reference gap. "
            "Intervals are descriptive. Treat intervals spanning zero as compatible with sampling noise."
        ),
        "",
        "| Run | Rule | Language | Feature | Left / right | Selected gap | Reference gap | Change | 95% interval | Valid draws |",
        "|---|---|---|---|---|---:|---:|---:|---|---:|",
    ]
    for run, values in results["runs"].items():
        for rule, layers in values["rules"].items():
            for key, models in layers["layer_a"]["scores"].items():
                for name, row in models.items():
                    rates = " | ".join(
                        number(row[k])
                        for k in (
                            "macro_f1",
                            "accuracy",
                            "negative_recall",
                            "negative_fpr",
                            "neutral_prediction_rate",
                        )
                    )
                    lines.append(f"| {run} | {rule} | {key} | {name} | {row['scored']} | {rates} |")
            for language, data in layers["layer_b"].items():
                diagnostic.extend(
                    [
                        "",
                        f"### {run} · {rule} · {language}",
                        "",
                        f"Reviewed rows: {data['reviewed_rows']}.",
                        "",
                        "| Feature | Rows | Groups by class | Model | Macro-F1 | Accuracy | Negative recall | Negative FPR |",
                        "|---|---:|---|---|---:|---:|---:|---:|",
                    ]
                )
                for key, c in data["contrasts"].items():
                    sides = [c["selected"], c["reference"]]
                    n = " / ".join(str(s["rows"]) for s in sides)
                    groups = " / ".join(
                        ",".join(map(str, s["groups_by_class"].values())) for s in sides
                    )
                    for name in sides[0]["models"]:
                        scores = " | ".join(
                            " / ".join(number(s["models"][name][k]) for s in sides)
                            for k in ("macro_f1", "accuracy", "negative_recall", "negative_fpr")
                        )
                        diagnostic.append(f"| {key} | {n} | {groups} | {name} | {scores} |")
                    for pair in c["comparisons"]["pairs"]:
                        if pair["metric"] != "macro_f1" or pair["change"] is None:
                            continue
                        a, b = pair["gaps"]
                        ci = pair["ci95"]
                        interval = "—" if ci is None else f"[{number(ci[0])}, {number(ci[1])}]"
                        gap_rows.append(
                            f"| {run} | {rule} | {language} | {key} | {pair['left']} / {pair['right']} "
                            f"| {number(a)} | {number(b)} | {number(pair['change'])} | {interval} "
                            f"| {pair['valid_draws']} |"
                        )
    return "\n".join([*lines, *diagnostic, *gap_rows, ""])


def run(name: str, step: Step) -> dict:
    step = TypeAdapter(Step).validate_python(step)
    folder = Path("private/layers") / TypeAdapter(Name).validate_python(name)
    if name == "data" or any(p.is_symlink() for p in (folder.parent.parent, folder.parent, folder)):
        raise ValueError("Use a private layer run without symlinks")
    spec, models = ref.locked_suite()
    rules = load_config("benchmarks", "public-layers", Rules)
    plan = layer_review.read_plan(folder) if step != "auto" else None
    scoring = step in ("auto", "reviewed")
    official, verified = {}, {}
    for key in ref.experiments(spec):
        _, _, protocol, source = key.split("-")
        requested = plan and protocol == "official" and source in plan.sources
        if not scoring and not requested:
            continue
        _, dataset, _ = ref.resolve(key)
        if requested:
            ref.check_support(key, dataset.examples)
            official[source] = dataset
        if scoring:
            inputs, gold = prepare(dataset)
            frozen = tuple(digest([r.model_dump() for r in rows]) for rows in (inputs, gold))
            saved = ref.check_saved(key, spec, models, frozen)
            if saved[0].dataset != dataset.manifest:
                raise ValueError("Saved dataset manifest differs from frozen01")
            verified[key] = inputs, saved
    reviews, summary = {}, None
    if plan:
        reviews, summary = layer_review.review(folder, step, plan, official)
        if not scoring:
            return summary
    result = {
        "analysis": "exploratory",
        "suite": spec.name,
        "audit": spec.audit,
        "policy": rules.model_dump(),
        "emoji_pattern": EMOJI,
        "unicode": unicodedata.unidata_version,
        "polars": pl.__version__,
        "review": summary,
        "runs": {
            k: _analyze(inputs, saved, rules, reviews) for k, (inputs, saved) in verified.items()
        },
    }
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    target = folder / step
    text = _report(result)
    with TemporaryDirectory(dir=folder) as tmp:
        output = Path(tmp)
        write_json(output / "scores.json", result)
        (output / "report.md").write_text(text, encoding="utf-8")
        if target.is_symlink():
            raise ValueError("Unexpected layer report link")
        if target.exists():
            for path in output.iterdir():
                other = target / path.name
                if (
                    other.is_symlink()
                    or not other.is_file()
                    or path.read_bytes() != other.read_bytes()
                ):
                    raise ValueError("Changed layer report; use a new run for amendments")
        else:
            os.rename(output, target)
    return {"runs": len(verified), "report": str(target / "report.md"), "sha256": digest(result)}
