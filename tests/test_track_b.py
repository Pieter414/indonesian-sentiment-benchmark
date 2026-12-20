import tomllib
from pathlib import Path

import pytest

from sentbench.adapters.sklearn_classifier import Classical
from sentbench.adapters.track_b import predict
from sentbench.schemas import LABELS, Gold, ModelInput
from sentbench.training import classical, public_check


def examples(words):
    inputs = [ModelInput(example_id=str(i), text=w) for i, w in enumerate(words)]
    gold = [
        Gold(
            example_id=r.example_id,
            source_group=r.example_id,
            label=LABELS[i % 3],
            split="train",
            domain="toy",
            platform="toy",
            language="ind",
        )
        for i, r in enumerate(inputs)
    ]
    return inputs, gold


def test_linear_training_reload_and_no_validation_vocabulary(tmp_path):
    pytest.importorskip("sklearn")
    import numpy as np

    words = ["rusak sekali", "pesanan ada", "bagus sekali"]
    train = examples(words * 4 + words[:1])
    dev = examples([w + " heldout" for w in words])
    settings = tomllib.loads(Path("configs/benchmarks/track-b-public.toml").read_text())["lexical"]
    result = classical.fit(tmp_path, settings, train, dev)
    assert result["selected_C"] == 0.1
    with np.load(tmp_path / "classical.npz", allow_pickle=False) as weights:
        assert "heldout" not in weights["word"]
        assert "held" not in weights["char_wb"]
    for code in ("B00", "B01"):
        adapter = Classical(tmp_path / "classical.npz", settings, code)
        preds = predict(code, adapter, dev[0])
        assert [p.label for p in preds.values()] == (
            ["negative"] * 3 if code == "B00" else list(LABELS)
        )
        with pytest.raises(ValueError, match="duplicate"):
            predict(code, adapter, dev[0] * 2)


def test_estimate_protects_longer_queue():
    records = {
        n: {
            "setup_seconds": 2,
            "validation": 10,
            "validation_seconds": 1,
            "stress_rows": 10,
            "stress_seconds": 2,
        }
        for n in ("A", "B", "C")
    }
    budget = public_check.estimate(records, 1000, 0.25)
    assert budget["estimated_hours"] == pytest.approx(306 / 3600)
    assert budget["queue_seconds"] == [404, 202]
    assert budget["recommended_hours"] * 1800 - 10 >= 404 * 1.25
    records["A"]["stress_seconds"] = float("nan")
    with pytest.raises(ValueError, match="timing"):
        public_check.estimate(records, 1000, 0.25)
