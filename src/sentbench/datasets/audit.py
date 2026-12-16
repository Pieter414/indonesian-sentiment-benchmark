"""Deterministic links and group-level exclusions for the public transfer protocol."""

import unicodedata
from collections import Counter, defaultdict
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Literal

from ..artifacts import digest
from ..schemas import Contract
from .public import SPLITS, Corpus, Record, metadata

THRESHOLD = 85
MIN_LENGTH = 12
POLICY = {
    "version": "public-v1",
    "normalization": "NFKC, casefold, collapse whitespace",
    "unicode": unicodedata.unidata_version,
    "near": f"character trigram set Jaccard >= {THRESHOLD}%, at least {MIN_LENGTH} characters",
    "priority": list(reversed(SPLITS)),
}


def normalize(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def trigrams(text: str) -> set[str]:
    return {text[i : i + 3] for i in range(len(text) - 2)}


def near_matches(texts: dict[str, str]) -> Iterator[tuple[str, str, float]]:
    """Exact threshold join: index rare prefixes, verify candidates on full sets."""
    grams = {key: trigrams(text) for key, text in texts.items() if len(text) >= MIN_LENGTH}
    frequency = Counter(g for values in grams.values() for g in values)
    postings = defaultdict(list)
    for key in sorted(grams, key=lambda k: (len(grams[k]), k)):
        values = grams[key]
        minimum = (len(values) * THRESHOLD + 99) // 100
        # A qualifying pair cannot have disjoint prefixes in this common ordering.
        prefix = sorted(values, key=lambda g: (frequency[g], g))[: len(values) - minimum + 1]
        candidates = {
            prior for g in prefix for prior in postings[g] if len(grams[prior]) >= minimum
        }
        for prior in sorted(candidates):
            intersection = len(values & grams[prior])
            union = len(values) + len(grams[prior]) - intersection
            if 100 * intersection >= THRESHOLD * union:
                yield prior, key, intersection / union
        for g in prefix:
            postings[g].append(key)


class Components:
    def __init__(self):
        self.parents = {}

    def root(self, key: str) -> str:
        self.parents.setdefault(key, key)
        while key != self.parents[key]:
            self.parents[key] = self.parents[self.parents[key]]
            key = self.parents[key]
        return key

    def join(self, a: str, b: str) -> None:
        left, right = sorted((self.root(a), self.root(b)))
        self.parents[right] = left


class Decisions(Contract):
    snapshot: str
    decisions: dict[str, Literal["accept", "reject", "pending"]]


@dataclass
class Audit:
    official: list[Record]
    controlled: list[Record]
    excluded: dict[str, str]
    counts: dict[str, int]
    candidates: list[dict]
    review: Decisions
    linkage: dict
    unmatched: dict[str, list[Record]]


def audit(corpus: Corpus, review: Decisions | None = None) -> Audit:
    snapshot = digest([corpus.files, POLICY, metadata({r.source for r in corpus.rows})])
    if review and review.snapshot != snapshot:
        raise ValueError("Review belongs to different inputs or audit policy")
    rows = sorted(corpus.rows, key=lambda row: row.example_id)
    if len({r.example_id for r in rows}) != len(rows):
        raise ValueError("Duplicate public example IDs")
    groups = Components()
    text_links = Components()
    parallel = defaultdict(list)
    pairs = defaultdict(list)
    fields = {}
    texts = {}
    representatives = {}
    exact = set()
    for row in rows:
        key = row.example_id
        for field in ("source_group", "thread_id", "pair_id"):
            value = getattr(row, field)
            if value:
                groups.join(key, fields.setdefault((field, value), key))
        if row.source == "nusax":
            parallel[row.source_group].append(row)
        if row.pair_id:
            pairs[row.pair_id].append(row)
        exact.add(row.text)
        normalized = normalize(row.text)
        representative = representatives.setdefault(normalized, key)
        texts[representative] = normalized
        groups.join(key, representative)
        text_links.join(key, representative)

    if any(len(pair) != 2 or len({r.split for r in pair}) != 1 for pair in pairs.values()):
        raise ValueError("Expected two members in the same original split per pair")

    candidates = []
    selected = {}
    pending = set()
    for a, b, score in near_matches(texts):
        identifier = digest([a, b])
        decision = review.decisions.get(identifier) if review else "pending"
        if not decision:
            raise ValueError("Missing candidate in review")
        selected[identifier] = decision
        candidates.append({"key": identifier, "left": a, "right": b, "jaccard": score})
        if decision == "accept":
            groups.join(a, b)
            text_links.join(a, b)
        elif decision == "pending":
            pending.update((a, b))
    if review and review.decisions.keys() != selected.keys():
        raise ValueError("Unexpected candidate in review")

    # A matching foreign translation or shared thread alone is not an Indonesian source link.
    smsa = defaultdict(list)
    for row in rows:
        if row.source == "smsa":
            smsa[text_links.root(row.example_id)].append(row)
    pending_to_smsa = set()
    for pair in candidates:
        if selected[pair["key"]] == "pending":
            left, right = text_links.root(pair["left"]), text_links.root(pair["right"])
            if left in smsa:
                pending_to_smsa.add(right)
            if right in smsa:
                pending_to_smsa.add(left)

    unresolved = set()
    outcomes = defaultdict(Counter)
    unmatched = {}
    transfer_groups = set()
    for family in parallel.values():
        first = family[0]
        ind = [r for r in family if r.language == "ind"]
        if len(ind) != 1:
            reason = "missing_or_duplicate_indonesian"
        elif (
            len(family) != len(corpus.languages) or {r.language for r in family} != corpus.languages
        ):
            reason = "incomplete_languages"
        elif len({r.label for r in family}) != 1:
            reason = "family_label_conflict"
        else:
            root = text_links.root(ind[0].example_id)
            matches = smsa.get(root, [])
            if not matches:
                reason = "pending_smsa_candidate" if root in pending_to_smsa else "no_smsa_match"
            elif {r.label for r in matches} != {ind[0].label}:
                reason = "smsa_label_conflict"
            else:
                reason = "resolved"
                if first.split == "test" and any(
                    r.split in ("train", "validation") for r in matches
                ):
                    transfer_groups.add(groups.root(first.example_id))
        outcomes[first.split][reason] += 1
        if reason == "no_smsa_match":
            unmatched[first.source_group] = family
        if reason != "resolved":
            unresolved.add(first.example_id)

    official = [r.model_copy(update={"source_group": groups.root(r.example_id)}) for r in rows]
    boundaries = defaultdict(set)
    for row in official:
        boundaries[row.source_group].add(row.split)
    blocked = {groups.root(k): "pending_near" for k in pending}
    blocked.update({groups.root(k): "unresolved_parallel" for k in unresolved})
    keep = {g: max(splits, key=SPLITS.index) for g, splits in boundaries.items()}
    controlled = []
    excluded = {}
    for row in official:
        if row.source_group in blocked:
            excluded[row.example_id] = blocked[row.source_group]
        elif row.split != keep[row.source_group]:
            excluded[row.example_id] = "higher_priority_split"
        else:
            controlled.append(row)
    seen = {}
    for row in controlled:
        for field in ("source_group", "thread_id", "pair_id"):
            value = getattr(row, field)
            if value and seen.setdefault((field, value), row.split) != row.split:
                raise ValueError(f"Controlled boundary violation: {field}")
    counts = {
        "exact_repeats": len(rows) - len(exact),
        "normalized_only": len(exact) - len(texts),
        "near_candidates": len(candidates),
        **{key: list(selected.values()).count(key) for key in ("pending", "accept", "reject")},
        "parallel_families": len(parallel),
        "unresolved_parallel": len(unresolved),
        "official_cross_split": sum(len(v) > 1 for v in boundaries.values()),
        "controlled_cross_split": 0,
    }
    return Audit(
        official,
        controlled,
        excluded,
        counts,
        candidates,
        Decisions(snapshot=snapshot, decisions=selected),
        {
            "nusax_families_by_split": dict(outcomes),
            "smsa_train_or_validation_to_nusax_test_groups": len(transfer_groups),
        },
        unmatched,
    )
