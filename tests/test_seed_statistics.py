from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from sentbench.datasets.overlap import connected_groups
from sentbench.evaluation.metrics import confusion, macro_f1
from sentbench.evaluation.seed_statistics import analyze, summarize
from sentbench.schemas import LABELS, Gold, Prediction, ScoringSettings


def synthetic():
    gold = [
        Gold(
            example_id=str(i),
            source_group=str(i // 2),
            split="test",
            domain="toy",
            platform="toy",
            language="ind",
            label=("negative", "positive")[i % 2],
        )
        for i in range(12)
    ]
    families = {"A": ["A-13", "A-37", "A-71"], "B": ["B"]}
    systems = {}
    for j, name in enumerate(["A-13", "A-37", "A-71", "B"]):
        systems[name] = {}
        for i, row in enumerate(gold):
            label = "neutral" if (i + j) % 5 == 0 else row.label if i % 3 != j else "positive"
            values = [0.1, 0.05, 0.05]
            values[LABELS.index(label)] += 0.8
            systems[name][row.example_id] = Prediction(
                model=name,
                example_id=row.example_id,
                label=label,
                probabilities=tuple(values),
                status="ok",
                truncated=i == 1,
            )
    pop = SimpleNamespace(
        manifest=SimpleNamespace(task="sentiment_binary", name="toy"),
        partitions={"q": {str(i): int(i >= 6) for i in range(12)}},
    )
    return (
        pop,
        gold,
        systems,
        families,
        ScoringSettings(binary_rule="unrestricted", bootstrap_draws=120),
    )


def test_paired_seed_means_match_direct_whole_group_bootstrap():
    pop, gold, systems, families, cfg = synthetic()
    result = analyze(pop, gold, systems, families, cfg)
    table = result["original"]["unrestricted"]["pooled"]
    assert table["families"]["B"]["macro_f1"]["sd"] is None
    assert result["original"]["unrestricted"]["common_untruncated"]["rows"] == 11
    pair = table["comparisons"]["pairs"][0]
    assert pair["valid_draws"] == 120 and table["comparisons"]["groups"] == 6
    labels = {k: {i: p.label for i, p in v.items()} for k, v in systems.items()}
    groups = connected_groups(gold)

    def gap(rows):
        scores = [macro_f1(confusion(rows, v, "sentiment_binary")) for v in labels.values()]
        return np.mean(scores[:3]) - scores[3]

    rng = np.random.default_rng(cfg.bootstrap_seed)
    expected = [
        gap([r for i in rng.integers(len(groups), size=len(groups)) for r in groups[i]])
        for _ in range(120)
    ]
    assert pair["gaps"][0] == pytest.approx(gap(gold))
    assert pair["ci95"] == pytest.approx(np.quantile(expected, [0.025, 0.975]))
    marker = result["markers"]["q"]["unrestricted"]
    assert marker["comparisons"]["pairs"][0]["change"] == pytest.approx(
        gap(gold[:6]) - gap(gold[6:])
    )
    for side in ("selected", "reference"):
        for name, sensitivity in marker[side]["sensitivity"].items():
            counts = marker[side]["models"][name]["confusion"]["counts"]
            assert (
                sum(row[-1] for row in counts)
                == sensitivity["neutral_to_correct"] + sensitivity["neutral_to_wrong"]
            )


def test_missing_class_or_seed_cannot_produce_ranking():
    pop, gold, systems, families, cfg = synthetic()
    pop.partitions = {"q": {r.example_id: i % 2 for i, r in enumerate(gold)}}
    q = analyze(pop, gold, systems, families, cfg)["markers"]["q"]["unrestricted"]
    assert q["selected"]["families"]["A"]["macro_f1"]["mean"] is None
    assert q["comparisons"]["pairs"][0]["ci95"] is None
    assert summarize([0.5, None, 0.1])["mean"] is None
    del systems["A-13"]
    with pytest.raises(ValueError, match="roster"):
        analyze(pop, gold, systems, families, cfg)


def test_aggregate_export_reconciles_oriented_intervals_and_neutral_counts(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    from track_b_public_tables import pairs_for, sensitivity

    pop, gold, systems, families, cfg = synthetic()
    run = analyze(pop, gold, systems, families, cfg.model_copy(update={"bootstrap_draws": 10000}))
    pooled = run["original"]["unrestricted"]["pooled"]
    pairs = pairs_for(pooled, families)
    delta, lo, hi, _, valid = pairs["A", "B"]
    assert valid == 10000
    assert pairs["B", "A"][:3] == (-delta, -hi, -lo)
    raw = run["markers"]["q"]["unrestricted"]["selected"]
    forced = run["markers"]["q"]["polarity_only"]["selected"]
    assert sensitivity(raw, forced, ["A-13"]) == (2, 1)
    raw["sensitivity"]["A-13"]["neutral_to_wrong"] += 1
    with pytest.raises(ValueError, match="transition"):
        sensitivity(raw, forced, ["A-13"])
    pooled["comparisons"]["pairs"][0]["gaps"][0] += 0.01
    with pytest.raises(ValueError, match="paired"):
        pairs_for(pooled, families)


def test_binary_gap_reports_question_contrast_only_with_support(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    from track_b_public_tables import binary_gap

    def panel(left, right):
        return {
            "rows": 20,
            "groups_by_class": {"negative": 5, "positive": 6},
            "families": {
                code: {"macro_f1": summarize([v] * 3)}
                for code, v in (("B03", left), ("B04", right))
            },
        }

    pair = {
        "metric": "macro_f1",
        "left": "B03",
        "right": "B04",
        "change": -0.2,
        "ci95": [-0.3, -0.1],
        "paired_seed_sd": 0,
        "valid_draws": 9999,
    }
    marker = {
        "selected": panel(0.6, 0.7),
        "reference": panel(0.8, 0.7),
        "comparisons": {"pairs": [pair]},
    }
    pairs = {("B03", "B04"): (0, -0.1, 0.1, 0, 10000)}
    args = ("toy", "unrestricted", panel(0.7, 0.7), pairs, marker)
    assert binary_gap(*args)[-2:] == ["-0.2000 [-0.3000, -0.1000] / 0.0000", 9999]
    pair["change"] = 0.2
    with pytest.raises(ValueError, match="question contrast"):
        binary_gap(*args)
    marker["selected"]["groups_by_class"]["negative"] = 4
    assert binary_gap(*args)[-2:] == ["—", "—"]
