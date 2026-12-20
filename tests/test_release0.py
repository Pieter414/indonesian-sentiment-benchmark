import json
import sys
from pathlib import Path

import pytest

from sentbench import inference, release0
from sentbench.adapters.base import Output, align
from sentbench.artifacts import read_run
from sentbench.datasets.loaders import prepare
from sentbench.evaluation import evaluate
from sentbench.evaluation.metrics import metrics
from sentbench.evaluation.paired import pair_metrics
from sentbench.preprocessing import preprocess
from sentbench.registry import resolve
from sentbench.reporting import report


def test_documented_processing():
    _, _, (nuansa, mdhugol, cardiff) = resolve("release0")
    text = "@contoh 😍❤️  [Menangis][laughwithtears] https://example.org"
    assert preprocess(text, nuansa.preprocessing) == (
        "@contoh emoji cinta emoji nangis emoji ketawa https://example.org",
        False,
    )
    assert preprocess(text, mdhugol.preprocessing) == (text, False)
    assert preprocess(text, cardiff.preprocessing) == (
        "@user 😍❤️  [Menangis][laughwithtears] http",
        False,
    )
    assert preprocess("🔥 👍 [pending]\n😡", nuansa.preprocessing) == (
        "emoji keren [pending] emoji marah",
        False,
    )
    assert preprocess("a" * 360, nuansa.preprocessing) == ("a" * 360, False)
    assert preprocess("a" * 241 + "z" * 120, nuansa.preprocessing) == (
        "a" * 230 + " ... " + "z" * 120,
        True,
    )


def test_known_native_scores_preserve_metrics_and_wrong_pairs():
    _, dataset, models = resolve("release0")
    _, gold = prepare(dataset)
    # r001–r006: +, -, neutral, +, -, neutral. Predict -, -, neutral, +, neutral, +.
    canonical = [
        [0.8, 0.1, 0.1],
        [0.7, 0.2, 0.1],
        [0.1, 0.6, 0.3],
        [0.1, 0.3, 0.6],
        [0.2, 0.7, 0.1],
        [0.2, 0.1, 0.7],
    ]
    for model in models:
        decisions = {}
        for row, probs in zip(gold[:6], canonical, strict=True):
            native = probs[::-1] if model.name == "mdhugol" else probs
            prediction = align(model, row.example_id, Output(native, 3, False))
            assert prediction.probabilities == tuple(probs)
            decisions[row.example_id] = prediction.label
        scores = metrics(gold[:6], decisions, dataset.manifest.task)
        assert scores["confusion"]["counts"] == [[1, 1, 0], [0, 1, 1], [1, 0, 1]]
        assert scores["negative_fpr"] == 0.25
        assert scores["macro_f1"] == scores["negative_recall"] == 0.5
        assert scores["per_class"]["negative"] == {
            "precision": 0.5,
            "recall": 0.5,
            "f1": 0.5,
            "support": 2,
        }
    pair = pair_metrics(gold[72:74], {"r073": "negative", "r074": "negative"})
    assert pair["preserving"]["consistency"] == 1
    assert pair["preserving"]["both_correct"] == 0


@pytest.fixture
def fake_heads(monkeypatch):
    calls = []

    class FakeHead:
        def __init__(self, model, settings):
            self.model = model
            self.limit = settings.max_length

        def predict(self, inputs):
            calls.append((self.model.name, [row.example_id for row in inputs]))
            outputs = {}
            for row in inputs:
                assert row.text and "\0" not in row.text
                size = len(row.text.split())
                probs = [0.1, 0.1, 0.1]
                probs[len(row.text) % 3] = 0.8
                if self.model.name == "mdhugol":
                    probs.reverse()
                outputs[row.example_id] = Output(probs, size, size > self.limit)
            return outputs

    monkeypatch.setattr(inference, "load_adapter", FakeHead)
    monkeypatch.setattr(
        inference, "environment", lambda *_: {"code_revision": "test", "device": "fake"}
    )
    return calls


