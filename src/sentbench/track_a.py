"""One authorized expansion of the frozen reference comparison, with offline replay."""

import argparse
import json
import os
import subprocess
from dataclasses import dataclass
from pathlib import Path

from . import reference_v0 as ref
from . import two_stage
from .artifacts import digest, fingerprint, read_run, run_dir, write_json
from .fieldwork import record
from .public_layers import Rules, save_report
from .registry import load_config
from .roster import catalog, derive_ensemble
from .schemas import DatasetManifest, ExperimentConfig, ReleasedModel

ROOT = Path("private/evaluation/track-a-v1")
REFERENCE = Path("private/evaluation/questions-v1/scored/scores.json")
REFERENCE_SHA = "8f146f0239e3945b7b665a4f14447752268c4141835a09d7d9b205d878fd9b91"
BUDGET = 37790


@dataclass(frozen=True)
class Comparison:
    """Identity of a joined analysis; the two inference manifests stay separate."""

    run_id: str
    dataset: DatasetManifest
    experiment: ExperimentConfig
    gold_fingerprint: str
    prediction_fingerprint: str


def _additional(name, config, models, population, runtime):
    manifest, gold, systems = read_run(name)
    if (
        manifest.experiment != config
        or manifest.models != models
        or manifest.dataset != population.manifest
        or manifest.input_fingerprint != population.inputs
        or manifest.gold_fingerprint != population.gold
        or manifest.environment != runtime
    ):
        raise ValueError(f"{name}: new predictions differ from the frozen comparison")
    n = len(gold)
    expected = {"requested": n, "successful": n, "failed": 0, "missing": 0, "cached": 0}
    if manifest.counts != dict.fromkeys(config.models, expected) or any(
        p.status != "ok" or p.truncated is None
        for index in systems.values()
        for p in index.values()
    ):
        raise ValueError(f"{name}: incomplete or cached predictions")
    return manifest, systems


