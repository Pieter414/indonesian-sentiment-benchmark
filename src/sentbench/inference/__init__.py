"""Batched prediction, cache identity, and execution status accounting."""

import json
import platform
import subprocess
from importlib.metadata import version
from pathlib import Path

from ..adapters.base import Adapter, align, load_adapter
from ..adapters.ensemble import average
from ..artifacts import digest, fingerprint, run_dir, save_run, write_json
from ..datasets.loaders import prepare
from ..preprocessing import preprocess
from ..registry import resolve
from ..schemas import (
    InferenceSettings,
    Model,
    ModelInput,
    Prediction,
    ReleasedModel,
    RunManifest,
    labels_for,
)


def environment(model: Model, settings: InferenceSettings) -> dict[str, str]:
    try:
        revision = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        revision = "unavailable"
    env = {
        "code_revision": revision,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "device": platform.machine(),
        "sentbench": version("sentbench"),
        "adapter_version": "1",
        "polars": version("polars"),
        "numpy": version("numpy"),
    }
    if isinstance(model, ReleasedModel):
        try:
            import torch

            env.update({pkg: version(pkg) for pkg in ("torch", "transformers", "tokenizers")})
        except ImportError as exc:
            raise RuntimeError("Run uv sync --extra hf on the inference server") from exc
        if settings.device == "cuda":
            env.update(device=torch.cuda.get_device_name(), cuda=str(torch.version.cuda))
    elif settings.device != "cpu" or settings.precision != "float32":
        raise ValueError("Synthetic checks use the default CPU settings")
    return env


def predict_batch(adapter: Adapter, model: Model, batch: list[ModelInput]) -> list[Prediction]:
    usable = [x for x in batch if x.text.strip()]
    try:
        outputs = adapter.predict(usable) if usable else {}
    except (RuntimeError, ValueError, OverflowError) as exc:
        if len(batch) > 1:
            return [predict_batch(adapter, model, [x])[0] for x in batch]
        return [
            Prediction(
                example_id=batch[0].example_id,
                model=model.name,
                status="failed",
                error=type(exc).__name__,
            )
        ]
    if outputs.keys() != {x.example_id for x in usable}:
        raise ValueError("Adapter returned mismatched example IDs")
    return [
        align(model, item.example_id, outputs[item.example_id])
        if item.text.strip()
        else Prediction(
            example_id=item.example_id, model=model.name, status="failed", error="empty_input"
        )
        for item in batch
    ]


def predict_system(
    model: Model, inputs: list[ModelInput], settings: InferenceSettings, cache_dir: Path
) -> tuple[list[Prediction], int]:
    cache_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    hits = 0
    adapter = None
    for start in range(0, len(inputs), settings.batch_size):
        batch = inputs[start : start + settings.batch_size]
        path = cache_dir / f"{start}.json"
        if path.exists():
            cached = json.loads(path.read_bytes())
            records = cached["records"]
            if cached["fingerprint"] != digest(records):
                raise ValueError(f"Corrupt prediction cache: {path}")
            batch_rows = [Prediction.model_validate(p) for p in records]
            if [p.example_id for p in batch_rows] != [x.example_id for x in batch] or any(
                p.model != model.name for p in batch_rows
            ):
                raise ValueError(f"Cache identity mismatch: {path}")
            hits += len(batch_rows)
        else:
            if adapter is None:
                adapter = load_adapter(model, settings)
            prepared = [
                ModelInput(example_id=x.example_id, text=preprocess(x.text, model.preprocessing))
                for x in batch
            ]
            batch_rows = predict_batch(adapter, model, prepared)
            if all(p.status == "ok" for p in batch_rows):
                records = [p.model_dump(mode="json") for p in batch_rows]
                write_json(path, {"records": records, "fingerprint": digest(records)})
        rows.extend(batch_rows)
    return rows, hits


def predict(experiment: str, run_id: str) -> RunManifest:
    folder = run_dir(run_id)
    config, dataset, models = resolve(experiment)
    inputs, gold = prepare(dataset)
    input_hash = digest([x.model_dump() for x in inputs])
    env = environment(models[0], config.inference)
    systems = {}
    keys = {}
    counts = {}
    for model in models:
        key = digest(
            {
                "inputs": input_hash,
                "model": model.model_dump(mode="json"),
                "settings": config.inference.model_dump(),
                "runtime": {k: v for k, v in env.items() if k != "code_revision"},
            }
        )
        keys[model.name] = key
        rows, hits = predict_system(model, inputs, config.inference, folder.parent / ".cache" / key)
        systems[model.name] = rows
        counts[model.name] = {"cached": hits}
    if config.ensemble_name:
        systems[config.ensemble_name] = average(
            config.ensemble_name, models[0].task, list(systems.values())
        )
    for name, items in systems.items():
        failed = sum(row.status == "failed" for row in items)
        counts.setdefault(name, {"cached": 0}).update(
            requested=len(inputs),
            successful=len(items) - failed,
            failed=failed,
            missing=len(inputs) - len(items),
        )
    rows = [row for items in systems.values() for row in items]
    manifest = RunManifest(
        run_id=run_id,
        experiment=config,
        dataset=dataset.manifest,
        models=models,
        canonical_labels=labels_for(models[0].task),
        environment=env,
        input_fingerprint=input_hash,
        cache_keys=keys,
        counts=counts,
        gold_fingerprint=digest([x.model_dump() for x in gold]),
        prediction_fingerprint=fingerprint(rows),
    )
    save_run(folder, manifest, gold, rows)
    return manifest
