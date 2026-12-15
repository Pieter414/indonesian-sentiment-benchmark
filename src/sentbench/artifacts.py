"""Run storage. Fingerprints identify records by key, independent of file order."""

import hashlib
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

import polars as pl
from pydantic import TypeAdapter

from .schemas import Gold, Name, Prediction, RunManifest


def run_dir(name: str) -> Path:
    return Path("results") / TypeAdapter(Name).validate_python(name)


def digest(value) -> str:
    payload = json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(payload.encode()).hexdigest()


def write_json(path: Path, obj) -> None:
    with NamedTemporaryFile("w", dir=path.parent, delete=False, encoding="utf-8") as file:
        json.dump(obj, file, ensure_ascii=False, sort_keys=True, allow_nan=False, indent=2)
    Path(file.name).replace(path)


def fingerprint(rows: list[Prediction]) -> str:
    ordered = sorted(rows, key=lambda p: (p.model, p.example_id))
    return digest([p.model_dump() for p in ordered])


def save_run(folder: Path, manifest: RunManifest, gold: list[Gold], rows: list[Prediction]):
    folder.mkdir(parents=True, exist_ok=True)
    for name in ("metrics.json", "slices.parquet", "comparisons.json", "report.md"):
        (folder / name).unlink(missing_ok=True)
    write_json(folder / "gold.json", [g.model_dump() for g in gold])
    table = pl.DataFrame(
        [dict(run_id=manifest.run_id, **p.model_dump(mode="json")) for p in rows],
        infer_schema_length=None,
    )
    table.write_parquet(folder / "predictions.parquet")
    write_json(folder / "coverage.json", manifest.counts)
    write_json(folder / "manifest.json", manifest.model_dump(mode="json"))


def read_run(name: str) -> tuple[RunManifest, list[Gold], dict[str, dict[str, Prediction]]]:
    folder = run_dir(name)
    manifest = RunManifest.model_validate_json((folder / "manifest.json").read_bytes())
    if name != manifest.run_id:
        raise ValueError("Run ID does not match the manifest")
    gold = TypeAdapter(list[Gold]).validate_json((folder / "gold.json").read_bytes())
    gold.sort(key=lambda row: row.example_id)
    ids = {row.example_id for row in gold}
    if (
        len(ids) != len(gold)
        or digest([row.model_dump() for row in gold]) != manifest.gold_fingerprint
    ):
        raise ValueError("Gold IDs or annotations do not match the run manifest")

    systems = {model.name: {} for model in manifest.models}
    if manifest.experiment.ensemble_name:
        systems[manifest.experiment.ensemble_name] = {}
    labels = manifest.canonical_labels
    for row in pl.read_parquet(folder / "predictions.parquet").iter_rows(named=True):
        if row.pop("run_id", None) != name:
            raise ValueError("Unexpected prediction run ID")
        p = Prediction.model_validate(row)
        if p.model not in systems or p.example_id not in ids:
            raise ValueError("Unexpected model or example ID")
        if p.example_id in systems[p.model]:
            raise ValueError(f"Duplicate prediction for {p.model}")
        if p.status == "ok":
            scores = p.probabilities
            if len(scores) != len(labels) or labels[scores.index(max(scores))] != p.label:
                raise ValueError("Prediction disagrees with canonical probabilities")
        systems[p.model][p.example_id] = p
    for model, index in systems.items():
        if missing := ids - index.keys():
            raise ValueError(f"{model}: {len(missing)} missing predictions; scoring blocked")
    if (
        fingerprint([p for index in systems.values() for p in index.values()])
        != manifest.prediction_fingerprint
    ):
        raise ValueError("Prediction content does not match the manifest")
    return manifest, gold, systems
