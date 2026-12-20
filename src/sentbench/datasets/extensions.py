"""Synthetic, evaluation-only staging for the optional Stage 4 sources."""

import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Annotated, Literal, Self

from pydantic import Field, model_validator

from ..artifacts import digest
from ..evaluation.metrics import metrics
from ..evaluation.paired import pair_metrics
from ..schemas import LABELS, Contract, Dataset, DatasetManifest, Example, Label, Name, Text
from .screening import Decision, Entry, Screen, screen
from .validation import validate


class _Original(Entry, strict=True):
    source_id: Name
    label: Label


class Indonglish(_Original):
    source: Literal["indonglish"]
    variant: Literal["skenario-ori"]
    processed: tuple[Entry, ...] = Field(default=(), max_length=3)


class Finance(_Original):
    source: Literal["id_smsa"]
    variant: Literal["indonesian_original"]
    translations: tuple[Entry, ...] = ()


class Mobile(_Original):
    source: Literal["mobile"]
    exports: tuple[Entry, ...] = ()


class Nuansa(_Original):
    source: Literal["nuansa"]
    domain: Literal["product", "out_of_topic", "in_domain"]


class Deadpan(_Original):
    source: Literal["deadpan"]
    pair_id: Name
    role: Literal["sarcastic", "literal"]

    @model_validator(mode="after")
    def check_role(self) -> Self:
        if self.label != ("negative" if self.role == "sarcastic" else "positive"):
            raise ValueError("Expected a sarcastic negative or a literal positive")
        return self


class Ecomm(_Original):
    source: Literal["ecomm_sarcasm"]
    source_index: int = Field(ge=0)
    category: Text


Row = Annotated[
    Indonglish | Finance | Mobile | Nuansa | Deadpan | Ecomm, Field(discriminator="source")
]


