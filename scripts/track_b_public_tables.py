"""Render disclosure-limited tables from verified Track B aggregates."""

from itertools import combinations
from math import isclose
from statistics import mean, stdev

from reference_tables import table

from sentbench.artifacts import digest
from sentbench.datasets.public import LANGUAGES
from sentbench.reporting import number
from sentbench.training.public_check import ROOT, read

SPEC = "5f01b5bbc729758de24dd230ccf78a1c60fbdd9f02b5f5c8b2b5bda92c7b2dca"
SCORES = "612d613daa8b011b2bf32a0beb336de6d0e72981d1b8075665d8a78933cb51de"
SOURCES = {"smsa": "SmSA", "nusax": "NusaX", "indolem": "IndoLEM", "prdect_id": "PRDECT-ID"}
CONTRASTS = (("B04", "B02"), ("B07", "B05"), ("B08", "B03"))


def pairs_for(panel, families):
    """Verify every pooled macro-F1 difference, including the orientation of its interval."""
    comparison = panel["comparisons"]
    if comparison["requested_draws"] != 10000 or comparison["seed"] != 20261215:
        raise ValueError("Changed bootstrap design")
    pairs = {}
    for pair in comparison["pairs"]:
        if pair["metric"] != "macro_f1":
            continue
        a, b = pair["left"], pair["right"]
        left, right = (panel["families"][k]["macro_f1"] for k in (a, b))
        delta = left["mean"] - right["mean"]
        if (
            not isclose(delta, pair["gaps"][0], abs_tol=1e-12)
            or (a, b) in pairs
            or not 2 <= pair["valid_draws"] <= 10000
            or pair["ci95"] is None
        ):
            raise ValueError("Missing or inconsistent paired estimate")
        if len(left["values"]) == len(right["values"]) == 3:
            sd = stdev(x - y for x, y in zip(left["values"], right["values"], strict=True))
            if not isclose(sd, pair["paired_seed_sd"], abs_tol=1e-12):
                raise ValueError("Seed gap mismatch")
        lo, hi = pair["ci95"]
        pairs[a, b] = (delta, lo, hi, pair["paired_seed_sd"], pair["valid_draws"])
        pairs[b, a] = (-delta, -hi, -lo, pair["paired_seed_sd"], pair["valid_draws"])
    if len(pairs) != len(families) * (len(families) - 1):
        raise ValueError("Incomplete pair inventory")
    return pairs


def gap(values):
    delta, lo, hi, sd, _ = values
    return f"{delta:+.4f} [{lo:+.4f}, {hi:+.4f}] / {number(sd)}"


def score(panel, code, metric="macro_f1"):
    return panel["families"][code][metric]["mean"]


def sensitivity(raw, forced, names):
    """Audit neutral transitions per fit before pooling counts across fitted seeds."""
    neutral = correct = 0
    for n in names:
        a, b = raw["models"][n], forced["models"][n]
        before, after = (x["confusion"]["counts"] for x in (a, b))
        count = sum(row[2] for row in before)
        recovered = sum(after[i][i] - before[i][i] for i in (0, 1))
        if (
            any(row[2] for row in after)
            or not 0 <= recovered <= count
            or any(after[i][j] < before[i][j] for i in (0, 1) for j in (0, 1))
            or [sum(r) for r in before] != [sum(r) for r in after]
        ):
            raise ValueError("Inconsistent binary transition")
        if "sensitivity" in raw:
            changes = raw["sensitivity"][n]
            if (changes["neutral_to_correct"], changes["neutral_to_wrong"]) != (
                recovered,
                count - recovered,
            ):
                raise ValueError("Question transition mismatch")
        neutral += count
        correct += recovered
    return neutral, correct


def displayable(sides):
    return all(side["rows"] >= 20 and min(side["groups_by_class"].values()) >= 5 for side in sides)


