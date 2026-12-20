"""Offline model inventory and the two-member Nuansa probability ensemble."""

import tomllib
from collections.abc import Mapping
from pathlib import Path

from pydantic import TypeAdapter

from .adapters.ensemble import average
from .benchmark import suite
from .registry import load_config
from .schemas import LABELS, Commit, Prediction, ReleasedModel

_REFERENCE = {
    "A01": ("nuansa_base", "nuansa", LABELS),
    "A04": ("cardiff", "twitter", LABELS),
    "A05": ("mdhugol", "raw", LABELS[::-1]),
}
_CANDIDATES = {
    "A02": ("nuansa_large", "0xrsydn/nuansa-large"),
    "A06": ("indonesian_roberta", "w11wo/indonesian-roberta-base-sentiment-classifier"),
}
_ENCODERS = {
    "B02": ("indobert", "indobenchmark/indobert-base-p1"),
    "B03": ("indobertweet", "indolem/indobertweet-base-uncased"),
    "B04": ("nusabert", "LazarusNLP/NusaBERT-base"),
    "B05": ("xlm_roberta", "FacebookAI/xlm-roberta-base"),
    "B06": ("modernbert", "answerdotai/ModernBERT-base"),
    "B07": ("mmbert", "jhu-clsp/mmBERT-base"),
    "B08": ("sea_lion_modernbert", "aisingapore/SEA-LION-ModernBERT-300M"),
}
_MEMBERS = {"A01": _REFERENCE["A01"][0], "A02": _CANDIDATES["A02"][0]}
_ENSEMBLE = "nuansa_ensemble"


def catalog() -> dict:
    spec = suite()
    if sorted(spec.models) != sorted(name for name, _, _ in _REFERENCE.values()):
        raise ValueError("Reference v0 must contain exactly A01, A04 and A05")

    path = Path("manifests/public/stage1-candidates.toml")
    metadata = tomllib.loads(path.read_text(encoding="utf-8"))
    pins = TypeAdapter(dict[str, str]).validate_python(metadata.get("models"))
    if metadata.get("status") != "metadata-only" or pins.keys() != (
        _REFERENCE.keys() | _CANDIDATES.keys() | _ENCODERS.keys()
    ):
        raise ValueError("Expected the Stage 1 metadata-only checkpoint roster")

    track_a = {}
    for code, (name, profile, labels) in _REFERENCE.items():
        model = load_config("models", name, ReleasedModel)
        if (
            model.task != "sentiment_3class"
            or model.preprocessing.profile != profile
            or model.output_index_to_label != dict(enumerate(labels))
            or pins[code] != f"{model.model_id}@{model.revision}"
            or pins[code] != f"{model.tokenizer_id}@{model.tokenizer_revision}"
        ):
            raise ValueError(f"{code} differs from the pinned reference classifier")
        track_a[code] = {"status": "reference", **model.model_dump(mode="json")}

    track_b = {
        "B00": {"name": "majority", "status": "requires_training", "fit": "train_only"},
        "B01": {
            "name": "word_char_tfidf_linear",
            "status": "requires_training",
            "fit": "train_only",
        },
    }
    commit = TypeAdapter(Commit)
    for code, (name, repo) in (_CANDIDATES | _ENCODERS).items():
        model_id, _, revision = pins[code].partition("@")
        if model_id != repo:
            raise ValueError(f"Unexpected Stage 1 checkpoint for {code}")
        commit.validate_python(revision)
        checkpoint = {
            "name": name,
            "model_id": model_id,
            "revision": revision,
            "tokenizer_id": model_id,
            "tokenizer_revision": revision,
        }
        if code in _ENCODERS:
            track_b[code] = {
                **checkpoint,
                "status": "requires_training",
                "head_status": "requires_sentiment_training",
                "pretrained_head": "none" if code == "B02" else "masked_lm",
            }
        else:
            labels = LABELS if code == "A02" else LABELS[::-1]
            track_a[code] = {
                **checkpoint,
                "status": "candidate",
                "head_status": "unverified",
                "output_index_to_label": {str(i): label for i, label in enumerate(labels)},
                "mapping_evidence": f"https://huggingface.co/{repo}/blob/{revision}/config.json",
                "preprocessing": {"profile": "nuansa", "version": "1"} if code == "A02" else None,
            }
    track_a["A03"] = {
        "name": _ENSEMBLE,
        "status": "derived",
        "dependencies": list(_MEMBERS),
        "aggregation": "mean_canonical_probabilities",
    }
    return {
        "track_a": dict(sorted(track_a.items())),
        "track_b": track_b,
        "canonical_labels": list(LABELS),
        "training": {
            "status": "proposed",
            "audit": spec.audit,
            "source": "smsa",
            "protocol": "controlled",
            "fit_split": "train",
            "selection_split": "validation",
            "selection_metric": "macro_f1",
            "decision_rule": "argmax",
            "encoders": {
                "optimizer": "AdamW",
                "learning_rates": [1e-5, 2e-5, 5e-5],
                "effective_batch_size": 32,
                "max_epochs": 5,
                "max_length": 256,
                "weight_decay": 0.01,
                "warmup_ratio": 0.1,
                "gradient_clipping": 1.0,
                "search_seed": 42,
                "final_seeds": [13, 37, 71],
            },
        },
    }


def derive_ensemble(
    systems: Mapping[str, Mapping[str, Prediction]],
) -> dict[str, Prediction]:
    members = []
    for name in _MEMBERS.values():
        rows = systems.get(name)
        if not isinstance(rows, Mapping) or not rows:
            raise ValueError(f"A03 requires predictions from {name}")
        for key, row in rows.items():
            if not isinstance(row, Prediction) or row.model != name or key != row.example_id:
                raise ValueError("Nuansa component model or example ID mismatch")
            if row.status == "ok":
                scores = row.probabilities
                if row.truncated is None:
                    raise ValueError("Require truncation metadata for both Nuansa components")
                if len(scores) != len(LABELS) or LABELS[scores.index(max(scores))] != row.label:
                    raise ValueError("Nuansa component disagrees with canonical probabilities")
        members.append(list(rows.values()))
    return {row.example_id: row for row in average(_ENSEMBLE, "sentiment_3class", members)}
