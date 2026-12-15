"""Offline scoring and analysis of saved predictions."""

import polars as pl

from ..artifacts import read_run, run_dir, write_json
from ..schemas import ScoringSettings
from .metrics import decision, metrics
from .paired import pair_metrics
from .slices import group_slices
from .statistics import compare


def evaluate(run: str, *, comparisons: bool = False, **overrides) -> dict:
    manifest, gold, systems = read_run(run)
    defaults = manifest.experiment.scoring.model_dump()
    settings = ScoringSettings(**(defaults | {k: v for k, v in overrides.items() if v is not None}))
    if bool(settings.binary_rule) != bool(defaults["binary_rule"]):
        raise ValueError("Binary rules apply only to three-class systems on binary gold")
    decisions = {
        name: {key: decision(p, settings.binary_rule) for key, p in index.items()}
        for name, index in systems.items()
    }
    task = manifest.dataset.task
    slices = group_slices(gold, systems, settings.slices)
    scores = {}
    slice_rows = []
    for name, labels in decisions.items():
        scores[name] = metrics(gold, labels, task)
        scores[name]["expected_failures"] = len(manifest.dataset.expected_errors)
        scores[name]["matched_failures"] = sum(
            systems[name][key].error == error
            for key, error in manifest.dataset.expected_errors.items()
        )
        scores[name]["pairs"] = pair_metrics(gold, labels)
        scores[name]["truncated"] = sum(p.truncated is True for p in systems[name].values())
        for (field, value), rows in sorted(slices.items()):
            summary = metrics(rows, labels, task)
            slice_rows.append(
                {
                    "model": name,
                    "field": field,
                    "value": value,
                    "truncated": sum(systems[name][r.example_id].truncated is True for r in rows),
                    **{k: v for k, v in summary.items() if not isinstance(v, dict)},
                    **{
                        f"gold_{label}": summary["gold_counts"].get(label, 0)
                        for label in summary["per_class"]
                    },
                }
            )
    folder = run_dir(run)
    result = {
        "run_id": run,
        "task": task,
        "dataset": manifest.dataset.name,
        "population": manifest.dataset.population,
        "track": manifest.models[0].track,
        "settings": settings.model_dump(),
        "gold_fingerprint": manifest.gold_fingerprint,
        "prediction_fingerprint": manifest.prediction_fingerprint,
        "models": scores,
    }
    write_json(folder / "metrics.json", result)
    pl.DataFrame(slice_rows, infer_schema_length=None).write_parquet(folder / "slices.parquet")
    if comparisons:
        result["comparisons"] = compare(gold, decisions, task, settings, scores)
        write_json(folder / "comparisons.json", result["comparisons"])
    else:
        (folder / "comparisons.json").unlink(missing_ok=True)
    (folder / "report.md").unlink(missing_ok=True)
    return result