class Staging(Contract, strict=True):
    population: Literal["synthetic"]
    rights: Literal["pending"] = "pending"
    use: Literal["evaluation_only"] = "evaluation_only"
    rows: tuple[Row, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def check_membership(self) -> Self:
        roles = defaultdict(list)
        indices = set()
        originals = set()
        for row in self.rows:
            source_identity = row.source, row.source_id
            if source_identity in originals:
                raise ValueError("Expected one original per source item")
            originals.add(source_identity)
            if isinstance(row, Deadpan):
                roles[row.pair_id].append(row.role)
            if isinstance(row, Ecomm):
                if row.source_index in indices:
                    raise ValueError("Duplicate e-commerce parent index")
                indices.add(row.source_index)
        if any(sorted(pair) != ["literal", "sarcastic"] for pair in roles.values()):
            raise ValueError("Expected one literal and one sarcastic member per pair")
        return self


class Readiness(Contract):
    rights: Literal["pending"] = "pending"
    ready: Literal[False] = False
    review: Text
    origin: Literal["candidate", "unreplicated", "reconstruction"] = "candidate"
    reported_evaluation: tuple[Name, ...] = ()
    supervision: Literal["unknown", "reported_eval_only"] = "unknown"
    verified_item_overlap: Literal["unknown"] = "unknown"


_NUANSA_SYSTEMS = ("A01", "A02", "A03")
READINESS = {
    "indonglish": Readiness(review="X terms, wording, actual mixing and reviewer fluency"),
    "id_smsa": Readiness(review="X terms, counts, voting, targets and financial polarity"),
    "mobile": Readiness(review="Noncommercial processing, adaptations, sampling and emotion guide"),
    "nuansa": Readiness(
        review="Authorized inventories, model labeling, split and checkpoint fingerprints",
        origin="unreplicated",
        reported_evaluation=_NUANSA_SYSTEMS,
    ),
    "deadpan": Readiness(
        review="Original pair allocation, generation and training exclusions",
        origin="unreplicated",
        reported_evaluation=_NUANSA_SYSTEMS,
    ),
    "ecomm_sarcasm": Readiness(
        review="Parent rights, historical selection, normalization and fingerprints",
        origin="reconstruction",
        reported_evaluation=_NUANSA_SYSTEMS,
        supervision="reported_eval_only",
    ),
}


@dataclass(frozen=True)
class Prepared:
    audit: Screen
    datasets: dict[str, Dataset]
    ecomm_indices: tuple[int, ...]
    ecomm_counts: dict[str, int]

    @property
    def matches_reported_ecomm_support(self) -> bool:
        return self.ecomm_counts == {"negative": 64}


def _entries(row: Row) -> list[Entry]:
    links = (row.source_id, *row.links)
    variants = ()
    if isinstance(row, Indonglish):
        variants = row.processed
    elif isinstance(row, Finance):
        variants = row.translations
    elif isinstance(row, Mobile):
        variants = row.exports
    elif isinstance(row, Deadpan):
        links += (f"deadpan-pair-{row.pair_id}",)
    return [
        Entry(id=row.id, text=row.text, links=links),
        *(Entry(id=v.id, text=v.text, links=(row.source_id, *v.links)) for v in variants),
    ]


def prepare(
    staging: Staging,
    references: dict[str, list[Entry]],
    decisions: dict[str, Decision] | None = None,
) -> Prepared:
    """Screen every supplied version together. Only originals enter test datasets."""
    entries = [entry for row in staging.rows for entry in _entries(row)]
    audit = screen(entries, references, decisions)
    selected = sorted(
        (
            r
            for r in staging.rows
            if isinstance(r, Ecomm) and r.category.strip().lower() == "sarcasm"
        ),
        key=lambda r: r.source_index,
    )
    random.Random(42).shuffle(selected)
    selected = selected[:500]
    originals = [r for r in staging.rows if not isinstance(r, Ecomm)]
    retained = defaultdict(list)
    for row in [*originals, *selected]:
        if row.id in audit.excluded:
            continue
        retained[row.source].append(
            Example(
                example_id=row.id,
                text=row.text,
                label=row.label,
                source_group=audit.groups[row.id],
                split="test",
                domain=row.domain if isinstance(row, Nuansa) else row.source,
                platform="synthetic",
                language="id_en" if isinstance(row, Indonglish) else "id",
                pair_id=row.pair_id if isinstance(row, Deadpan) else None,
                phenomena=(row.role,) if isinstance(row, Deadpan) else (),
            )
        )
    version = digest([staging.model_dump(), audit.snapshot, decisions or {}])
    datasets = {}
    for source, examples in retained.items():
        manifest = DatasetManifest(
            name=f"synthetic-{source}-{READINESS[source].origin}",
            population="synthetic",
            task="sentiment_3class",
            version=version,
            source=source,
            license="Synthetic only. Source rights pending.",
            split="test",
        )
        dataset = Dataset(manifest=manifest, examples=examples)
        validate(dataset)
        datasets[source] = dataset
    return Prepared(
        audit=audit,
        datasets=datasets,
        ecomm_indices=tuple(r.source_index for r in selected),
        ecomm_counts=dict(Counter(r.label for r in selected)),
    )


def nuansa_scores(prepared: Prepared, decisions: dict[str, Label]) -> dict:
    """Score complete synthetic decisions, never a partial or relabeled historical run."""
    rows = {
        key: prepared.datasets[key].examples if key in prepared.datasets else []
        for key in ("nuansa", "deadpan", "ecomm_sarcasm")
    }
    expected = {row.example_id for group in rows.values() for row in group}
    if not expected or expected != decisions.keys() or not set(decisions.values()) <= set(LABELS):
        raise ValueError("Require complete Nuansa decisions")
    result = {}
    if pooled := rows["nuansa"]:
        product = [row for row in pooled if row.domain == "product"]
        complete = {row.domain for row in pooled} == {"product", "out_of_topic", "in_domain"}
        result["pooled"] = {
            "support": len(pooled),
            "accuracy": metrics(pooled, decisions, "sentiment_3class")["accuracy"]
            if complete
            else None,
        }
        result["product_fpr"] = {
            "support": sum(row.label != "negative" for row in product),
            "rate": metrics(product, decisions, "sentiment_3class")["negative_fpr"],
        }
    if pairs := rows["deadpan"]:
        pair = pair_metrics(pairs, decisions)["changing"]
        classes = metrics(pairs, decisions, "sentiment_3class")["per_class"]
        result["deadpan"] = {
            "pairs": pair["eligible"],
            "both_correct": pair["both_correct"],
            "sarcastic_recall": classes["negative"]["recall"],
            "literal_recall": classes["positive"]["recall"],
        }
    if ecomm := rows["ecomm_sarcasm"]:
        if set(prepared.ecomm_counts) != {"negative"}:
            raise ValueError("The reconstructed selection is not all negative")
        scores = metrics(ecomm, decisions, "sentiment_3class")
        result["ecomm_sarcasm"] = {
            "support": len(ecomm),
            "negative_recall": scores["negative_recall"],
            "negative_fpr": scores["negative_fpr"],
            "macro_f1": scores["macro_f1"],
        }
    return result