def run(action: str) -> dict:
    if action not in {"prepare", "run", "score"}:
        raise ValueError("Unknown Track A action")
    if any(p.is_symlink() for p in (ROOT.parent.parent, ROOT.parent, ROOT, Path("results"))):
        raise ValueError("Use an isolated Track A workspace")
    spec, reference_models = ref.locked_suite()
    roster = catalog()["track_a"]
    models = tuple(load_config("models", roster[k]["name"], ReleasedModel) for k in ("A02", "A06"))
    rules = load_config("benchmarks", "public-layers", Rules)
    configs, datasets, populations = {}, {}, {}
    for key, expected in ref.experiments(spec).items():
        config, dataset, registered = ref.resolve(key)
        if config != expected or registered != reference_models:
            raise ValueError("Reference configuration changed")
        name = key.replace("reference-v0-", "track-a-v1-")
        configs[key] = config.model_copy(
            update={"name": name, "models": tuple(m.name for m in models)}
        )
        datasets[key] = dataset
        populations[name] = two_stage._population(key, dataset, rules, {})
    requests = len(models) * sum(pop.support["eligible"] for pop in populations.values())
    if requests != BUDGET:
        raise ValueError("Unexpected Track A prediction budget")
    policy = {
        "comparison": "track-a-v1",
        "suite": spec.model_dump(),
        "roster": roster,
        "marker_rules": rules.model_dump(),
        "reference_sha256": REFERENCE_SHA,
        "requests": requests,
        "runs": {
            key: {**populations[c.name].specification(), "additional": c.model_dump()}
            for key, c in configs.items()
        },
    }
    ROOT.mkdir(mode=0o700, parents=True, exist_ok=True)
    record(ROOT, "prepared", {"spec": policy}, create=action == "prepare")
    reference = json.loads(REFERENCE.read_bytes())
    if digest(reference) != REFERENCE_SHA or reference["runs"].keys() != configs.keys():
        raise ValueError("Prior two-stage replay changed")
    originals = {}
    for key, config in configs.items():
        pop = populations[config.name]
        saved = ref.check_saved(key, spec, reference_models, (pop.inputs, pop.gold))
        baseline = reference["runs"][key]["original"]
        if saved[0].dataset != pop.manifest or any(
            result["prediction_fingerprint"] != saved[0].prediction_fingerprint
            for result in baseline.values()
        ):
            raise ValueError("Reference run differs from the verified replay")
        originals[key] = saved
    status = {"spec_sha256": digest(policy), "runs": len(configs), "requests": requests}
    if action == "prepare":
        return status

    if action == "run":
        from .inference import cache_key, environment, predict_resolved

        if (
            os.environ.get("CUDA_VISIBLE_DEVICES") not in {"0", "1"}
            or os.environ.get("HF_HUB_OFFLINE") != "1"
        ):
            raise ValueError("Select one free GPU and disable Hub access")
        if (ROOT / "execution").exists() or any(run_dir(c.name).exists() for c in configs.values()):
            raise ValueError(
                "Track A already started; inspect privately, never repeat a spent pass"
            )
        runtime = environment(models[0], spec.inference)
        keys = {
            cache_key(pop.inputs, model, spec.inference, runtime)
            for pop in populations.values()
            for model in models
        }
        if len(keys) != len(configs) * len(models) or any(
            (Path("results/.cache") / key).exists() for key in keys
        ):
            raise ValueError("Duplicate or existing prediction cache; review before starting")
        if runtime["code_revision"] == "unavailable" or subprocess.check_output(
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
            raise ValueError("Use the clean protocol revision")
    else:
        execution = ROOT / "execution/runtime.json"
        if execution.is_symlink() or not execution.is_file():
            raise ValueError("Missing Track A execution record")
        runtime = json.loads(execution.read_bytes())
    for manifest, _, _ in originals.values():
        if manifest.environment | {"code_revision": runtime["code_revision"]} != runtime:
            raise ValueError("Reference and expansion inference environments differ")
    if action == "run":
        (ROOT / "execution").mkdir(mode=0o700)
        write_json(ROOT / "execution/runtime.json", runtime)

    verified, provenance = {}, {}
    for key, config in configs.items():
        name = config.name
        pop = populations[name]
        if action == "run":
            run_dir(name).mkdir(mode=0o700)
            predict_resolved(name, config, datasets[key], models)
        extra, new = _additional(name, config, models, pop, runtime)
        original, gold, systems = originals[key]
        merged = systems | new
        merged["nuansa_ensemble"] = derive_ensemble(merged)
        if set(merged) != {entry["name"] for entry in roster.values()}:
            raise ValueError("Incomplete comparison roster")
        panel = Comparison(
            name,
            pop.manifest,
            config,
            pop.gold,
            fingerprint([p for rows in merged.values() for p in rows.values()]),
        )
        provenance[name] = {
            "reference": original.prediction_fingerprint,
            "additional": extra.prediction_fingerprint,
            "combined": panel.prediction_fingerprint,
            "coverage": extra.counts,
        }
        verified[name] = panel, gold, merged
        if action == "run":
            print(name, "verified", len(gold) * len(models), flush=True)
    record(ROOT, "completed", {"components": provenance}, create=action == "run")
    if action == "run":
        return {**status, "components_sha256": digest(provenance)}

    results = two_stage.analyze_verified(verified, populations, status["spec_sha256"])
    for key, config in configs.items():
        for rule, baseline in reference["runs"][key]["original"].items():
            report = results["runs"][config.name]["original"][rule]
            for subset in ("pooled", *baseline["language_comparisons"]):
                for model, score in baseline["scores"][subset].items():
                    if digest(report["scores"][subset][model]) != digest(score):
                        raise ValueError("Reference scores changed in the expanded comparison")
    results["components"] = provenance
    results["runtime"] = runtime
    save_report(ROOT / "scored", results, two_stage._report(results))
    return {**status, "sha256": digest(results), "report": str(ROOT / "scored/report.md")}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "run", "score"))
    print(json.dumps(run(parser.parse_args().action), indent=2))
