"""One-pass completion of the public reference suite and aggregate-only replay."""

import argparse
import os
from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean

from .artifacts import digest, read_run, run_dir, write_json
from .benchmark import experiments, suite
from .datasets.loaders import prepare
from .datasets.overlap import connected_groups
from .datasets.public import LANGUAGES, SOURCES
from .evaluation.metrics import decision, metrics
from .evaluation.statistics import compare
from .registry import load_config, resolve
from .reporting import number
from .schemas import LABELS, Model, labels_for

BASELINE = "reference-v0-controlled-smsa"
REMAINING = (
    "reference-v0-controlled-nusax",
    "reference-v0-official-nusax",
    "reference-v0-controlled-indolem",
    "reference-v0-official-indolem",
    "reference-v0-controlled-prdect_id",
    "reference-v0-official-prdect_id",
    "reference-v0-official-smsa",
)
# public02: rows per language in canonical order, connected groups by class.
NUSAX = {
    "controlled": ((10, 20, 3), (10, 20, 3)),
    "official": ((153, 96, 151), (152, 96, 151)),
}


def check_support(name, gold):
    if any(row.annotation_status != "eligible" or row.split != "test" for row in gold):
        raise ValueError(f"{name}: expected eligible test rows only")
    if name.endswith("-nusax"):
        groups = connected_groups(gold)
        per_language, by_class = NUSAX[name.split("-")[2]]
        expected = Counter(
            {(lang, label): n for lang in LANGUAGES for label, n in zip(LABELS, per_language)}
        )
        if (
            Counter((r.language, r.label) for r in gold) != expected
            or Counter(g[0].label for g in groups) != dict(zip(LABELS, by_class))
            or any(
                len({r.label for r in group}) != 1
                or Counter(r.language for r in group)
                != dict.fromkeys(LANGUAGES, len(group) // len(LANGUAGES))
                for group in groups
            )
        ):
            raise ValueError(f"{name}: NusaX language or connected group support changed")


def check_saved(name, spec, models, frozen=None):
    manifest, gold, systems = read_run(name)
    _, _, protocol, source = name.split("-")
    if (
        manifest.experiment != experiments(spec)[name]
        or manifest.models != models
        or manifest.dataset.population != "public"
        or manifest.dataset.source != SOURCES[source].revision
        or manifest.dataset.task != SOURCES[source].task
        or len(gold) != getattr(spec.sources[source], protocol)
    ):
        raise ValueError(f"{name}: saved configuration or split differs from reference v0")
    if frozen and (manifest.input_fingerprint, manifest.gold_fingerprint) != frozen:
        raise ValueError(f"{name}: saved inputs or gold differ from frozen01")
    check_support(name, gold)
    for model, index in systems.items():
        failed = sum(p.status != "ok" for p in index.values())
        if failed or any(p.truncated is None for p in index.values()):
            raise ValueError(f"{name}: {model} has {failed} failures or missing truncation data")
    return manifest, gold, systems


def preflight(spec, models):
    frozen = {}
    for name in (BASELINE, *REMAINING):
        _, dataset, _ = resolve(name)
        inputs, gold = prepare(dataset)
        check_support(name, gold)
        frozen[name] = tuple(digest([r.model_dump() for r in rows]) for rows in (inputs, gold))
        saved = run_dir(name).exists()
        if name == BASELINE or saved:
            check_saved(name, spec, models, frozen[name])
        print(name, len(gold), "replay" if saved else "pending", flush=True)
    return frozen


def run_remaining(spec, models, frozen):
    from .inference import predict

    if os.environ.get("CUDA_VISIBLE_DEVICES") not in {"0", "1"}:
        raise ValueError("Select exactly one free GPU with CUDA_VISIBLE_DEVICES=0 or 1")
    for name in REMAINING:
        folder = run_dir(name)
        if not folder.exists():
            # Reserve before loading any weights. An interrupted attempt needs review.
            folder.mkdir(mode=0o700)
            print("Predicting", name, flush=True)
            predict(name, name)
        manifest, _, _ = check_saved(name, spec, models, frozen[name])
        print(name, manifest.counts, flush=True)


def shared_errors(rows, decisions):
    wrong = {
        name: {r.example_id for r in rows if labels[r.example_id] != r.label}
        for name, labels in decisions.items()
    }
    common = set.intersection(*wrong.values())
    return {
        "pair_including_all": {
            f"{a}/{b}": len(wrong[a] & wrong[b]) for a, b in combinations(wrong, 2)
        },
        "all": len(common),
        "all_by_gold": dict(Counter(r.label for r in rows if r.example_id in common)),
        "all_same_wrong_label": sum(
            len({labels[key] for labels in decisions.values()}) == 1 for key in common
        ),
    }


def analyze(manifest, gold, systems, rule):
    task = manifest.dataset.task
    settings = manifest.experiment.scoring.model_copy(update={"binary_rule": rule})
    decisions = {
        name: {key: decision(p, rule) for key, p in index.items()}
        for name, index in systems.items()
    }
    groups = connected_groups(gold)
    slices = {"pooled": gold}
    for truncated, key in ((False, "common_untruncated"), (True, "any_truncated")):
        slices[key] = [
            row
            for row in gold
            if any(index[row.example_id].truncated for index in systems.values()) == truncated
        ]
    nusax = manifest.run_id.endswith("-nusax")
    if nusax:
        # Keep groups in pooled order so the same seeded draws select the same
        # source groups in every language, including the double family.
        for lang in LANGUAGES:
            slices[lang] = [r for group in groups for r in group if r.language == lang]
    scores = {}
    comparisons = {}
    for key, rows in slices.items():
        scores[key] = {}
        for name, labels in decisions.items():
            row = metrics(rows, labels, task)
            row["truncated"] = sum(systems[name][r.example_id].truncated for r in rows)
            scores[key][name] = row
        if key == "pooled" or key in LANGUAGES:
            for row in scores[key].values():
                row.update(expected_failures=0, matched_failures=0)
            comparisons[key] = compare(rows, decisions, task, settings, scores[key])
    return {
        "run": manifest.run_id,
        "rule": rule or "argmax",
        "prediction_fingerprint": manifest.prediction_fingerprint,
        "gold_fingerprint": manifest.gold_fingerprint,
        "groups_by_class": {
            label: sum(any(r.label == label for r in group) for group in groups)
            for label in labels_for(task)
        },
        "scores": scores,
        "equal_language_macro_f1": {
            name: mean(scores[lang][name]["macro_f1"] for lang in LANGUAGES) for name in systems
        }
        if nusax
        else {},
        "comparisons": comparisons.pop("pooled"),
        "language_comparisons": comparisons,
        "shared_errors": shared_errors(gold, decisions),
    }


def summary(result):
    comp = result["comparisons"]
    scores = result["scores"]
    lines = [
        (
            f"\n{result['run']} {result['rule']} | {comp['groups']} groups "
            f"| groups by gold {result['groups_by_class']}"
        ),
        f"Gold rows {next(iter(scores['pooled'].values()))['gold_counts']}",
        "slice model n truncated accuracy macro-F1 F1(-/0/+) neutral-output",
    ]
    for key, models in scores.items():
        for model, row in models.items():
            f1 = "/".join(number(row["per_class"].get(c, {}).get("f1")) for c in LABELS)
            lines.append(
                f"{key} {model} {row['scored']} {row['truncated']} "
                f"{number(row['accuracy'])} {number(row['macro_f1'])} {f1} "
                f"{number(row['neutral_prediction_rate'])}"
            )
    for name, value in result["equal_language_macro_f1"].items():
        lowest = 0
        for lang in LANGUAGES:
            classes = scores[lang][name]["per_class"]
            lowest += classes["neutral"]["f1"] < min(
                classes["negative"]["f1"], classes["positive"]["f1"]
            )
        lines.append(
            f"Equal-language macro-F1 {name} {number(value)}; "
            f"neutral strictly lowest in {lowest}/{len(LANGUAGES)} languages"
        )
    for key, comparison in {"pooled": comp, **result["language_comparisons"]}.items():
        for pair in comparison["pairs"]:
            lo, hi = pair["ci95"] or (None, None)
            lines.append(
                f"{key} {pair['left']} minus {pair['right']} {number(pair['macro_f1_delta'])} "
                f"descriptive 95% [{number(lo)}, {number(hi)}] "
                f"{pair['valid_draws']}/{comp['requested_draws']} valid"
            )
            if result["rule"] == "argmax":
                left, right = (scores[key][pair[k]]["per_class"] for k in ("left", "right"))
                contribution = (left["neutral"]["f1"] - right["neutral"]["f1"]) / 3
                lines[-1] += f"; neutral contribution {number(contribution)}"
    lines.append(f"Shared errors {result['shared_errors']}")
    return lines


def protocol_gaps(results):
    lines = ["\nPaired macro-F1 gaps: controlled / official. Signs describe point estimates only."]
    for (source, rule, protocol), controlled in results.items():
        if protocol != "controlled":
            continue
        official = results[source, rule, "official"]
        for a, b in combinations(controlled["pooled"], 2):
            for key in ("pooled", *LANGUAGES) if source == "nusax" else ("pooled",):
                c, o = (
                    scores[key][a]["macro_f1"] - scores[key][b]["macro_f1"]
                    for scores in (controlled, official)
                )
                flag = " reversal" if c * o < 0 else " tie" if c == 0 or o == 0 else ""
                lines.append(f"{source} {rule} {key} {a}-{b} {number(c)} / {number(o)}{flag}")
    return lines


def replay(spec, models):
    lines = [
        "Descriptive public comparisons only. Nuansa reports exposure to all four sources.",
        "NusaX: reported languages ind/jav/sun/eng; controlled has three positive groups.",
        "PRDECT-ID: full corpus. Protocols overlap; changes also reflect selection.",
    ]
    results = {}
    for name in (*REMAINING, BASELINE):
        manifest, gold, systems = check_saved(name, spec, models)
        _, _, protocol, source = name.split("-")
        rules = (
            ("unrestricted", "polarity_only")
            if manifest.experiment.scoring.binary_rule
            else (None,)
        )
        for rule in rules:
            result = analyze(manifest, gold, systems, rule)
            write_json(run_dir(name) / f"reference-{result['rule']}.json", result)
            results[source, result["rule"], protocol] = result["scores"]
            lines.extend(summary(result))
    lines.extend(protocol_gaps(results))
    text = "\n".join(lines) + "\n"
    Path("results/reference-v0-summary.txt").write_text(text, encoding="utf-8")
    print(text)


def locked_suite():
    path = Path("configs/benchmarks/reference-v0.yaml")
    if sha256(path.read_bytes()).hexdigest() != (
        "94deac3d7186edc580411718d62a7a4e49c96dc697b4f3500a97368f0815215c"
    ):
        raise ValueError("Reference v0 configuration differs from the approved budget")
    spec = suite()
    return spec, tuple(load_config("models", key, Model) for key in spec.models)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "run", "replay"))
    action = parser.parse_args().action
    spec, models = locked_suite()
    if action != "replay":
        frozen = preflight(spec, models)
        if action == "check":
            return
        run_remaining(spec, models, frozen)
    replay(spec, models)


if __name__ == "__main__":
    main()
