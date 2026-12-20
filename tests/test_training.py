from copy import deepcopy
from pathlib import Path
from shutil import copyfile

import pytest

from sentbench.artifacts import digest, write_json
from sentbench.datasets.public import SOURCES
from sentbench.schemas import LABELS, Dataset, DatasetManifest, Example
from sentbench.training import __main__ as cli
from sentbench.training import pilots


@pytest.fixture
def plan(workspace):
    root = Path(__file__).resolve().parents[1]
    for path in (Path("manifests/public/stage1-candidates.toml"), Path("uv.lock")):
        path.parent.mkdir(parents=True, exist_ok=True)
        copyfile(root / path, path)
    return pilots.plan()


@pytest.fixture
def splits(monkeypatch):
    monkeypatch.setattr(pilots, "SIZES", {"train": 3, "validation": 3})
    return {
        split: Dataset(
            manifest=DatasetManifest(
                name=f"stage4-frozen01-controlled-smsa-{split}",
                population="public",
                task="sentiment_3class",
                version="fixture",
                source=SOURCES["smsa"].revision,
                license="synthetic fixture",
                split=split,
            ),
            examples=[
                Example(
                    example_id=f"{split}-{label}",
                    source_group=f"{split}-{i}",
                    split=split,
                    domain="fixture",
                    platform="fixture",
                    language="ind",
                    label=label,
                    text="uji",
                )
                for i, label in enumerate(LABELS)
            ],
        )
        for split in pilots.SIZES
    }


def inventory(splits):
    ids = {s: [r.example_id for r in d.examples] for s, d in splits.items()}
    return {"version": "fixture", **ids}, {s: digest(d.model_dump()) for s, d in splits.items()}


def test_frozen_inventory_is_exact_and_disjoint(splits):
    ids, pins = inventory(splits)
    train, dev = pilots.checked_splits(splits, ids, pins)
    assert {x.example_id for x in train[0]} == set(ids["train"])
    assert not hasattr(dev[0][0], "label")
    with pytest.raises(ValueError, match="Only training"):
        pilots.checked_splits({**splits, "test": splits["validation"]}, ids, pins)
    with pytest.raises(ValueError, match="validation changed"):
        pilots.checked_splits(splits, {**ids, "validation": ids["train"]}, pins)
    rows = splits["validation"].examples
    rows[0] = rows[0].model_copy(update={"text": "berubah"})
    with pytest.raises(ValueError, match="validation changed"):
        pilots.checked_splits(splits, ids, pins)
    rows[0] = rows[0].model_copy(update={"source_group": "train-0"})
    with pytest.raises(ValueError, match="Cross-split"):
        pilots.checked_splits(splits, *inventory(splits))


def test_pilot_schedule_covers_tail_once(plan):
    batches = list(pilots.windows(10520, plan["effective_batch"], plan["seed"]))
    assert len(batches) == 329 and len(batches[-1]) == 24
    assert sorted(i for b in batches for i in b) == list(range(10520))
    assert batches == list(pilots.windows(10520, 32, 42))
    assert batches != list(pilots.windows(10520, 32, 13))


def test_validation_replay_rejects_wrong_ids_probabilities_and_scores(splits, tmp_path):
    gold = splits["validation"].examples
    rows = {r.example_id: [int(r.label == label) for label in LABELS] for r in gold}
    result = pilots.score(gold, rows)
    assert result["macro_f1"] == 1
    with pytest.raises(ValueError, match="Incomplete"):
        pilots.score(gold, {**rows, "other": [0, 0, 1]})
    for bad in ([0.0, 0.0], [float("nan"), 1, 0], [0, 0, 0]):
        with pytest.raises(ValueError, match="probabilities"):
            pilots.score(gold, {**rows, gold[0].example_id: bad})
    report = {
        "spec": "fixture",
        "model": tmp_path.name,
        "metrics": result,
        "predictions": digest(rows),
        "reload": "passed",
    }
    write_json(tmp_path / "probabilities.json", rows)
    write_json(tmp_path / "report.json", report)
    assert pilots.replay(tmp_path, gold, "fixture")["metrics"]["macro_f1"] == 1
    result["macro_f1"] = 0
    write_json(tmp_path / "report.json", report)
    with pytest.raises(ValueError, match="mismatch"):
        pilots.replay(tmp_path, gold, "fixture")


def test_reservation_requires_both_checks_and_survives_interruption(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "ROOT", tmp_path)
    smoke = {"spec": "s", "gpu": "g", "passed": {}}
    for code in pilots.CODES:
        write_json(tmp_path / "smoke.json", smoke)
        with pytest.raises(ValueError, match="Both encoders"):
            cli.reserve("s", "g")
        smoke["passed"][code] = {"initial_loss": 1, "final_loss": 0.1, "max_reload_delta": 0}
    write_json(tmp_path / "smoke.json", smoke)
    with pytest.raises(ValueError, match="Both encoders"):
        cli.reserve("changed", "g")
    cli.reserve("s", "g")
    with pytest.raises(ValueError, match="already started"):
        cli.reserve("s", "g")


def test_accumulation_matches_full_batch_and_reloads(tmp_path: Path, plan):
    torch = pytest.importorskip("torch")
    hf = pytest.importorskip("transformers")
    from sentbench.training.encoders import Classifier, fit, probabilities, verify_reload

    torch.manual_seed(42)
    config = hf.BertConfig(
        vocab_size=20,
        hidden_size=8,
        num_hidden_layers=1,
        num_attention_heads=2,
        intermediate_size=16,
        hidden_dropout_prob=0.0,
        attention_probs_dropout_prob=0.0,
    )
    encoder = hf.AutoModel.from_config(config, add_pooling_layer=False, attn_implementation="sdpa")
    model = Classifier(encoder, 0, 42)
    other = deepcopy(model)
    cfg = {**plan, "effective_batch": 4, "micro_batch": 2, "dropout": 0}
    ids = [[1, 3, 5], [1, 4], [1, 9]] * 5
    labels = [0, 1, 2] * 5
    cpu = torch.device("cpu")
    before = probabilities(model, ids, 0, 2, cpu)
    stats = fit(model, ids, labels, 0, cfg, cpu)
    fit(other, ids, labels, 0, {**cfg, "micro_batch": 4}, cpu)
    assert stats["steps"] == 4 and stats["examples"] == len(ids)
    pred = probabilities(model, ids, 0, 2, cpu)
    assert not torch.equal(before, pred)
    torch.testing.assert_close(pred, probabilities(other, ids, 0, 2, cpu), rtol=0, atol=1e-6)
    path = tmp_path / "tiny.safetensors"
    assert verify_reload("B02", model, cfg, path, ids, 0, cpu, pred) == 0