def marker_rows(title, run, rule, encoders):
    names = [n for fits in encoders.values() for n in fits]
    for key, feature in (
        ("question_mark", "?"),
        ("question_marker", "question word"),
        ("contrast_marker", "contrast"),
        ("short_vs_long", "short / long"),
        ("short_vs_long:common_untruncated", "short / long, common"),
    ):
        marker = run["markers"][f"ind:{key}"]
        sides = [marker[rule][k] for k in ("selected", "reference")]
        forced = marker.get("polarity_only")
        transitions = (
            {
                side: sensitivity(marker[rule][side], forced[side], names)
                for side in ("selected", "reference")
            }
            if forced
            else {}
        )
        if not displayable(sides):
            continue
        if key.endswith(":common_untruncated") and sides == [
            run["markers"]["ind:short_vs_long"][rule][k] for k in ("selected", "reference")
        ]:
            continue
        values = []

        def average(panel, metric):
            return number(mean(score(panel, c, metric) for c in encoders))

        for side, raw in zip(("selected", "reference"), sides, strict=True):
            changed, correct = transitions.get(side, (0, 0))
            values.append(
                [
                    raw["rows"],
                    number(raw["models"][names[0]]["gold_counts"]["negative"] / raw["rows"]),
                    average(raw, "neutral_prediction_rate"),
                    average(raw, "macro_f1"),
                    average(forced[side], "macro_f1") if forced else "—",
                    number(correct / changed) if min(correct, changed - correct) >= 5 else "—",
                ]
            )
        yield [title, feature, *[f"{x} / {y}" for x, y in zip(*values, strict=True)]]


def binary_gap(title, rule, panel, pairs, marker):
    """Describe the observed IndoBERTweet vs NusaBERT ordering under each rule."""
    a, b = "B03", "B04"
    x, y = (panel["families"][c]["macro_f1"]["values"] for c in (a, b))
    seeds = ", ".join(f"{u - v:+.4f}" for u, v in zip(x, y, strict=True))
    pooled = pairs[a, b]
    row = [title, rule, seeds, gap(pooled), pooled[-1]]
    sides = [marker["selected"], marker["reference"]]
    if not displayable(sides):
        return [*row, "—", "—"]
    pair = next(
        p
        for p in marker["comparisons"]["pairs"]
        if (p["metric"], p["left"], p["right"]) == ("macro_f1", a, b)
    )
    present, absent = (score(s, a) - score(s, b) for s in sides)
    if not isclose(pair["change"], present - absent, abs_tol=1e-12):
        raise ValueError("Inconsistent question contrast")
    change = gap((pair["change"], *pair["ci95"], pair["paired_seed_sd"], pair["valid_draws"]))
    return [*row, change, pair["valid_draws"]]


