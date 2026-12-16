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
V1_POLICY = {
    "version": "public-v1",
    "normalization": "NFKC, casefold, collapse whitespace",
    "unicode": unicodedata.unidata_version,
    "near": f"character trigram set Jaccard >= {THRESHOLD}%, at least {MIN_LENGTH} characters",
    "priority": list(reversed(SPLITS)),
}
POLICY = {
    **V1_POLICY,
    "version": "public-v2",
    "quarantine": "Entire unresolved families and both components of pending pairs",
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
    unresolved: dict[str, str]


def audit_snapshot(corpus: Corpus, policy: dict) -> str:
    sources = metadata({r.source for r in corpus.rows})
    if policy == V1_POLICY and "smsa" in sources:
        sources["smsa"]["license"] = (
            "IndoNLU repo MIT; original corpus terms require separate confirmation"
        )
    if policy == V1_POLICY and "indolem" in sources:
        sources["indolem"].update(
            license="CC BY-SA 4.0 per SEACrowd; verify upstream terms",
            use="Binary evaluation only; one fold, not a five-fold result",
        )
    identity = [corpus.files, policy, sources]
    if policy == POLICY:
        for approval in (corpus.indolem, corpus.smsa):
            if approval:
                identity.append(approval.model_dump())
    return digest(identity)


def audit(corpus: Corpus, review: Decisions | None = None, *, policy: dict = POLICY) -> Audit:
    snapshot = audit_snapshot(corpus, policy)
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

    unresolved = {}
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
            unresolved[first.source_group] = reason

    official = [r.model_copy(update={"source_group": groups.root(r.example_id)}) for r in rows]
    boundaries = defaultdict(set)
    for row in official:
        boundaries[row.source_group].add(row.split)
    blocked = {groups.root(k): "pending_near" for k in pending}
    blocked.update(
        {groups.root(parallel[k][0].example_id): "unresolved_parallel" for k in unresolved}
    )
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
        unresolved,
    )


def verify_membership(corpus: Corpus, result: Audit) -> dict[str, int]:
    """Check the partition against original identities, family decisions and candidate endpoints."""
    official = {r.example_id: r for r in result.official}
    kept = {r.example_id: r for r in result.controlled}
    if (
        len(official) != len(result.official)
        or len(official) != len(corpus.rows)
        or official.keys() != {r.example_id for r in corpus.rows}
        or len(kept) != len(result.controlled)
        or kept.keys() & result.excluded.keys()
        or kept.keys() | result.excluded.keys() != official.keys()
        or any(row != official[key] for key, row in kept.items())
    ):
        raise ValueError("Official, retained and excluded IDs do not partition the input")

    families = {}
    retained_families = defaultdict(list)
    links = {}
    priority = {}
    for original in corpus.rows:
        row = official[original.example_id]
        group = row.source_group
        if original.model_copy(update={"source_group": group}) != row:
            raise ValueError("Official record differs from input")
        if row.source == "nusax":
            families[original.source_group] = group
            if row.example_id in kept:
                retained_families[original.source_group].append(row)
        for field, value in (
            ("source_group", original.source_group),
            ("thread_id", row.thread_id),
            ("pair_id", row.pair_id),
            ("text", normalize(row.text)),
        ):
            if value is not None and links.setdefault((field, value), group) != group:
                raise ValueError(f"Disconnected source relationship: {field}")
        priority[group] = max(priority.get(group, -1), SPLITS.index(row.split))

    if (
        len(families) != result.counts["parallel_families"]
        or len(result.unresolved) != result.counts["unresolved_parallel"]
        or not result.unresolved.keys() <= families.keys()
    ):
        raise ValueError("Incomplete NusaX family accounting")
    unresolved = {families[k] for k in result.unresolved}
    pending = set()
    accepted_texts = Components()
    decisions = result.review.decisions
    if (
        len(result.candidates) != len(decisions)
        or {p["key"] for p in result.candidates} != decisions.keys()
        or sum(d == "pending" for d in decisions.values()) != result.counts["pending"]
    ):
        raise ValueError("Incomplete candidate accounting")
    for pair in result.candidates:
        groups = {official[pair[k]].source_group for k in ("left", "right")}
        decision = decisions[pair["key"]]
        if decision == "pending":
            pending.update(groups)
        elif decision == "accept":
            if len(groups) != 1:
                raise ValueError("Disconnected accepted relationship")
            accepted_texts.join(*(normalize(official[pair[k]].text) for k in ("left", "right")))

    retained_groups = {r.source_group for r in kept.values()}
    quarantine = pending | unresolved
    if quarantine & retained_groups:
        raise ValueError("Quarantine violation: a blocked group reached a controlled split")
    source_labels = defaultdict(set)
    for row in official.values():
        if row.source == "smsa":
            source_labels[accepted_texts.root(normalize(row.text))].add(row.label)
    for family in retained_families.values():
        ind = [r for r in family if r.language == "ind"]
        if (
            len(ind) != 1
            or len(family) != len(corpus.languages)
            or {r.language for r in family} != corpus.languages
            or {r.label for r in family} != {ind[0].label}
            or source_labels[accepted_texts.root(normalize(ind[0].text))] != {ind[0].label}
        ):
            raise ValueError("Retained NusaX family lacks a consistent Indonesian source link")
    for key, row in official.items():
        group = row.source_group
        if group in unresolved:
            reason = "unresolved_parallel"
        elif group in pending:
            reason = "pending_near"
        elif SPLITS.index(row.split) != priority[group]:
            reason = "higher_priority_split"
        else:
            reason = None
        if result.excluded.get(key) != reason or (key in kept) != (reason is None):
            raise ValueError("Controlled membership violates quarantine or split priority")
    return {
        "official_groups": len(priority),
        "pending_groups": len(pending),
        "unresolved_groups": len(unresolved),
        "quarantined_groups": len(quarantine),
        "quarantined_rows": sum(r.source_group in quarantine for r in official.values()),
        "controlled_groups": len(retained_groups),
    }
