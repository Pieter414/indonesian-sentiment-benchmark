"""Check the six-model comparison and render aggregate-only public tables."""

import json
from itertools import combinations
from math import isclose

from reference_tables import table

from sentbench.artifacts import digest
from sentbench.benchmark import experiments, suite
from sentbench.datasets.public import LANGUAGES
from sentbench.reporting import number
from sentbench.roster import catalog
from sentbench.track_a import ROOT


def gap(pair, left):
    delta = pair["macro_f1_delta"]
    if pair["ci95"] is None:
        return f"{number(delta if left == pair['left'] else -delta)} [—]"
    low, high = pair["ci95"]
    if left != pair["left"]:
        delta, low, high = -delta, -high, -low
    return f"{number(delta)} [{number(low)}, {number(high)}]"


def render(results):
    spec = suite()
    models = {k: v["name"] for k, v in catalog()["track_a"].items()}
    base, large, ensemble = (models[k] for k in ("A01", "A02", "A03"))
    expected_pairs = {frozenset(pair) for pair in combinations(models.values(), 2)}
    pooled, gaps, questions, languages, orderings = [], [], [], [], []
    sources = {"smsa": "SmSA", "nusax": "NusaX", "indolem": "IndoLEM", "prdect_id": "PRDECT-ID"}
    for key, config in experiments(spec).items():
        name = key.replace("reference-v0-", "track-a-v1-")
        run = results["runs"][name]
        _, _, protocol, source = key.split("-")
        label = f"{sources[source]} {protocol}"
        size = getattr(spec.sources[source], protocol)
        rules = ("unrestricted", "polarity_only") if config.scoring.binary_rule else ("argmax",)
        for rule in rules:
            title = label if rule == "argmax" else f"{label} {rule.replace('_', ' ')}"
            report = run["original"][rule]
            if (
                report["run"] != name
                or report["rule"] != rule
                or report["prediction_fingerprint"] != results["components"][name]["combined"]
            ):
                raise ValueError(f"{title}: report identity mismatch")
            scores = report["scores"]["pooled"]
            if set(scores) != set(models.values()) or any(
                row["scored"] != size or row["failed"] for row in scores.values()
            ):
                raise ValueError(f"{title}: incomplete population")
            comp = report["comparisons"]
            pairs = {frozenset((p["left"], p["right"])): p for p in comp["pairs"]}
            if (
                comp["withheld"]
                or pairs.keys() != expected_pairs
                or len(pairs) != len(comp["pairs"])
            ):
                raise ValueError(f"{title}: missing or duplicate pair")
            for p in pairs.values():
                delta = scores[p["left"]]["macro_f1"] - scores[p["right"]]["macro_f1"]
                if not isclose(p["macro_f1_delta"], delta, abs_tol=1e-12):
                    raise ValueError(f"{title}: inconsistent pairwise difference")
            pooled.append([title, size, *(number(scores[m]["macro_f1"]) for m in models.values())])
            (valid,) = {p["valid_draws"] for p in pairs.values()}
            gaps.append(
                [
                    title,
                    valid,
                    *(
                        gap(pairs[frozenset((ensemble, other))], ensemble)
                        for other in (base, large)
                    ),
                ]
            )
            if source == "nusax":
                for lang in LANGUAGES:
                    row = report["scores"][lang]
                    languages.append(
                        [
                            f"{protocol} {lang}",
                            *(number(row[m]["macro_f1"]) for m in models.values()),
                        ]
                    )
            if protocol == "official":
                controlled = results["runs"][name.replace("official", "controlled")]["original"][
                    rule
                ]
                for subset in ("pooled", *report["language_comparisons"]):
                    other = controlled["scores"][subset]
                    current = report["scores"][subset]
                    reversed_pairs, ties = [], []
                    for a, b in combinations(models, 2):
                        left, right = models[a], models[b]
                        before = other[left]["macro_f1"] - other[right]["macro_f1"]
                        after = current[left]["macro_f1"] - current[right]["macro_f1"]
                        if before * after < 0:
                            reversed_pairs.append(f"{a}/{b}")
                        elif not before or not after:
                            ties.append(f"{a}/{b}")
                    orderings.append(
                        [
                            f"{sources[source]} {rule} {subset}",
                            ", ".join(reversed_pairs) or "none",
                            ", ".join(ties) or "none",
                        ]
                    )
        if source != "indolem":
            continue
        marker = run["markers"]["ind:question_mark"]
        for side, flag in (("selected", "with ?"), ("reference", "without ?")):
            raw = marker["unrestricted"][side]
            for model_id, model in models.items():
                score = raw["models"][model]
                forced = marker["polarity_only"][side]["models"][model]
                changes = raw["sensitivity"][model]
                correct, wrong = changes["neutral_to_correct"], changes["neutral_to_wrong"]
                if (
                    correct + wrong != sum(row[2] for row in score["confusion"]["counts"])
                    or forced["scored"] != score["scored"]
                    or correct
                    != sum(
                        forced["confusion"]["counts"][i][i] - score["confusion"]["counts"][i][i]
                        for i in (0, 1)
                    )
                ):
                    raise ValueError(f"{label}: neutral transitions do not reconcile")
                questions.append(
                    [
                        f"{protocol} {flag} {model_id}",
                        raw["rows"],
                        correct,
                        wrong,
                        number(score["macro_f1"]),
                        number(forced["macro_f1"]),
                        number(changes["macro_f1_change"]),
                    ]
                )

    print("# Public Track A · exploratory results\n")
    print("A01 Nuansa Base, A02 Nuansa Large, A03 their equal probability ensemble,")
    print("A04 Cardiff, A05 mdhugol, A06 Indonesian RoBERTa. Protocols overlap.")
    print("Nuansa reports exposure to all sources. A06 reports SmSA fine-tuning.")
    print("PRDECT-ID covers the full corpus. IndoLEM uses fold 0.")
    table("Pooled macro-F1", ["Population", "Rows", *models], pooled)
    table("Ensemble gaps", ["Population", "Valid draws", "A03 − A01", "A03 − A02"], gaps)
    print("\nIndividual 95% intervals from 10,000 paired group draws, seed 20261215.")
    print(
        "Intervals that include zero are consistent with sampling noise. No multiplicity adjustment."
    )
    table(
        "IndoLEM binary decisions",
        [
            "Subset",
            "Rows",
            "Forced correct",
            "Forced wrong",
            "Unrestricted",
            "Polarity only",
            "Δ F1",
        ],
        questions,
    )
    print("\nCorrect and wrong refer to binary gold for previously neutral decisions.")
    print("Punctuation alone cannot establish intent. Both F1 columns use the same predictions.")
    table("NusaX macro-F1 by language", ["Population", *models], languages)
    print("\nOnly three positive groups contribute to controlled NusaX.")
    table(
        "Controlled to official ordering changes",
        ["Task", "Reversals", "Ties on either side"],
        orderings,
    )
    print("\nSigns use unrounded macro-F1. A reversal alone does not establish a reliable change.")


if __name__ == "__main__":
    result = json.loads((ROOT / "scored/scores.json").read_bytes())
    if result["spec_sha256"] != digest(json.loads((ROOT / "prepared/spec.json").read_bytes())):
        raise ValueError("Track A specification changed")
    render(result)
