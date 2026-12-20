"""Track B development inputs, frozen budgets and model-free validation replay."""

import json
import math
import platform
import subprocess
import tomllib
from hashlib import file_digest
from importlib.metadata import version
from pathlib import Path
from random import Random

from ..artifacts import digest
from ..datasets import stage4
from ..datasets.loaders import prepare
from ..datasets.public import SOURCES
from ..datasets.validation import validate
from ..evaluation.metrics import metrics
from ..roster import catalog
from ..schemas import LABELS, Dataset, Gold

ROOT = Path("private/training/track-b-pilots-v1")
CODES = ("B02", "B06")
SIZES = {"train": 10520, "validation": 1252}


def runtime():
    revision = stage4.code_revision()
    if not revision or subprocess.check_output(
        [
            "git",
            "status",
            "--porcelain",
            "--",
            "src",
            "configs",
            "manifests/public",
            "uv.lock",
            "pyproject.toml",
        ]
    ):
        raise ValueError("Use a clean committed protocol")
    return {
        "revision": revision,
        "python": platform.python_version(),
        **{p: version(p) for p in ("torch", "transformers", "tokenizers", "safetensors")},
    }


def sha256(path):
    with path.open("rb") as src:
        return file_digest(src, "sha256").hexdigest()


def plan():
    cfg = tomllib.loads(Path("configs/benchmarks/track-b-pilots.toml").read_text())
    roster = catalog()
    defaults = roster["training"]["encoders"]
    if (
        cfg["name"] != ROOT.name
        or tuple(cfg["files"]) != CODES
        or cfg["epochs"] != 1
        or cfg["seed"] != defaults["search_seed"]
        or cfg["length"] != defaults["max_length"]
        or cfg["effective_batch"] != defaults["effective_batch_size"]
        or cfg["micro_batch"] <= 0
        or cfg["effective_batch"] % cfg["micro_batch"]
        or cfg["learning_rate"] != defaults["learning_rates"][1]
        or cfg["weight_decay"] != defaults["weight_decay"]
        or cfg["clip"] != defaults["gradient_clipping"]
        or cfg["warmup"] != defaults["warmup_ratio"]
        or cfg["precision"] != "bf16"
    ):
        raise ValueError("Unexpected development pilot settings")
    cfg["models"] = {code: roster["track_b"][code] for code in CODES}
    cfg["labels"] = list(LABELS)
    cfg["lock"] = sha256(Path("uv.lock"))
    return cfg


def checked_splits(datasets: dict[str, Dataset], inventory, pins):
    if datasets.keys() != SIZES.keys():
        raise ValueError("Only training and validation are permitted")
    for split, dataset in datasets.items():
        m = dataset.manifest
        rows = dataset.examples
        if (
            m.name != f"stage4-frozen01-controlled-smsa-{split}"
            or m.split != split
            or m.population != "public"
            or m.task != "sentiment_3class"
            or m.version != inventory["version"]
            or m.source != SOURCES["smsa"].revision
            or len(rows) != SIZES[split]
            or [r.example_id for r in rows] != inventory[split]
            or any(r.split != split or r.annotation_status != "eligible" for r in rows)
            or {r.label for r in rows} != set(LABELS)
            or digest(dataset.model_dump()) != pins[split]
        ):
            raise ValueError(f"Frozen SmSA {split} changed")
    train, dev = datasets["train"], datasets["validation"]
    validate(Dataset(manifest=train.manifest, examples=train.examples + dev.examples))
    return prepare(train), prepare(dev)


def supervision(pins):
    base = stage4.folder("frozen01")
    records = {}
    for key in ("summary.json", "smsa.json", "track_b.json"):
        records[key] = json.loads((base / key).read_bytes())
        if digest(records[key]) != pins[key]:
            raise ValueError(f"Changed freeze record: {key}")
    summary = records["summary.json"]
    if (
        not summary["frozen"]
        or summary["demo"]
        or summary["blockers"]
        or summary["sources"].keys() != SOURCES.keys()
    ):
        raise ValueError("Expected the authorized four-source freeze")
    datasets = {
        split: stage4.load_split(f"stage4-frozen01-controlled-smsa-{split}") for split in SIZES
    }
    return checked_splits(datasets, records["track_b.json"], pins)


def windows(size, batch, seed):
    order = list(range(size))
    Random(seed).shuffle(order)
    for start in range(0, size, batch):
        yield order[start : start + batch]


def score(gold: list[Gold], probabilities):
    if set(probabilities) != {r.example_id for r in gold} or len(probabilities) != len(gold):
        raise ValueError("Incomplete validation predictions")
    decisions = {}
    for key, row in probabilities.items():
        if (
            len(row) != len(LABELS)
            or not all(0 <= p <= 1 for p in row)
            or not math.isclose(sum(row), 1.0, abs_tol=1e-5)
        ):
            raise ValueError("Invalid canonical probabilities")
        decisions[key] = LABELS[row.index(max(row))]
    return metrics(gold, decisions, "sentiment_3class")


def replay(folder, gold, spec):
    report = json.loads((folder / "report.json").read_bytes())
    rows = json.loads((folder / "probabilities.json").read_bytes())
    result = score(gold, rows)
    if (
        report["spec"] != spec
        or report["model"] != folder.name
        or report["predictions"] != digest(rows)
        or digest(report["metrics"]) != digest(result)
        or report["reload"] != "passed"
    ):
        raise ValueError("Pilot validation replay mismatch")
    return report