def test_new_track_a_smoke_uses_only_candidates_and_replays(fake_heads, monkeypatch, capsys):
    for suffix in ("", "_shuffled"):
        name = "track_a_smoke" + suffix
        config, dataset, models = resolve(name)
        baseline, fixture, _ = resolve("release0" + suffix)
        assert dataset == fixture
        assert config.inference == baseline.inference
        assert config.models == ("nuansa_large", "indonesian_roberta")
        for model, positive in zip(models, (2, 0), strict=True):
            probs = [0.1, 0.1, 0.1]
            probs[positive] = 0.8
            assert align(model, "test", Output(probs, 3, False)).label == "positive"
        inference.predict(name, name)
    report(evaluate("track_a_smoke", comparisons=True))
    monkeypatch.setattr(sys, "argv", ["release0", "--track-a", "--shuffled"])
    release0.main()
    summary = json.loads(capsys.readouterr().out)
    assert summary["shuffled"] == summary["replay"] == "passed"
    assert set(summary["coverage"]) == {"nuansa_large", "indonesian_roberta"}


def test_release0_replays_and_checks_order_cache_and_revisions(fake_heads, monkeypatch, capsys):
    baseline = inference.predict("release0", "release0")
    report(evaluate("release0", comparisons=True))
    _, gold, systems = read_run("release0")
    assert len(gold) == 100
    assert baseline.dataset.expected_errors == {"r099": "empty_input", "r100": "invalid_input"}
    assert systems["nuansa_base"]["r095"].truncated
    assert not systems["cardiff"]["r095"].truncated
    assert fake_heads[0][1][0] == "r001" and len(fake_heads[0][1]) == 8
    fake_heads.clear()
    shuffled = inference.predict("release0_shuffled", "release0_shuffled")
    assert fake_heads[0][1][0] != "r001" and len(fake_heads[0][1]) == 3
    assert shuffled.prediction_fingerprint == baseline.prediction_fingerprint
    monkeypatch.setattr(sys, "argv", ["release0", "--shuffled"])
    release0.main()
    summary = json.loads(capsys.readouterr().out)
    assert summary["shuffled"] == summary["replay"] == "passed"
    for counts in summary["coverage"].values():
        assert counts == {
            "cached": 0,
            "failed": 2,
            "missing": 0,
            "requested": 100,
            "successful": 98,
        }
    cached = inference.predict("release0", "cached")
    assert cached.counts["cardiff"]["cached"] == 96
    spec = Path("configs/models/cardiff.yaml")
    old = baseline.models[-1].tokenizer_revision
    spec.write_text(
        spec.read_text().replace(f"tokenizer_revision: {old}", "tokenizer_revision: " + "a" * 40)
    )
    changed = inference.predict("release0", "changed")
    assert changed.counts["cardiff"]["cached"] == 0
    assert changed.counts["mdhugol"]["cached"] == 96
    with pytest.raises(ValueError, match="frozen configuration"):
        release0.check_run("release0")


def test_release0_rejects_unexpected_failures_and_changed_reports(fake_heads):
    inference.predict("release0", "release0")
    report(evaluate("release0", comparisons=True))
    Path("results/release0/report.md").write_text("stale report")
    with pytest.raises(ValueError, match="replay changed report"):
        release0.check_replay("release0")
    fixture = Path("configs/datasets/release0.yaml")
    fixture.write_text(fixture.read_text().replace("Jahitannya rapi dan kuat.", ""))
    inference.predict("release0", "release0")
    with pytest.raises(ValueError, match="unexpected failure"):
        release0.check_run("release0")
    assert not evaluate("release0", comparisons=True)["comparisons"]["pairs"]


def test_broken_batch_cannot_pass_by_retrying_individual_cases():
    class BrokenBatch:
        def predict(self, inputs):
            if len(inputs) > 1:
                raise RuntimeError("batch failure")
            return {row.example_id: Output([0.2, 0.5, 0.3], 1, False) for row in inputs}

    config, dataset, (model, *_) = resolve("release0")
    inputs, _ = prepare(dataset)
    rows = inference.predict_batch(
        BrokenBatch(), model, inputs[-4:], retry_individually=config.inference.retry_individually
    )
    assert [row.error for row in rows] == [
        "RuntimeError",
        "RuntimeError",
        "empty_input",
        "invalid_input",
    ]


def test_tolerance_never_allows_changed_decisions():
    _, _, (model, *_) = resolve("release0")
    original = align(model, "item", Output([0.4, 0.4, 0.2], 1, False))
    assert original.label == "negative"
    release0.check_equal(
        original, align(model, "item", Output([0.400001, 0.399999, 0.2], 1, False))
    )
    with pytest.raises(ValueError, match="decision"):
        release0.check_equal(
            original, align(model, "item", Output([0.399999, 0.400001, 0.2], 1, False))
        )
    with pytest.raises(ValueError, match="probability"):
        release0.check_equal(original, align(model, "item", Output([0.41, 0.39, 0.2], 1, False)))
