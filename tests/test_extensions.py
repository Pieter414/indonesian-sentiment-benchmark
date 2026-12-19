import json

import pytest
from pydantic import ValidationError

from sentbench.datasets.extensions import READINESS, Staging, nuansa_scores, prepare
from sentbench.datasets.public import SOURCES
from sentbench.datasets.screening import REQUIRED, Entry


@pytest.fixture
def references():
    return {key: [Entry(id=f"ref-{key}", text=key)] for key in REQUIRED}


def row(key, source="mobile", label="neutral", **fields):
    return {
        "id": key,
        "source": source,
        "source_id": f"src-{key}",
        "text": key,
        "label": label,
    } | fields


def stage(*rows, **fields):
    return Staging.model_validate_json(
        json.dumps({"population": "synthetic", "rows": rows, **fields})
    )


def pair():
    return (
        row("a", "deadpan", "negative", pair_id="p", role="sarcastic"),
        row("b", "deadpan", "positive", pair_id="p", role="literal"),
    )


def challenge(i, label="negative", category=" Sarcasm "):
    return row(f"e{i}", "ecomm_sarcasm", label, source_index=i, category=category)


@pytest.mark.parametrize(
    "fields",
    [{"rights": "approved"}, {"population": "public"}, {"use": "train"}, {"origin": "replica"}],
)
def test_no_release_or_replica_switch(fields):
    with pytest.raises(ValidationError):
        stage(row("x"), **fields)


@pytest.mark.parametrize(
    "bad",
    [
        row("x", label="joy"),
        row("x", label=1),
        row("x", rating=5),
        row("x", text=" "),
        row("x", "indonglish", variant="processed"),
        row("x", "id_smsa", variant="translation"),
        row("x", "nuansa", domain="stress"),
        challenge("1"),
        challenge(-1),
    ],
)
def test_canonical_fields_only(bad):
    with pytest.raises(ValidationError):
        stage(bad)


def test_review_is_not_authorization():
    assert set(SOURCES) == {"smsa", "nusax", "prdect_id", "indolem"}
    assert not READINESS.keys() & SOURCES.keys()
    assert all(not item.ready and item.rights == "pending" for item in READINESS.values())
    assert READINESS["id_smsa"].reported_evaluation == ()
    assert READINESS["deadpan"].origin == "unreplicated"
    ecomm = READINESS["ecomm_sarcasm"]
    assert ecomm.origin == "reconstruction"
    assert ecomm.reported_evaluation == ("A01", "A02", "A03")
    assert ecomm.verified_item_overlap == "unknown"


def test_missing_empty_and_duplicate_inventories_block_screen(references):
    for missing in references:
        subset = references.copy()
        del subset[missing]
        for refs in (subset, subset | {missing: []}):
            with pytest.raises(ValueError):
                prepare(stage(row("x")), refs)
    with pytest.raises(ValueError):
        prepare(stage(row("x"), row("x", "nuansa", domain="product")), references)
    with pytest.raises(ValueError):
        stage(challenge(0), challenge(0) | {"id": "second", "source_id": "copy"})


def test_versions_and_source_links_propagate_without_scoring_derivatives(references):
    references["trial"] = [Entry(id="r", text="ＣＯＰＹ  Me", links=("shared",))]
    fixture = stage(
        row(
            "a",
            "id_smsa",
            variant="indonesian_original",
            translations=[{"id": "en", "text": "copy me"}],
            links=["thread"],
        ),
        row("b", exports=[{"id": "export", "text": "export", "links": ["thread"]}]),
        row("c", source_id="shared"),
        row(
            "d",
            "indonglish",
            variant="skenario-ori",
            text="  Never CHANGED ",
            processed=[{"id": "proc", "text": "distinct"}],
        ),
        row("f", "id_smsa", variant="indonesian_original"),
        row("g", exports=[{"id": "export2", "text": "distinct"}]),
    )
    prepared = prepare(fixture, references)
    assert prepared.audit.excluded.keys() == {"a", "en", "b", "export", "c"}
    examples = {r.example_id: r for ds in prepared.datasets.values() for r in ds.examples}
    assert examples.keys() == {"d", "f", "g"}
    assert examples["d"].text == "  Never CHANGED "
    assert examples["d"].source_group == examples["g"].source_group
    assert all(ds.manifest.population == "synthetic" for ds in prepared.datasets.values())


