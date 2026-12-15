"""Source-specific conversion to benchmark examples."""

from ..schemas import Dataset, Gold, ModelInput
from .validation import validate


def prepare(dataset: Dataset) -> tuple[list[ModelInput], list[Gold]]:
    validate(dataset)
    rows = sorted(
        (x for x in dataset.examples if x.split == dataset.manifest.split),
        key=lambda x: x.example_id,
    )
    inputs = [ModelInput(example_id=x.example_id, text=x.text) for x in rows]
    gold = [Gold.model_validate(x.model_dump(include=set(Gold.model_fields))) for x in rows]
    return inputs, gold
