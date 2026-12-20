import json
from pathlib import Path
from shutil import copyfile

import pytest

from sentbench.roster import catalog, derive_ensemble
from sentbench.schemas import Prediction


@pytest.fixture
def pins(workspace):
    path = Path("manifests/public/stage1-candidates.toml")
    path.parent.mkdir(parents=True, exist_ok=True)
    copyfile(Path(__file__).resolve().parents[1] / path, path)
    return path


def test_offline_roster_keeps_candidates_and_training_separate(pins):
    report = json.loads(json.dumps(catalog()))
    a, b = report["track_a"], report["track_b"]
    assert {key: (entry["name"], entry["status"]) for key, entry in a.items()} == {
        "A01": ("nuansa_base", "reference"),
        "A02": ("nuansa_large", "candidate"),
        "A03": ("nuansa_ensemble", "derived"),
        "A04": ("cardiff", "reference"),
        "A05": ("mdhugol", "reference"),
        "A06": ("indonesian_roberta", "candidate"),
    }
    assert a["A03"]["dependencies"] == ["A01", "A02"]
    assert "model_id" not in a["A03"]
    assert report["canonical_labels"] == ["negative", "neutral", "positive"]
    for key in ["A01", "A02", "A04", "A05", "A06"]:
        system = a[key]
        assert system["tokenizer_revision"] == system["revision"]
        assert system["tokenizer_id"] == system["model_id"]
        assert system["head_status"] == (
            "unverified" if system["status"] == "candidate" else "verified"
        )
        assert system["output_index_to_label"] == (
            {"0": "positive", "1": "neutral", "2": "negative"}
            if key in {"A05", "A06"}
            else {"0": "negative", "1": "neutral", "2": "positive"}
        )
    assert a["A02"]["revision"] == "520f21a378a9a95ec97ee7a8a37bbce88a24c802"
    assert a["A02"]["preprocessing"] == a["A01"]["preprocessing"]
    assert a["A06"]["preprocessing"] is None
    assert set(b) == {f"B{i:02}" for i in range(9)}
    assert {entry["status"] for entry in b.values()} == {"requires_training"}
    assert b["B00"]["fit"] == b["B01"]["fit"] == "train_only"
    for i in range(2, 9):
        encoder = b[f"B{i:02}"]
        assert encoder["head_status"] == "requires_sentiment_training"
        assert len(encoder["revision"]) == 40
    training = report["training"]
    assert training["status"] == "proposed"
    assert (training["audit"], training["source"], training["protocol"]) == (
        "frozen01",
        "smsa",
        "controlled",
    )
    assert (training["selection_split"], training["selection_metric"]) == ("validation", "macro_f1")
    assert training["encoders"]["search_seed"] == 42
    assert training["encoders"]["final_seeds"] == [13, 37, 71]


@pytest.mark.parametrize(
    ("before", "after"),
    [
        ("A02 =", "A03 ="),
        ("nuansa-large@", "nuansa-base@"),
        ("mmBERT-base@", "mmBERT-base@main"),
        ("nuansa-base@66", "nuansa-base@aa"),
    ],
)
def test_rejects_wrong_missing_or_unpinned_checkpoints(pins, before, after):
    pins.write_text(pins.read_text().replace(before, after))
    with pytest.raises(ValueError):
        catalog()


@pytest.mark.parametrize(
    ("before", "after"),
    [
        ("head_status: verified", "head_status: randomly_initialized"),
        ("tokenizer_revision: 66", "tokenizer_revision: aa"),
        ("0: negative, 1: neutral", "0: neutral, 1: negative"),
        ("profile: nuansa", "profile: raw"),
    ],
)
def test_rejects_invalid_reference_config(pins, before, after):
    path = Path("configs/models/nuansa_base.yaml")
    path.write_text(path.read_text().replace(before, after))
    with pytest.raises(ValueError):
        catalog()


def prediction(model, key="x", scores=(0.7, 0.2, 0.1), label="negative", truncated=False):
    return Prediction(
        model=model,
        example_id=key,
        status="ok",
        probabilities=scores,
        label=label,
        truncated=truncated,
    )


def test_ensemble_aligns_members_ignores_other_systems_and_propagates_failure():
    systems = {
        "nuansa_base": {
            "x": prediction("nuansa_base"),
            "y": prediction("nuansa_base", "y"),
        },
        "nuansa_large": {
            "y": Prediction(model="nuansa_large", example_id="y", status="failed", error="timeout"),
            "x": prediction("nuansa_large", "x", (0.1, 0.1, 0.8), "positive", truncated=True),
        },
        "cardiff": {"x": prediction("cardiff")},
    }
    rows = derive_ensemble(systems)
    assert set(rows) == {"x", "y"}
    assert rows["x"].model == "nuansa_ensemble"
    assert rows["x"].label == "positive"
    assert rows["x"].probabilities == pytest.approx((0.4, 0.15, 0.45))
    assert rows["x"].truncated
    assert rows["y"].status == "failed"
    assert rows["y"].error == "component_failed"


@pytest.mark.parametrize(
    "large",
    [
        {},
        {"x": None},
        {"y": prediction("nuansa_large", "y")},
        {"x": prediction("nuansa_large", "y")},
        {"x": prediction("cardiff")},
        {"x": prediction("nuansa_large", scores=(0.7, 0.3))},
        {"x": prediction("nuansa_large", label="positive")},
        {"x": prediction("nuansa_large", truncated=None)},
    ],
)
def test_ensemble_rejects_bad_members(large):
    with pytest.raises(ValueError):
        derive_ensemble({"nuansa_base": {"x": prediction("nuansa_base")}, "nuansa_large": large})


def test_ensemble_cannot_substitute_an_unrelated_classifier():
    with pytest.raises(ValueError):
        derive_ensemble({"nuansa_base": {"x": prediction("nuansa_base")}, "cardiff": {}})
