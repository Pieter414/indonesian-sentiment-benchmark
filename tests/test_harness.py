import json
from pathlib import Path
from types import SimpleNamespace

import polars as pl
import pytest
import yaml
from pydantic import ValidationError
from typer.testing import CliRunner

from sentbench.adapters.base import Output, align
from sentbench.adapters.ensemble import average
from sentbench.adapters.hf_classifier import verify_head
from sentbench.cli import app
from sentbench.datasets.loaders import prepare
from sentbench.evaluation import evaluate
from sentbench.inference import predict
from sentbench.preprocessing import preprocess
from sentbench.registry import resolve
from sentbench.schemas import ReleasedModel

RUN = Path("results/smoke")
DATASET = Path("configs/datasets/smoke.yaml")
EXPERIMENT = Path("configs/experiments/smoke.yaml")


def cli(*args):
    result = CliRunner().invoke(app, args, catch_exceptions=False)
    assert result.exit_code == 0, result.output
    return result.output


def test_cli_replays_shuffled_predictions_without_config_or_cache():
    assert "2 configured adapters" in cli("validate", "--experiment", "smoke")
    assert "8 eligible" in cli("validate", "--dataset", "smoke")
    assert "mean: 9/9 successful" in cli("predict", "--experiment", "smoke")
    cli("score", "--run", "smoke")
    cli("compare", "--experiment", "smoke")
    cli("report", "--experiment", "smoke")
    metrics = json.loads((RUN / "metrics.json").read_text())
    scores = metrics["models"]["lexical"]
    assert scores["confusion"]["counts"] == [[2, 1, 0], [0, 2, 0], [0, 1, 2]]
    assert scores["macro_f1"] == pytest.approx((0.8 + 2 / 3 + 0.8) / 3)
    assert scores["negative_recall"] == pytest.approx(2 / 3)
    assert scores["negative_fpr"] == 0
    assert scores["truncated"] == 1
    assert scores["pairs"]["preserving"]["both_correct"] == 0
    assert metrics["models"]["informal"]["pairs"]["preserving"]["both_correct"] == 1
    assert metrics["models"]["mean"]["pairs"]["changing"]["both_correct"] == 1
    comparison = json.loads((RUN / "comparisons.json").read_text())
    assert comparison["groups"] == 6
    assert comparison["pairs"][0]["macro_f1_delta"] == pytest.approx(-1 / 9)
    assert 0 < comparison["pairs"][0]["valid_draws"] < 500
    assert "domain" in pl.read_parquet(RUN / "slices.parquet")["field"]
    before = [(RUN / f).read_bytes() for f in ("metrics.json", "comparisons.json", "report.md")]
    Path("configs").rename("hidden")
    Path("results/.cache").rename("no_cache")
    path = RUN / "predictions.parquet"
    frame = pl.read_parquet(path)
    assert not {"text", "context", "gold", "phenomena"} & set(frame.columns)
    frame.reverse().write_parquet(path)
    cli("report", "--run", "smoke")
    assert [
        (RUN / f).read_bytes() for f in ("metrics.json", "comparisons.json", "report.md")
    ] == before
    cli("report", "--run", "smoke", "--slice", "platform", "--draws", "10")
    assert set(pl.read_parquet(RUN / "slices.parquet")["field"]) == {"platform", "context"}
    assert json.loads((RUN / "comparisons.json").read_text())["requested_draws"] == 10


def test_inputs_exclude_annotations_and_only_inference_changes_invalidate_cache():
    _, dataset, _ = resolve("smoke")
    inputs, gold = prepare(dataset)
    assert all(set(x.model_dump()) == {"example_id", "text"} for x in inputs)
    assert all("text" not in x.model_dump() for x in gold)
    first = predict("smoke", "v1")
    spec = yaml.safe_load(DATASET.read_text())
    spec["examples"][0]["label"] = "negative"
    spec["examples"].reverse()
    DATASET.write_text(yaml.safe_dump(spec))
    EXPERIMENT.write_text(EXPERIMENT.read_text().replace("draws: 500", "draws: 8"))
    second = predict("smoke", "v2")
    assert first.gold_fingerprint != second.gold_fingerprint
    assert first.prediction_fingerprint == second.prediction_fingerprint
    assert second.counts["lexical"]["cached"] == len(inputs)
    path = Path("configs/models/lexical.yaml")
    path.write_text(path.read_text().replace("casefold", "raw"))
    third = predict("smoke", "v3")
    assert third.counts["lexical"]["cached"] == 0
    assert third.counts["informal"]["cached"] == len(inputs)
    EXPERIMENT.write_text(EXPERIMENT.read_text().replace("batch_size: 4", "batch_size: 1"))
    fourth = predict("smoke", "v4")
    assert fourth.counts["informal"]["cached"] == 0
    assert fourth.prediction_fingerprint == third.prediction_fingerprint
    DATASET.write_text(DATASET.read_text().replace("Produknya bagus", "Produknya rusak"))
    assert predict("smoke", "v5").counts["informal"]["cached"] == 0


