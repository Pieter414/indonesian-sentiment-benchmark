"""Task compatibility, example identity, and split validation."""

from collections import Counter

from ..schemas import Dataset, labels_for


def validate(dataset: Dataset) -> None:
    expected = dataset.manifest.expected_errors
    if expected and dataset.manifest.population != "synthetic":
        raise ValueError("Only synthetic fixtures may declare expected errors")
    excluded = {
        row.example_id
        for row in dataset.examples
        if row.split == dataset.manifest.split and row.annotation_status == "excluded"
    }
    if not expected.keys() <= excluded:
        raise ValueError("Expected errors must reference excluded IDs in the selected split")
    ids = set()
    splits = {}
    pair_groups = {}
    pairs = Counter()
    for row in dataset.examples:
        if row.example_id in ids:
            raise ValueError("Duplicate example ID")
        ids.add(row.example_id)
        if row.label and row.label not in labels_for(dataset.manifest.task):
            raise ValueError("Gold label outside dataset task")
        for field in ("source_group", "thread_id", "pair_id"):
            value = getattr(row, field)
            if value and splits.setdefault((field, value), row.split) != row.split:
                raise ValueError(f"Cross-split overlap in {field}")
        if row.pair_id:
            pairs[row.pair_id] += 1
            if pair_groups.setdefault(row.pair_id, row.source_group) != row.source_group:
                raise ValueError("Pair members must share a source group")
    if any(size != 2 for size in pairs.values()):
        raise ValueError("Expected exactly two examples per pair")
    if not any(
        x.split == dataset.manifest.split and x.annotation_status == "eligible"
        for x in dataset.examples
    ):
        raise ValueError("Requested split has no eligible examples")
