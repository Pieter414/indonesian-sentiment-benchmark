"""Check saved Stage 3 artifacts without importing adapters or loading weights."""

import argparse
import json
import os
import subprocess
from itertools import combinations
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

import polars as pl

from .artifacts import digest, read_run, run_dir
from .datasets.loaders import prepare
from .registry import resolve
from .schemas import Prediction

ATOL = 1e-5


def check_equal(a: Prediction, b: Prediction) -> None:
    if (a.label, a.error, a.token_count, a.truncated) != (
        b.label,
        b.error,
        b.token_count,
        b.truncated,
    ):
        raise ValueError(f"{a.model}: inconsistent decision, error or tokenization")
    if a.status == "ok" and any(
        abs(x - y) > ATOL for x, y in zip(a.probabilities, b.probabilities, strict=True)
    ):
        raise ValueError(f"{a.model}: probability difference exceeds {ATOL}")


def check_run(name: str):
    manifest, gold, systems = read_run(name)
    config, dataset, models = resolve(name)
    inputs, expected_gold = prepare(dataset)
    if (
        manifest.experiment != config
        or manifest.dataset != dataset.manifest
        or manifest.models != models
        or gold != expected_gold
        or manifest.input_fingerprint != digest([item.model_dump() for item in inputs])
    ):
        raise ValueError(f"{name}: saved run differs from the frozen configuration or fixture")
    if json.loads((run_dir(name) / "coverage.json").read_bytes()) != manifest.counts:
        raise ValueError(f"{name}: inconsistent coverage files")
    for model, index in systems.items():
        errors = {key: row.error for key, row in index.items() if row.status == "failed"}
        if errors != dataset.manifest.expected_errors:
            raise ValueError(f"{model}: unexpected failure set or error category")
        counts = manifest.counts[model]
        if (
            counts["missing"] != 0
            or counts["requested"] != len(inputs)
            or counts["successful"] != len(inputs) - len(errors)
            or counts["failed"] != len(errors)
        ):
            raise ValueError(f"{model}: coverage disagrees with predictions")
        check_equal(index["r089"], index["r097"])
        if not index["r096"].truncated:
            raise ValueError(f"{model}: long case did not record truncation")
    return manifest, systems


def check_replay(name: str) -> None:
    source = run_dir(name)
    with TemporaryDirectory(dir=source.parent) as tmp:
        target = Path(tmp) / source
        target.mkdir(parents=True)
        for file in ("manifest.json", "gold.json", "predictions.parquet"):
            copyfile(source / file, target / file)
        subprocess.run(
            ["sentbench", "report", "--run", name],
            cwd=tmp,
            env={**os.environ, "CUDA_VISIBLE_DEVICES": "", "HF_HUB_OFFLINE": "1"},
            check=True,
            stdout=subprocess.DEVNULL,
        )
        for file in ("metrics.json", "comparisons.json", "report.md"):
            if (source / file).read_bytes() != (target / file).read_bytes():
                raise ValueError(f"{name}: offline replay changed {file}")
        slices = pl.read_parquet(source / "slices.parquet")
        if not slices.equals(pl.read_parquet(target / "slices.parquet")):
            raise ValueError(f"{name}: offline replay changed slice rows")
        comparisons = json.loads((target / "comparisons.json").read_bytes())
        pairs = [(p["left"], p["right"]) for p in comparisons["pairs"]]
        expected = list(combinations(resolve(name)[0].models, 2))
        if pairs != expected or comparisons["withheld"]:
            raise ValueError(f"{name}: incomplete smoke comparison")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--track-a", action="store_true", help="Verify the two new classifiers")
    parser.add_argument("--shuffled", action="store_true", help="Also verify the second pass")
    args = parser.parse_args()
    name = "track_a_smoke" if args.track_a else "release0"
    manifest, systems = check_run(name)
    check_replay(name)
    if args.shuffled:
        other, shuffled = check_run(name + "_shuffled")
        if other.models != manifest.models or other.dataset != manifest.dataset:
            raise ValueError("Shuffled pass used different models or fixture")
        if manifest.environment != other.environment:
            raise ValueError("Shuffled pass used a different runtime or revision")
        for model, index in systems.items():
            for key, row in index.items():
                check_equal(row, shuffled[model][key])
    print(
        json.dumps(
            {
                "run": manifest.run_id,
                "revision": manifest.environment["code_revision"],
                "device": manifest.environment["device"],
                "coverage": manifest.counts,
                "replay": "passed",
                "shuffled": "passed" if args.shuffled else "not checked",
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
