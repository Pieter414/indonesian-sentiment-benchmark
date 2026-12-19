"""Render aggregate reference-v0 results without opening gold or predictions."""

import json
from itertools import combinations

from sentbench.artifacts import run_dir
from sentbench.benchmark import experiments, suite
from sentbench.datasets.public import LANGUAGES
from sentbench.reporting import number
from sentbench.schemas import LABELS


def table(title, columns, rows):
    print(f"\n## {title}\n")
    print("|", " | ".join(columns), "|")
    print("| --- |" + " ---: |" * (len(columns) - 1))
    for row in rows:
        print("|", " | ".join(map(str, row)), "|")


def interval(pair):
    lo, hi = pair["ci95"] or (None, None)
    return f"{number(pair['macro_f1_delta'])} [{number(lo)}, {number(hi)}]"


def collect(spec):
    sources = {"smsa": "SmSA", "nusax": "NusaX", "indolem": "IndoLEM", "prdect_id": "PRDECT-ID"}
    results = {}
    for name, config in experiments(spec).items():
        _, _, protocol, source = name.split("-")
        rules = ("unrestricted", "polarity_only") if config.scoring.binary_rule else ("argmax",)
        first = None
        for rule in rules:
            path = run_dir(name) / f"reference-{rule}.json"
            result = json.loads(path.read_bytes())
            if result["run"] != name or result["rule"] != rule:
                raise ValueError(f"{name}: incorrect report identity")
            identity = result["prediction_fingerprint"], result["gold_fingerprint"]
            if first and identity != first:
                raise ValueError(f"{name}: binary reports use different records")
            first = identity
            if any(
                result["scores"]["pooled"][m]["scored"] != getattr(spec.sources[source], protocol)
                for m in spec.models
            ):
                raise ValueError(f"{name}: incomplete coverage")
            key = f"{sources[source]} {protocol}"
            if rule != "argmax":
                key += " " + rule.replace("_", " ")
            results[key] = result
    return results


