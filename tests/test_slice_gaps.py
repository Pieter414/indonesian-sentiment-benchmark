import pytest

from sentbench.evaluation.metrics import metrics
from sentbench.evaluation.slice_gaps import changes
from sentbench.schemas import Gold, Label, ScoringSettings, Task


def replay(*blocks: list[tuple[int, Label, Label, Label]], task: Task = "sentiment_3class"):
    groups = []
    sides = {}
    decisions = {"a": {}, "b": {}}
    rows = [[], []]
    for index, block in enumerate(blocks):
        group = []
        for side, label, a, b in block:
            key = f"{index}-{len(group)}"
            row = Gold(
                example_id=key,
                source_group=str(index),
                split="test",
                domain="synthetic",
                platform="synthetic",
                language="id",
                label=label,
            )
            group.append(row)
            rows[side].append(row)
            sides[key] = side
            decisions["a"][key] = a
            decisions["b"][key] = b
        groups.append(group)
    scores = [
        {"models": {name: metrics(side, preds, task) for name, preds in decisions.items()}}
        for side in rows
    ]
    settings = ScoringSettings(
        bootstrap_draws=100,
        bootstrap_seed=42,
        binary_rule="unrestricted" if task == "sentiment_binary" else None,
    )
    result = changes(groups, sides, decisions, task, settings, scores)
    return result, scores, {pair["metric"]: pair for pair in result["pairs"]}


def test_change_subtracts_second_side_gap_from_first():
    block = [
        (0, "negative", "positive", "negative"),
        (0, "neutral", "neutral", "neutral"),
        (0, "positive", "negative", "positive"),
        (1, "negative", "negative", "positive"),
        (1, "neutral", "neutral", "neutral"),
        (1, "positive", "positive", "negative"),
    ]
    _, _, pairs = replay(block, block)

    recall = pairs["negative_recall"]
    assert (recall["left"], recall["right"]) == ("a", "b")
    assert recall["gaps"] == [-1, 1]
    assert recall["change"] == -2
    assert recall["ci95"] == [-2, -2]
    assert pairs["macro_f1"]["change"] == pytest.approx(-4 / 3)
    assert pairs["negative_fpr"]["gaps"] == [0.5, -0.5]
    assert pairs["negative_fpr"]["ci95"] == [1, 1]


def test_group_spanning_both_sides_keeps_identical_gaps_in_every_draw():
    first = [(side, "negative", "negative", "positive") for side in (0, 1)]
    second = [(side, "negative", "positive", "negative") for side in (0, 1)]
    result, _, pairs = replay(first, second)
    _, _, crossed = replay([first[0], second[1]], [second[0], first[1]])

    assert result["groups"] == 2
    recall = pairs["negative_recall"]
    assert recall["valid_draws"] == 100
    assert recall["ci95"] == [0, 0]
    assert crossed["negative_recall"]["ci95"] == [-2, 2]


def test_unrestricted_binary_neutral_counts_as_a_miss_not_a_third_gold_class():
    block = [
        (0, "negative", "neutral", "negative"),
        (0, "positive", "positive", "positive"),
        (1, "negative", "negative", "negative"),
        (1, "positive", "positive", "positive"),
    ]
    _, _, pairs = replay(block, block, task="sentiment_binary")

    assert pairs["macro_f1"]["gaps"] == [-0.5, 0]
    assert pairs["macro_f1"]["ci95"] == [-0.5, -0.5]
    assert pairs["negative_recall"]["ci95"] == [-1, -1]
    assert pairs["negative_fpr"]["ci95"] == [0, 0]


def test_single_negative_group_on_one_side_withholds_only_affected_intervals():
    common = [
        (0, "positive", "negative", "positive"),
        (1, "positive", "positive", "positive"),
        (1, "negative", "negative", "negative"),
    ]
    first = common + [(0, "negative", "negative", "positive")] * 2
    _, scores, pairs = replay(first, common, task="sentiment_binary")

    assert scores[0]["groups_by_class"] == {"negative": 1, "positive": 2}
    assert scores[1]["groups_by_class"] == {"negative": 2, "positive": 2}
    for metric in ("macro_f1", "negative_recall"):
        assert pairs[metric]["change"] is not None
        assert not pairs[metric]["supported_groups"]
        assert pairs[metric]["valid_draws"] == 0
        assert pairs[metric]["ci95"] is None
    assert pairs["negative_fpr"]["supported_groups"]
    assert pairs["negative_fpr"]["ci95"] == [1, 1]