def test_pair_quarantine_and_snapshot_bound_review(references):
    text = "Paket terlambat seminggu padahal ongkosnya mahal"
    references["guide"] = [Entry(id="ref", text=text)]
    a, b = pair()
    fixture = stage(a | {"text": text + "!"}, b)
    held = prepare(fixture, references)
    assert not held.datasets
    (key,) = held.audit.pending
    assert not prepare(fixture, references, {key: "accept"}).datasets
    assert len(prepare(fixture, references, {key: "reject"}).datasets["deadpan"].examples) == 2
    with pytest.raises(ValueError):
        prepare(stage(a, b), references, {key: "reject"})


def test_complete_roles_required():
    a, b = pair()
    for bad in (
        (a,),
        (a, b | {"label": "negative"}),
        (a, b | {"role": "sarcastic", "label": "negative"}),
    ):
        with pytest.raises(ValidationError):
            stage(*bad)


def test_disjoint_nuansa_denominators(references):
    prepared = prepare(
        stage(
            row("x", "nuansa", "negative", domain="product"),
            row("y", "nuansa", "neutral", domain="product"),
            row("z", "nuansa", "positive", domain="product"),
            row("social", "nuansa", domain="in_domain"),
            row("other", "nuansa", domain="out_of_topic"),
            *pair(),
            challenge(9),
            challenge(3),
            challenge(1, "positive", "other"),
        ),
        references,
    )
    decisions = {
        "x": "negative",
        "y": "negative",
        "z": "positive",
        "social": "negative",
        "other": "negative",
        "a": "negative",
        "b": "neutral",
        "e9": "neutral",
        "e3": "negative",
    }
    scores = nuansa_scores(prepared, decisions)
    assert scores["pooled"] == {"support": 5, "accuracy": 2 / 5}
    assert scores["product_fpr"] == {"support": 2, "rate": 0.5}
    assert scores["deadpan"] == {
        "pairs": 1,
        "both_correct": 0,
        "sarcastic_recall": 1,
        "literal_recall": 0,
    }
    assert scores["ecomm_sarcasm"] == {
        "support": 2,
        "negative_recall": 0.5,
        "negative_fpr": None,
        "macro_f1": None,
    }
    for partial in (decisions | {"a": None}, decisions | {"extra": "positive"}, {}):
        with pytest.raises(ValueError):
            nuansa_scores(prepared, partial)


def test_partial_pool_and_no_product_negatives_at_risk(references):
    prepared = prepare(stage(row("x", "nuansa", "negative", domain="product")), references)
    scores = nuansa_scores(prepared, {"x": "negative"})
    assert scores["pooled"]["accuracy"] is None
    assert scores["product_fpr"] == {"support": 0, "rate": None}


def test_reconstruction_preserves_unexpected_label_even_after_exclusion(references):
    references["diagnostic"] = [Entry(id="prior", text="e1")]
    prepared = prepare(stage(challenge(0), challenge(1, "positive")), references)
    assert prepared.ecomm_counts == {"negative": 1, "positive": 1}
    assert prepared.ecomm_indices == (1, 0)
    with pytest.raises(ValueError):
        nuansa_scores(prepared, {"e0": "negative"})


def test_cap_before_overlap_no_refill_or_replica_claim(references):
    inventory = [challenge(i) for i in range(501)]
    selected = prepare(stage(*inventory), references)
    assert len(selected.ecomm_indices) == 500
    first = selected.ecomm_indices[0]
    references["smsa"] = [Entry(id="prior", text=f"e{first}")]
    screened = prepare(stage(*reversed(inventory)), references)
    assert screened.ecomm_indices == selected.ecomm_indices
    assert len(screened.datasets["ecomm_sarcasm"].examples) == 499
    match = prepare(stage(*inventory[:64]), references)
    assert match.matches_reported_ecomm_support
    assert match.datasets["ecomm_sarcasm"].manifest.name == "synthetic-ecomm_sarcasm-reconstruction"
