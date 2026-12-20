import pytest

from sentbench.evaluation.questions import diagnostics
from sentbench.schemas import LABELS, Gold, Prediction, ScoringSettings


def prediction(key, name, probabilities):
    return Prediction(
        example_id=key,
        model=name,
        status="ok",
        truncated=False,
        label=LABELS[probabilities.index(max(probabilities))],
        probabilities=probabilities,
    )


@pytest.fixture
def example():
    labels = ("negative", "positive", "positive", "negative", "positive", "negative")
    gold = [
        Gold(
            example_id=str(i),
            source_group=f"g{i}",
            split="test",
            domain="example",
            language="ind",
            platform="test",
            label=label,
        )
        for i, label in enumerate(labels)
    ]
    probabilities = [
        (0.2, 0.6, 0.2),
        (0.3, 0.6, 0.1),
        (0.0, 0.0, 1.0),
        (1.0, 0.0, 0.0),
        (0.1, 0.7, 0.2),
        (0.0, 0.0, 1.0),
    ]
    systems = {
        model: {str(i): prediction(str(i), model, p) for i, p in enumerate(probabilities)}
        for model in ("one", "two", "three", "four")
    }
    tags = {
        "0": {
            "form": "genuine",
            "function": "information_request",
            "sentiment": "neutral",
            "context": "sufficient",
        },
        "1": {
            "form": "uncertain",
            "function": "uncertain",
            "sentiment": "indeterminate",
            "context": "insufficient",
        },
        "2": {
            "form": "rhetorical",
            "function": "praise",
            "sentiment": "positive",
            "context": "sufficient",
        },
        "3": {
            "form": "absent",
            "function": "complaint",
            "sentiment": "negative",
            "context": "sufficient",
        },
        "4": {
            "form": "absent",
            "function": "praise",
            "sentiment": "positive",
            "context": "sufficient",
        },
    }
    return {
        "gold": gold,
        "systems": systems,
        "task": "sentiment_binary",
        "settings": ScoringSettings(bootstrap_draws=20, binary_rule="unrestricted"),
        "partitions": {"ind:question_mark": {str(i): int(i >= 3) for i in range(6)}},
        "tags": tags,
    }


def test_binary_replay_keeps_neutral_misses_and_resolves_ties(example):
    out = diagnostics(**example)["markers"]["ind:question_mark"]
    selected = out["unrestricted"]["selected"]
    primary = selected["models"]["four"]
    assert primary["neutral_prediction_rate"] == 2 / 3
    assert primary["accuracy"] == 1 / 3
    assert primary["negative_fpr"] == 0
    assert "neutral_detection" not in primary
    other = out["polarity_only"]["selected"]["models"]["four"]
    assert other["neutral_prediction_rate"] == 0
    assert other["accuracy"] == 2 / 3
    assert other["negative_fpr"] == 0.5
    assert selected["sensitivity"]["four"] == {
        "neutral_to_correct": 1,
        "neutral_to_wrong": 1,
        "macro_f1_change": pytest.approx(other["macro_f1"] - primary["macro_f1"]),
    }
    assert len(out["unrestricted"]["comparisons"]["pairs"]) == 18


def test_reviewed_neutral_is_distinct_from_indeterminate_and_unreviewed(example):
    result = diagnostics(**example)
    review = result["review"]
    assert review["reviewed"] == 5 and review["eligible"] == 4
    assert review["insufficient_context"] == review["indeterminate"] == 1
    assert review["native_by_review"]["negative"]["neutral"] == 1
    assert review["native_by_review"]["positive"]["indeterminate"] == 1
    assert review["neutral_audit"]["one"] == {
        "predicted_neutral": 3,
        "reviewed_neutral": 1,
        "reviewed_polar": 1,
        "indeterminate": 1,
    }
    marked = review["by_marker"]["ind:question_mark:present"]
    assert marked["forms"] == {"genuine": 1, "uncertain": 1, "rhetorical": 1}
    assert marked["reviewed"] == 3
    assert marked["neutral_audit"]["one"] == {
        "predicted_neutral": 2,
        "reviewed_neutral": 1,
        "reviewed_polar": 0,
        "indeterminate": 1,
    }
    assert review["slices"]["ind:question_mark:present"]["rows"] == 2
    controls = review["by_marker"]["ind:question_mark:absent"]
    assert controls["reviewed"] == 2
    assert controls["neutral_audit"]["one"]["reviewed_polar"] == 1
    score = review["slices"]["all"]["models"]["one"]
    assert score["neutral_detection"] == {
        "support": 1,
        "precision": 0.5,
        "recall": 1.0,
        "f1": pytest.approx(2 / 3),
    }
    assert score["accuracy"] == 0.75
    assert review["original_on_matched_rows"]["one"]["accuracy"] == 0.5
    assert review["slices"]["form:genuine"]["models"]["one"]["neutral_detection"] is None
    assert review["slices"]["function:complaint"]["models"]["one"]["macro_f1"] is None
    assert review["question_vs_absent"]["selected"]["rows"] == 2
    assert review["question_vs_absent"]["reference"]["rows"] == 2
    assert result["markers"]["ind:question_mark"]["unrestricted"]["selected"]["rows"] == 3
    assert example["gold"][0].label == "negative"


def test_no_determinate_judgments_withholds_review_scores_only(example):
    example["tags"] = {"1": example["tags"]["1"]}
    result = diagnostics(**example)
    review = result["review"]
    assert review["eligible"] == 0
    assert review["question_vs_absent"]["comparisons"]["pairs"] == []
    assert review["slices"]["all"]["models"]["one"]["accuracy"] is None
    assert result["markers"]["ind:question_mark"]["unrestricted"]["selected"]["rows"] == 3


def test_reject_incompatible_label_space_or_replacement_of_primary(example):
    example["settings"] = ScoringSettings(binary_rule="polarity_only")
    with pytest.raises(ValueError, match="reference rule"):
        diagnostics(**example)
    example["settings"] = ScoringSettings(binary_rule="unrestricted")
    example["gold"][0] = example["gold"][0].model_copy(update={"label": "neutral"})
    with pytest.raises(ValueError, match="compatible gold"):
        diagnostics(**example)


def test_three_way_native_neutral_and_missing_support(example):
    example["task"] = "sentiment_3class"
    example["settings"] = ScoringSettings(bootstrap_draws=10)
    example["tags"] = {}
    example["gold"][0] = example["gold"][0].model_copy(update={"label": "neutral"})
    result = diagnostics(**example)
    assert result["review"] is None
    scores = result["markers"]["ind:question_mark"]
    assert set(scores) == {"argmax"}
    selected = scores["argmax"]["selected"]["models"]["one"]
    assert selected["macro_f1"] is None
    assert selected["neutral_detection"]["precision"] == 0.5
    assert scores["argmax"]["reference"]["models"]["one"]["neutral_detection"] is None


@pytest.mark.parametrize("problem", ["missing", "wrong_model", "wrong_label", "failed"])
def test_incomplete_or_misaligned_models_block_all_comparisons(example, problem):
    index = example["systems"]["one"]
    p = index.pop("0")
    if problem == "wrong_model":
        index["0"] = p.model_copy(update={"model": "another"})
    elif problem == "wrong_label":
        index["0"] = p.model_copy(update={"label": "positive"})
    elif problem == "failed":
        index["0"] = Prediction(model="one", example_id="0", status="failed", error="failure")
    with pytest.raises(ValueError, match="complete aligned"):
        diagnostics(**example)