def render(spec):
    results = collect(spec)
    models = spec.models
    pairs = list(combinations(models, 2))
    headers = ["Nuansa Base", "mdhugol", "Cardiff"]
    gaps = ["N − M", "N − C", "M − C"]
    print("# Public reference v0: aggregate tables\n")
    print("N = Nuansa Base, M = mdhugol, C = Cardiff. A dash marks an undefined value.")
    print("IndoLEM uses fold 0. PRDECT-ID covers the full corpus. Nuansa reports training")
    print("on all four sources, including NusaX ind, jav, sun and eng. Protocols overlap.")
    print("Controlled NusaX has only three positive groups. All results are descriptive.")
    table(
        "Pooled macro-F1",
        ["Population", "Rows", "Groups", *headers],
        (
            [
                key,
                r["scores"]["pooled"][models[0]]["scored"],
                r["comparisons"]["groups"],
                *(number(r["scores"]["pooled"][m]["macro_f1"]) for m in models),
            ]
            for key, r in results.items()
        ),
    )
    table(
        "Unrestricted neutral prediction rate on binary gold",
        ["Population", *headers],
        (
            [key, *(number(r["scores"]["pooled"][m]["neutral_prediction_rate"]) for m in models)]
            for key, r in results.items()
            if r["rule"] == "unrestricted"
        ),
    )
    contrasts = []
    classes = []
    for key, result in results.items():
        sections = {"pooled": result["comparisons"], **result["language_comparisons"]}
        for section, comp in sections.items():
            label = key if section == "pooled" else f"{key} {section}"
            scores = result["scores"][section]
            pair_scores = {(p["left"], p["right"]): p for p in comp["pairs"]}
            (valid,) = {p["valid_draws"] for p in comp["pairs"]}
            contrasts.append([label, valid, *(interval(pair_scores[pair]) for pair in pairs)])
            if result["rule"] == "argmax":
                classes.append(
                    [
                        label,
                        "/".join(str(scores[models[0]]["gold_counts"][c]) for c in LABELS),
                        *(
                            "/".join(number(scores[m]["per_class"][c]["f1"]) for c in LABELS)
                            for m in models
                        ),
                    ]
                )
    for protocol in ("controlled", "official"):
        result = results[f"NusaX {protocol}"]
        rows = []
        lowest = dict.fromkeys(models, 0)
        leads = dict.fromkeys(models, 0)
        for lang in LANGUAGES:
            scores = result["scores"][lang]
            for m in models:
                per_class = scores[m]["per_class"]
                lowest[m] += per_class["neutral"]["f1"] < min(
                    per_class["negative"]["f1"], per_class["positive"]["f1"]
                )
                leads[m] += all(
                    scores[m]["macro_f1"] > scores[k]["macro_f1"] for k in models if k != m
                )
            rows.append([lang, *(number(scores[m]["macro_f1"]) for m in models)])
        rows.append(["Mean", *(number(result["equal_language_macro_f1"][m]) for m in models)])
        rows.append(["Strict leads", *(leads[m] for m in models)])
        rows.append(["Neutral F1 strictly lowest", *(lowest[m] for m in models)])
        table(f"NusaX {protocol}: macro-F1 by language", ["Language", *headers], rows)
    table(
        "Three-class F1: negative / neutral / positive", ["Population", "Gold", *headers], classes
    )
    table("Paired macro-F1 gaps and 95% intervals", ["Population", "Valid", *gaps], contrasts)
    print("\nIndividual percentile intervals use 10,000 paired connected-group draws")
    print("with seed 20261215. Draws missing a gold class are invalid. Gaps with intervals")
    print("covering zero are indistinguishable from sampling noise. No multiplicity adjustment.")
    table(
        "Neutral contribution to each pooled macro-F1 gap",
        ["Population", *gaps],
        (
            [
                key,
                *(
                    number(
                        (s[a]["per_class"]["neutral"]["f1"] - s[b]["per_class"]["neutral"]["f1"])
                        / 3
                    )
                    for a, b in pairs
                ),
            ]
            for key, r in results.items()
            if r["rule"] == "argmax"
            for s in [r["scores"]["pooled"]]
        ),
    )
    print("\nEach entry is the difference in neutral F1 divided by three, in macro-F1 units.")
    print("The negative and positive contributions can reinforce or offset it.")
    changes = []
    for key, r in results.items():
        if " controlled" not in key:
            continue
        official = results[key.replace(" controlled", " official")]
        differences = []
        for a, b in pairs:
            reversals = []
            for section in ("pooled", *r["language_comparisons"]):
                c, o = (
                    scores[a]["macro_f1"] - scores[b]["macro_f1"]
                    for scores in (r["scores"][section], official["scores"][section])
                )
                if c * o < 0:
                    reversals.append(section)
                elif c == 0 or o == 0:
                    reversals.append(f"{section} (tie)")
            differences.append(", ".join(reversals) or "none")
        changes.append([key.replace(" controlled", ""), *differences])
    table("Ordering reversals across protocols", ["Source and rule", *gaps], changes)
    print("\nReversals use opposite signs of unrounded gaps. Ties are labeled separately.")
    print("A reversal alone cannot distinguish a real change from sampling noise.")
    table(
        "Shared errors",
        ["Population", "N & M", "N & C", "M & C", "All", "Same wrong label", "Gold −/0/+"],
        (
            [
                key,
                *(errors["pair_including_all"][f"{a}/{b}"] for a, b in pairs),
                errors["all"],
                errors["all_same_wrong_label"],
                "/".join(str(errors["all_by_gold"].get(c, 0)) for c in LABELS),
            ]
            for key, r in results.items()
            for errors in [r["shared_errors"]]
        ),
    )
    print("\nPair counts include errors shared by all three. The final columns refer to all-three")
    print("errors. Binary gold has no neutral examples.")
    table(
        "Truncation and macro-F1 on common untruncated inputs",
        ["Population", "Truncated N/M/C", "Common rows", *headers],
        (
            [
                key,
                "/".join(str(r["scores"]["pooled"][m]["truncated"]) for m in models),
                common[models[0]]["scored"],
                *(number(common[m]["macro_f1"]) for m in models),
            ]
            for key, r in results.items()
            for common in [r["scores"]["common_untruncated"]]
        ),
    )


if __name__ == "__main__":
    render(suite())
