"""Private, label-blind natural comment preparation and bounded pre-inventory draws."""

import re
from collections import Counter
from datetime import date
from typing import Literal, get_args

import numpy as np
from pydantic import NonNegativeInt, PositiveInt

from .artifacts import digest
from .datasets.public import SOURCES
from .datasets.screening import Entry, Fingerprint, ReferencePlan, Screen
from .schemas import Contract, Name, Text

Domain = Literal["delivery", "buyer", "app", "product", "social"]
DOMAINS = get_args(Domain)
Withdrawal = Literal[
    "permission",
    "provenance",
    "privacy",
    "trial_related",
    "overlap",
    "task_mismatch",
    "language_support",
]


class Clearance(Contract):
    origin: Text
    authorization: Text
    reannotation: Text
    storage_and_evaluation: Text
    reporting_and_redistribution: Text
    institutional_review: Text
    deletion: Text
    retention_until: date
    task: Text
    frame_and_linkage: Text
    independence_and_exposure: Text
    privacy: Text
    input_sha256: Fingerprint


class SourceReview(Contract):
    source: Name
    revision: Text
    reviewer: Name
    reviewed: date
    review_due: date
    disposition: Literal["pending", "ineligible", "supplementary", "eligible"]
    notes: Text
    evidence: Clearance | None = None

    def require_access(self, today: date) -> None:
        if (
            self.disposition != "eligible"
            or self.evidence is None
            or self.source.casefold() in SOURCES
            or not self.reviewed <= today < min(self.review_due, self.evidence.retention_until)
        ):
            raise ValueError("Source missing clearance or due for renewed review")


class Mask(Contract):
    start: NonNegativeInt
    end: PositiveInt
    kind: Literal["person", "account", "contact", "address", "order", "url", "other"]


CONTACT = re.compile(r"@[\w.]|(?:https?://|www\.)|(?:\d[ .()+-]*){7}", re.IGNORECASE)


def redact(text: str, masks: list[Mask]) -> str:
    """Apply human-specified Unicode character offsets without rewriting surrounding cues."""
    out, cursor = [], 0
    for mask in masks:
        if not cursor <= mask.start < mask.end <= len(text):
            raise ValueError("Invalid or overlapping privacy spans")
        out.extend((text[cursor : mask.start], f"[{mask.kind}]"))
        cursor = mask.end
    out.append(text[cursor:])
    safe = "".join(out)
    if CONTACT.search(safe) or not re.sub(r"\[\w+\]", "", safe).strip():
        raise ValueError("Manual privacy review required")
    return safe


class Comment(Contract):
    id: Name
    text: Text
    links: tuple[Name, ...]
    language: Name
    platform: Name
    window: Text
    category: Name | None = None
    domains: tuple[Domain, ...]


class PrivacyReview(Contract):
    reviewer: Name
    original_sha256: Fingerprint
    masks: list[Mask]
    disposition: Literal["safe", "privacy", "task_mismatch", "language_support"]
    approved_text_sha256: Fingerprint | None = None


class Candidate(Entry):
    source: Name
    domain: Domain
    language: Name
    platform: Name


class Frame(Contract):
    reference_mode: Literal["synthetic", "frozen01"]
    fingerprint: Fingerprint
    rows: list[Candidate]
    audit: Screen
    removed: dict[Name, str]
    duplicate_exports: int
    counts: dict[str, dict[str, int]]


class Preparation(ReferencePlan):
    policy_revision: Name
    privacy: dict[Name, PrivacyReview]
    holdout: set[Name]