def render(plan, summary, saved):
    if (
        digest(plan) != SPEC
        or digest(saved) != SCORES
        or saved["spec"] != SPEC
        or saved["execution"] != digest(summary)
        or summary["spec"] != SPEC
        or saved["track"] != "B"
        or saved["runs"].keys() != plan["runs"].keys()
    ):
        raise ValueError("Unverified public comparison")
    families = plan["families"]
    encoders = {k: v for k, v in families.items() if len(v) == 3}
    times = summary["timing"]["completed_seconds"]
    total = sum(
        row["successful"] for report in summary["reports"].values() for row in report.values()
    )
    if total != plan["physical_predictions"] or len(encoders) != 7 or len(families) != 9:
        raise ValueError("Changed coverage")
    pooled, uncertainty, ranks, leaders, binary = [], [], [], [], []
    languages, contrasts, markers, context, reversals = [], [], [], [], []
    binary_gaps = []
    for source, label in SOURCES.items():
        for protocol in ("official", "controlled"):
            key = f"{protocol}-{source}"
            title = f"{label} {protocol}"
            run = saved["runs"][key]
            spec = plan["runs"][key]
            rule = spec["primary_rule"]
            primary = run["original"][rule]
            panel = primary["pooled"]
            size = spec["support"]["eligible"]
            if (
                size != panel["rows"]
                or panel["models"].keys() != summary["reports"].keys()
                or any(m["scored"] != size or m["failed"] for m in panel["models"].values())
            ):
                raise ValueError("Incomplete population")
            pairs = pairs_for(panel, families)
            pooled.append([title, size, *(number(score(panel, c)) for c in families)])
            uncertainty.append(
                [title, *(number(panel["families"][c]["macro_f1"]["sd"]) for c in encoders)]
            )
            ranking = panel["encoder_ranks"]
            order = sorted(encoders, key=lambda c: ranking["mean"][c])
            first, second = order[:2]
            leaders.append(
                [title, f"{first} − {second}", gap(pairs[first, second]), pairs[first, second][-1]]
            )
            ranks.append(
                [
                    title,
                    *(
                        f"{ranking['mean'][c]} ({','.join(str(r[c]) for r in ranking['by_seed'])})"
                        for c in encoders
                    ),
                ]
            )
            if protocol == "controlled":
                official = saved["runs"][f"official-{source}"]["original"][rule]["pooled"]
                changes = [
                    f"{a}/{b}"
                    for a, b in combinations(encoders, 2)
                    if (score(panel, a) - score(panel, b))
                    * (score(official, a) - score(official, b))
                    < 0
                ]
                reversals.append([label, len(changes), ", ".join(changes) or "—"])
            if source == "nusax":
                for lang in ("pooled", *LANGUAGES):
                    item = primary[lang]
                    estimates = pairs_for(item, families)
                    languages.append(
                        [f"{protocol} {lang}", *(number(score(item, c)) for c in families)]
                    )
                    contrasts.append(
                        [
                            f"{protocol} {lang}",
                            estimates[CONTRASTS[0]][-1],
                            *(gap(estimates[p]) for p in CONTRASTS),
                        ]
                    )
                languages.append(
                    [
                        f"{protocol} equal",
                        *(number(primary["equal_language_macro_f1"][c]["mean"]) for c in families),
                    ]
                )
            if rule == "unrestricted":
                forced = run["original"]["polarity_only"]["pooled"]
                for policy, data, estimates in (
                    (rule, panel, pairs),
                    ("polarity_only", forced, pairs_for(forced, families)),
                ):
                    binary_gaps.append(
                        binary_gap(
                            title,
                            policy,
                            data,
                            estimates,
                            run["markers"]["ind:question_mark"][policy],
                        )
                    )
                for code, names in families.items():
                    count, correct = sensitivity(panel, forced, names)
                    binary.append(
                        [
                            title,
                            code,
                            number(score(panel, code, "neutral_prediction_rate")),
                            number(score(panel, code)),
                            number(score(forced, code)),
                            number(score(forced, code) - score(panel, code)),
                            f"{correct} / {count - correct}"
                            if min(correct, count - correct) >= 5
                            else "—",
                            number(correct / count) if min(correct, count - correct) >= 5 else "—",
                        ]
                    )
            markers.extend(marker_rows(title, run, rule, encoders))
            common = primary["common_untruncated"]
            long = primary["any_truncated"]
            if common["rows"] + long["rows"] != size:
                raise ValueError("Truncation inventory mismatch")
            for subset, subset_name in ((common, "common"), (long, "any truncated")):
                support = next(iter(subset["models"].values()))["gold_counts"]
                if (
                    subset["rows"] < 20
                    or len(support) != len(spec["gold_labels"])
                    or min(support.values()) < 5
                ):
                    continue
                context.append(
                    [
                        f"{title} {subset_name}",
                        subset["rows"],
                        *(number(score(subset, c)) for c in encoders),
                    ]
                )
    print("# Track B · public results\n")
    print("B00 majority, B01 word and character TF-IDF, B02 IndoBERT, B03 IndoBERTweet,")
    print("B04 NusaBERT, B05 XLM-R, B06 ModernBERT, B07 mmBERT, B08 SEA-LION ModernBERT.")
    print("All encoders use the same controlled SmSA supervision. Each score averages")
    print("the metric across seeds 13, 37 and 71. The baselines each have one fit.")
    print("The two protocols share examples. IndoLEM uses fold 0; PRDECT-ID uses the full corpus.")
    print("Binary scores count neutral as an error unless marked forced. Keep tasks separate.")
    table("Primary macro-F1", ["Population", "Rows", *families], pooled)
    table("Seed SD of macro-F1", ["Population", *encoders], uncertainty)
    table("Encoder rank by mean (13, 37, 71)", ["Population", *encoders], ranks)
    print(
        "\nRanks use unrounded scores, with equal ranks for ties. Include every rank ≤3 in the top three."
    )
    table(
        "Observed first and second encoders",
        ["Population", "Pair", "Gap [95% interval] / paired seed SD", "Valid draws"],
        leaders,
    )
    print(
        "\nThese pairs were selected by observed rank. The intervals are descriptive, conditional on the"
    )
    print(
        "fitted models and unadjusted for selection or multiple comparisons. Use the same caution for"
    )
    print(
        "all language contrasts below. Resampling used 10,000 paired connected-group draws, seed 20261215."
    )
    table(
        "Official to controlled reversals",
        ["Source", "Reversed pairs out of 21", "Encoder pairs"],
        reversals,
    )
    print(
        "\nOnly strictly opposite signs count. These changes can reflect filtering and sampling noise."
    )
    table("NusaX macro-F1", ["Protocol and language", *families], languages)
    print(
        "\n‘Equal’ is the mean of 12 language scores. The controlled set has 33 connected groups,"
    )
    print("including three positive groups. Translations do not measure natural code mixing.")
    table(
        "NusaX contrasts: gap [95% interval] / paired seed SD",
        ["Protocol and language", "Valid draws", *(f"{a} − {b}" for a, b in CONTRASTS)],
        contrasts,
    )
    table(
        "Binary label space",
        [
            "Population",
            "Family",
            "Neutral rate",
            "Unrestricted F1",
            "Forced F1",
            "Δ F1",
            "Forced correct / wrong",
            "Correct among forced",
        ],
        binary,
    )
    print(
        "\nThe final two columns pool previously neutral decisions across fits within each family."
    )
    print("A dash means no changes or fewer than five correct or incorrect forced decisions.")
    table(
        "Exploratory binary gaps: IndoBERTweet minus NusaBERT",
        [
            "Population",
            "Rule",
            "Seeds 13, 37, 71",
            "Pooled gap",
            "Valid draws",
            "Gap with ? minus gap without ?",
            "Valid draws",
        ],
        binary_gaps,
    )
    print(
        "\nThis pair was selected after observing the rankings. Entries show macro-F1 differences"
    )
    print("[95% paired group interval] / paired seed SD. Each interval concerns one scoring rule.")
    print("The question contrast measures whether the model gap differs by punctuation.")
    table(
        "Indonesian surface cues",
        [
            "Population",
            "Cue",
            "Rows",
            "Negative gold share",
            "Neutral rate",
            "Primary F1",
            "Forced F1",
            "Correct among forced",
        ],
        markers,
    )
    print("\nCells show present / absent or short (≤4 words or numbers) / long (≥12).")
    print(
        "Neutral rates and F1 average seven encoder families equally. The last column pools choices"
    )
    print(
        "across all 21 fits with the same suppression as above. Three-class tasks have no forced scores."
    )
    print("The common length comparison appears only when truncation changes membership.")
    print("Question and contrast markers can overlap. They cannot establish communicative intent.")
    print("Both sides require at least 20 rows and five groups per class in this export.")
    table("Macro-F1 by context coverage", ["Population", "Rows", *encoders], context)
    print(
        "\nCommon means untruncated for every tokenizer. Other rows have at least one truncation."
    )
    print("This export omits subsets with fewer than 20 rows or five examples of each class.")
    print("\n## Provenance\n")
    print(
        f"{total:,} predictions, {plan['logical_predictions']:,} scored entries before sensitivity analyses."
    )
    print(f"GPU 0: {times['0'] / 3600:.4f} h. GPU 1: {times['1'] / 3600:.4f} h.")
    print(
        f"Total: {sum(times.values()) / 3600:.4f} GPU-hours. GPU phase: {summary['timing']['elapsed'] / 60:.2f} minutes."
    )
    for key, value in (
        ("Specification", SPEC),
        ("Execution", digest(summary)),
        ("Scores", digest(saved)),
    ):
        print(f"\n{key} SHA-256: `{value}`.")


if __name__ == "__main__":
    render(
        read(ROOT / "prepared/spec.json"),
        read(ROOT / "completed/summary.json"),
        read(ROOT / "scored/scores.json"),
    )
