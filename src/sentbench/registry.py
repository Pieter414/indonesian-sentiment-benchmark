"""Model, dataset, and experiment configuration resolution."""

from pathlib import Path

import yaml
from pydantic import TypeAdapter

from .schemas import Dataset, ExperimentConfig, Model, Name


class UniqueLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        mapping = super().construct_mapping(node, deep)
        if len(mapping) != len(node.value):
            raise ValueError(f"Duplicate YAML key at {node.start_mark}")
        return mapping


def load_config(directory: str, name: str, schema):
    key = TypeAdapter(Name).validate_python(name)
    if directory == "datasets" and schema is Dataset and key.startswith("stage4-"):
        from .datasets.stage4 import load_split

        return load_split(key)
    path = Path("configs") / directory / f"{key}.yaml"
    obj = TypeAdapter(schema).validate_python(
        yaml.load(path.read_text(encoding="utf-8"), Loader=UniqueLoader)
    )
    declared = obj.manifest.name if isinstance(obj, Dataset) else obj.name
    if declared != key:
        raise ValueError(f"{path} declares a different name")
    return obj


def resolve(name: str) -> tuple[ExperimentConfig, Dataset, tuple[Model, ...]]:
    if name.startswith("reference-v0-"):
        from .benchmark import resolve_reference

        experiment, dataset = resolve_reference(name)
    else:
        experiment = load_config("experiments", name, ExperimentConfig)
        dataset = load_config("datasets", experiment.dataset, Dataset)
    models = tuple(load_config("models", key, Model) for key in experiment.models)
    if len({(m.track, m.task) for m in models}) != 1:
        raise ValueError("Compare only systems with the same track and output task")

    task = dataset.manifest.task
    rule = experiment.scoring.binary_rule
    if task == "sentiment_binary" and models[0].task == "sentiment_3class":
        if not rule:
            raise ValueError("Three-class systems on binary gold require an explicit binary_rule")
    elif task != models[0].task or rule:
        raise ValueError("Incompatible model task, dataset task, or binary rule")
    return experiment, dataset, models