def prepare_frame(
    register: list[SourceReview], exports: dict[str, list[Comment]], prep: Preparation, today: date
) -> Frame:
    if (
        not register
        or len(register) != len(exports)
        or {r.source for r in register} != exports.keys()
    ):
        raise ValueError("Expected one review per source export")
    seen, removed, rows = {}, {}, []
    duplicates = 0
    counts = {}
    for review in sorted(register, key=lambda r: r.source):
        review.require_access(today)
        items = exports[review.source]
        if not items or digest([c.model_dump() for c in items]) != review.evidence.input_sha256:
            raise ValueError("Source fingerprint mismatch")
        for c in items:
            record = (review.source, c)
            if c.id in seen:
                if seen[c.id] != record:
                    raise ValueError("Conflicting exports for the same ID")
                duplicates += 1
                continue
            seen[c.id] = record
            check = prep.privacy.get(c.id)
            if not check or check.original_sha256 != digest(c.text):
                raise ValueError("Missing or stale privacy review")
            domain = min(c.domains, key=DOMAINS.index, default=None)
            bucket = counts.setdefault(f"{review.source}:{domain or 'outside'}", Counter())
            bucket["unique"] += 1
            if check.disposition != "safe":
                removed[c.id] = check.disposition
                bucket[check.disposition] += 1
                continue
            if domain is None:
                raise ValueError("Assign a documented domain before sampling")
            text = redact(c.text, check.masks)
            if digest(text) != check.approved_text_sha256:
                raise ValueError("Review the exact masked text before sampling")
            rows.append(
                Candidate(
                    id=c.id,
                    text=text,
                    links=c.links,
                    source=review.source,
                    domain=domain,
                    language=c.language,
                    platform=c.platform,
                )
            )
    if prep.privacy.keys() != seen.keys():
        raise ValueError("Unexpected privacy decisions")
    rows.sort(key=lambda c: c.id)
    entries = []
    for c in rows:
        original = seen[c.id][1].text
        links = c.links
        if c.text != original:
            links = (*links, f"masked-{c.id}")
            entries.append(Entry(id=f"original-{c.id}", text=original, links=links))
        entries.append(Entry(id=c.id, text=c.text, links=links))
    audit = prep.check(entries)
    if not prep.holdout <= audit.groups.keys():
        raise ValueError("Unknown holdout ID")
    reserved = {audit.groups[i] for i in prep.holdout}
    removed.update({r.id: audit.excluded[r.id] for r in rows if r.id in audit.excluded})
    eligible = []
    for c in rows:
        if audit.groups[c.id] in reserved:
            removed.setdefault(c.id, "holdout")
        counts[f"{c.source}:{c.domain}"][removed.get(c.id, "eligible")] += 1
        if c.id not in removed:
            eligible.append(c)
    fingerprint = digest(
        [
            [r.model_dump(mode="json") for r in sorted(register, key=lambda r: r.source)],
            prep.policy_revision,
            prep.model_dump(include={"verification"}),
            {k: v.model_dump() for k, v in prep.privacy.items()},
            audit.model_dump(),
            prep.decisions,
            sorted(prep.holdout),
            removed,
        ]
    )
    return Frame(
        reference_mode="synthetic" if prep.verification == "synthetic" else "frozen01",
        fingerprint=fingerprint,
        rows=eligible,
        audit=audit,
        removed=removed,
        duplicate_exports=duplicates,
        counts=counts,
    )


class Budget(Contract):
    submit: PositiveInt
    reserve: NonNegativeInt


class Allocation(Contract):
    frame: Fingerprint
    seed: NonNegativeInt
    numpy_version: Text
    budgets: dict[Domain, Budget]


class Draw(Contract):
    frame: Fingerprint
    initial: dict[Domain, list[str]]
    reserve: dict[Domain, list[str]]
    selected: list[str]
    withdrawals: dict[Name, Withdrawal]
    replacements: list[dict]
    skipped: list[str]
    shortfall: dict[Domain, int]


def draw(frame: Frame, plan: Allocation, withdrawn: dict[str, Withdrawal]) -> Draw:
    if plan.frame != frame.fingerprint or plan.numpy_version != np.__version__:
        raise ValueError("Frame or random generator version changed")
    if set(DOMAINS) != plan.budgets.keys():
        raise ValueError("Plan budgets for all five domains")
    if not withdrawn.keys() <= {r.id for r in frame.rows}:
        raise ValueError("Unknown withdrawal")
    groups = frame.audit.groups
    blocked = {}
    for key, reason in withdrawn.items():
        group = groups[key]
        blocked[group] = min(reason, blocked.get(group, reason), key=get_args(Withdrawal).index)
    rng = np.random.Generator(np.random.PCG64(plan.seed))
    selected, skipped, replacements = [], [], []
    initial, reserve, shortfall, losses = {}, {}, {}, {}
    for domain in DOMAINS:
        ids = sorted(r.id for r in frame.rows if r.domain == domain)
        budget = plan.budgets[domain]
        order = [ids[i] for i in rng.permutation(len(ids))[: budget.submit + budget.reserve]]
        initial[domain], reserve[domain] = order[: budget.submit], order[budget.submit :]
        extra = iter(enumerate(reserve[domain], budget.submit + 1))
        before = len(selected)
        for rank, key in enumerate(initial[domain], 1):
            reason = blocked.get(groups[key])
            if not reason:
                selected.append(key)
                continue
            losses[key] = reason
            replacement = None
            for replacement_rank, candidate in extra:
                if groups[candidate] in blocked:
                    skipped.append(candidate)
                    continue
                selected.append(candidate)
                replacement = replacement_rank
                break
            replacements.append(
                {"domain": domain, "rank": rank, "reason": reason, "replacement_rank": replacement}
            )
        shortfall[domain] = budget.submit - (len(selected) - before)
    return Draw(
        frame=frame.fingerprint,
        initial=initial,
        reserve=reserve,
        selected=selected,
        withdrawals=losses,
        skipped=skipped,
        replacements=replacements,
        shortfall=shortfall,
    )
