"""Reference-only experiments over existing Stage 4 test manifests."""

import json
from typing import Literal

from pydantic import PositiveInt

from .artifacts import digest
from .datasets.audit import POLICY
from .datasets.public import SOURCES, metadata
from .datasets.stage4 import folder, load_split
from .registry import load_config
from .schemas import (
    Commit,
    Contract,
    Dataset,
    ExperimentConfig,
    InferenceSettings,
    Name,
    ScoringSettings,
)


class Sizes(Contract):
    official: PositiveInt
    controlled: PositiveInt


class Reference(Contract):
    name: Literal["reference-v0"]
    audit: Literal["frozen01"]
    revision: Commit
    models: tuple[Name, ...]
    inference: InferenceSettings
    sources: dict[Name, Sizes]


def suite() -> Reference:
    spec = load_config("benchmarks", "reference-v0", Reference)
    if spec.sources.keys() != SOURCES.keys():
        raise ValueError("Reference v0 requires the four audited sources")
    return spec


def experiments(spec: Reference) -> dict[str, ExperimentConfig]:
    configs = {}
    for source in spec.sources:
        for protocol in ("controlled", "official"):
            name = f"{spec.name}-{protocol}-{source}"
            binary = SOURCES[source].task == "sentiment_binary"
            configs[name] = ExperimentConfig(
                name=name,
                dataset=f"stage4-{spec.audit}-{protocol}-{source}-test",
                models=spec.models,
                inference=spec.inference,
                scoring=ScoringSettings(
                    binary_rule="unrestricted" if binary else None,
                    bootstrap_seed=20261215,
                    bootstrap_draws=10000,
                ),
            )
    return configs


def resolve_reference(name: str) -> tuple[ExperimentConfig, Dataset]:
    spec = suite()
    config = experiments(spec).get(name)
    if config is None:
        raise ValueError("Unknown reference-v0 experiment")
    _, _, protocol, source = name.split("-")
    path = folder(spec.audit) / f"{protocol}.json"
    if not path.is_file():
        raise ValueError(
            f"Missing private Stage 4 manifest: {path}. "
            "Run verification in the GPU server checkout containing frozen01. "
            "For the local catalog, run sentbench benchmark-v0 without --verify."
        )
    record = json.loads(path.read_bytes())
    if (
        record.get("code_revision") != spec.revision
        or record.get("protocol") != protocol
        or digest(record.get("policy")) != digest(POLICY)
        or digest(record.get("sources")) != digest(metadata(set(spec.sources)))
        or (protocol == "controlled" and record.get("cross_split") != 0)
    ):
        raise ValueError("Reference v0 requires the verified Stage 4 manifests")
    dataset = load_split(config.dataset)
    meta = dataset.manifest
    if (
        meta.population != "public"
        or meta.split != "test"
        or meta.task != SOURCES[source].task
        or meta.source != SOURCES[source].revision
        or len(dataset.examples) != getattr(spec.sources[source], protocol)
        or any(r.split != "test" or r.annotation_status != "eligible" for r in dataset.examples)
    ):
        raise ValueError("Reference split differs from the Stage 4 audit")
    return config, dataset