def test_failures_are_accounted_for_and_block_comparison():
    DATASET.write_text(DATASET.read_text().replace("Produknya bagus", '""'))
    run = predict("smoke", "smoke")
    for counts in run.counts.values():
        assert counts["successful"] == 8 and counts["failed"] == 1
    scored = evaluate("smoke", comparisons=True)
    assert scored["comparisons"]["pairs"] == []
    assert scored["models"]["mean"]["macro_f1"] is None
    assert scored["models"]["lexical"]["scored"] == 7
    assert scored["models"]["mean"]["pairs"]["preserving"]["failed"] == 1
    assert predict("smoke", "retry").counts["lexical"]["cached"] == 5


@pytest.mark.parametrize("problem", ["missing", "duplicate", "gold", "probabilities"])
def test_corruption_blocks_scoring(problem):
    predict("smoke", "smoke")
    path = RUN / "predictions.parquet"
    frame = pl.read_parquet(path)
    if problem == "missing":
        frame.slice(1).write_parquet(path)
    elif problem == "duplicate":
        pl.concat([frame, frame.head(1)]).write_parquet(path)
    elif problem == "gold":
        path = RUN / "gold.json"
        path.write_text(path.read_text().replace("positive", "negative"))
    else:
        frame.with_columns(pl.lit([0.1, 0.2, 0.7]).alias("probabilities")).write_parquet(path)
    message = {"missing": "missing predictions", "duplicate": "Duplicate prediction"}.get(problem)
    with pytest.raises(ValueError, match=message):
        evaluate("smoke")


def test_group_leakage_and_bad_mapping_rejected_before_inference():
    DATASET.write_text(
        DATASET.read_text().replace("split: test\n    domain", "split: train\n    domain", 1)
    )
    with pytest.raises(ValueError, match="Cross-split"):
        predict("smoke", "smoke")
    path = Path("configs/models/lexical.yaml")
    path.write_text(path.read_text().replace("2: positive", "2: negative"))
    with pytest.raises(ValueError, match="one-to-one"):
        resolve("smoke")
    path.write_text(path.read_text().replace("2: negative", "0: positive"))
    with pytest.raises(ValueError, match="Duplicate YAML"):
        resolve("smoke")


def test_binary_rules_are_explicit_and_can_replay_the_same_predictions():
    spec = yaml.safe_load(DATASET.read_text())
    spec["manifest"]["task"] = "sentiment_binary"
    spec["examples"] = [x for x in spec["examples"] if x.get("label") in ("positive", "negative")]
    DATASET.write_text(yaml.safe_dump(spec))
    with pytest.raises(ValueError, match="binary_rule"):
        predict("smoke", "smoke")
    EXPERIMENT.write_text(EXPERIMENT.read_text() + "  binary_rule: unrestricted\n")
    predict("smoke", "smoke")
    raw = evaluate("smoke")["models"]["lexical"]
    restricted = evaluate("smoke", binary_rule="polarity_only")["models"]["lexical"]
    assert raw["neutral_prediction_rate"] == pytest.approx(2 / 6)
    assert raw["negative_fpr"] == 0
    assert restricted["neutral_prediction_rate"] == 0
    assert restricted["negative_fpr"] == pytest.approx(1 / 3)


def test_ensemble_aligns_both_native_columns_and_example_ids():
    _, dataset, (a, b) = resolve("smoke")
    first = [
        align(a, "x", Output([0.9, 0.1, 0], 2, False)),
        align(a, "y", Output([0, 0.7, 0.3], 2, False)),
    ]
    second = [
        align(b, "y", Output([0.4, 0.6, 0], 3, True)),
        align(b, "x", Output([0.2, 0.2, 0.6], 1, False)),
    ]
    x, y = average("mean", dataset.manifest.task, [first, second])
    assert [y, x] == average("mean", dataset.manifest.task, [second, first])
    assert x.probabilities == pytest.approx((0.75, 0.15, 0.1))
    assert x.label == "negative" and y.label == "neutral" and y.truncated


def test_released_adapter_requires_pinned_revisions_and_matching_loaded_head():
    _, _, (model,) = resolve("cardiff_preflight")
    assert preprocess("@toko cek https://example.org", model.preprocessing) == (
        "@user cek http",
        False,
    )
    spec = model.model_dump()
    del spec["head_status"]
    with pytest.raises(ValidationError):
        ReleasedModel(**spec)
    spec["head_status"] = "verified"
    with pytest.raises(ValidationError):
        ReleasedModel(**(spec | {"tokenizer_revision": "main"}))
    config = SimpleNamespace(
        architectures=["BertForSequenceClassification"],
        num_labels=3,
        id2label={i: f"LABEL_{i}" for i in range(3)},
    )
    verify_head(model, config, {})
    with pytest.raises(ValueError, match="initialized"):
        verify_head(model, config, {"missing_keys": ["classifier.weight"]})
    with pytest.raises(ValueError, match="mismatched"):
        verify_head(model, config, {"mismatched_keys": ["classifier.bias"]})
    config.id2label[0] = "positive"
    with pytest.raises(ValueError, match="contradicts"):
        verify_head(model, config, {})
    config.architectures = ["BertForMaskedLM"]
    with pytest.raises(ValueError, match="sequence classification"):
        verify_head(model, config, {})
