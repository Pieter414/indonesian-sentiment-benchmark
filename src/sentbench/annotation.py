"""Blinded benchmark packets and paired review, independent of the P05a trial inventory."""

import heapq
from collections import Counter, defaultdict
from typing import Literal

import numpy as np
from pydantic import Field, NonNegativeInt

from .artifacts import digest
from .sampling import DOMAINS, Fingerprint
from .schemas import LABELS, Contract, Label, Name, Text
from .trial import Judgment, Response, agreement


class Item(Contract):
    id: Name
    text: Text
    group: Name
    language: Name
    stratum: Name
    author: Name | None = None


class Assignment(Contract):
    guide_sha256: Fingerprint
    revision: Name
    seed: NonNegativeInt
    reviewers: tuple[Name, Name]
    adjudicator: Name
    languages: dict[Name, tuple[Name, ...]]


class Submission(Contract):
    reviewer: Name
    packet_id: Fingerprint
    active_ms: NonNegativeInt
    responses: list[Response]


def _order(items: list[Item], rng: np.random.Generator) -> list[str]:
    by_group = defaultdict(list)
    for row in sorted(items, key=lambda r: r.id):
        by_group[row.group].append(row.id)
    heap = []
    for group, ids in by_group.items():
        rng.shuffle(ids)
        heapq.heappush(heap, (-len(ids), rng.random(), group))
    order, last = [], None
    while heap:
        count, _, key = heapq.heappop(heap)
        order.append(by_group[key].pop())
        if last:
            heapq.heappush(heap, last)
        last = (count + 1, rng.random(), key) if count < -1 else None
    if last:
        raise ValueError("Too few unrelated items to separate connected texts")
    return order


def packets(items: list[Item], plan: Assignment) -> dict[str, dict]:
    roles = {*plan.reviewers, plan.adjudicator}
    if len(roles) != 3 or any(row.author in roles for row in items):
        raise ValueError("Require two independent reviewers and a separate adjudicator")
    languages = {row.language for row in items}
    if any(not languages.issubset(plan.languages.get(role, ())) for role in roles):
        raise ValueError("Reviewer language coverage missing")
    rows = {r.id: r for r in items}
    if not rows or len(rows) != len(items):
        raise ValueError("Require distinct nonempty inventory IDs")
    inventory = digest([rows[i].model_dump() for i in sorted(rows)])
    result = {}
    for index, reviewer in enumerate(plan.reviewers):
        rng = np.random.Generator(np.random.PCG64([plan.seed, index]))
        order = _order(items, rng)
        blinded = [{"id": digest([inventory, reviewer, i]), "text": rows[i].text} for i in order]
        packet = {"reviewer": reviewer, "guide_sha256": plan.guide_sha256, "items": blinded}
        packet["packet_id"] = digest([plan.revision, inventory, packet])
        result[reviewer] = packet
    return result


class Comparison(Contract):
    lock: Fingerprint
    summary: dict
    paired: dict[Name, tuple[Response, Response]]
    adjudicate: list[Name]


def compare(items: list[Item], plan: Assignment, submissions: list[Submission]) -> Comparison:
    expected = packets(items, plan)
    submitted = {s.reviewer: s for s in submissions}
    if len(submissions) != 2 or submitted.keys() != expected.keys():
        raise ValueError("Require both original submissions")
    inventory = digest([r.model_dump() for r in sorted(items, key=lambda r: r.id)])
    answers, reviewers = [], {}
    for role in plan.reviewers:
        submission = submitted[role]
        if submission.packet_id != expected[role]["packet_id"]:
            raise ValueError("Submission does not match the inventory, reviewer or guide")
        rows = {r.id: r for r in submission.responses}
        if len(rows) != len(items) or len(rows) != len(submission.responses):
            raise ValueError("Require exactly one decision per item")
        aligned = {}
        for item in items:
            response = rows.get(digest([inventory, role, item.id]))
            if response is None:
                raise ValueError("Submission contains an unexpected ID")
            response.check(item.text)
            aligned[item.id] = response
        answers.append(aligned)
        unresolved = sum(r.label == "indeterminate" for r in aligned.values())
        reviewers[role] = {
            "indeterminate": unresolved,
            "rate": unresolved / len(items),
            "active_ms": submission.active_ms,
        }
    a, b = answers
    paired = {k: (a[k], b[k]) for k in sorted(a)}
    pairs = list(paired.values())
    check = [
        k
        for k, (x, y) in paired.items()
        if x.label != y.label or x.explicitness != y.explicitness or x.flags or y.flags
    ]
    polar = [(x, y) for x, y in pairs if x.explicitness and y.explicitness]
    directions = {}
    for key, ordered in (("A_negative", pairs), ("B_negative", [(b, a) for a, b in pairs])):
        negatives = [x for x, y in ordered if (x.label, y.label) == ("negative", "neutral")]
        implicit = sum(x.explicitness == "implicit" for x in negatives)
        directions[key] = {
            "count": len(negatives),
            "rate": len(negatives) / len(items),
            "implicit": implicit,
            "implicit_rate": implicit / len(negatives) if negatives else None,
        }
    slices = defaultdict(list)
    for item in items:
        slices[f"stratum:{item.stratum}"].append(paired[item.id])
        slices[f"language:{item.language}"].append(paired[item.id])
    same = sum(x.explicitness == y.explicitness for x, y in polar)
    summary = dict(
        **agreement(pairs),
        reviewers=reviewers,
        directions=directions,
        explicitness={
            "paired": len(polar),
            "agreements": same,
            "rate": same / len(polar) if polar else None,
        },
        slices={k: agreement(rows) for k, rows in slices.items()},
    )
    lock = digest(
        [
            plan.model_dump(),
            inventory,
            [submitted[k].model_dump() for k in plan.reviewers],
        ]
    )
    return Comparison(lock=lock, summary=summary, paired=paired, adjudicate=check)


Issue = Literal[
    "unsupported_stance",
    "weak_rationale",
    "invented_fact",
    "missing_target",
    "keyword_only",
    "event_only",
    "neutral_plausible",
]


class Resolution(Contract):
    lock: Fingerprint
    adjudicator: Name
    active_ms: NonNegativeInt
    evidence: dict[Name, dict[Name, list[Issue]]]
    decisions: dict[Name, Judgment]


class Outcome(Contract):
    review_sha256: Fingerprint
    labels: dict[Name, Label | None]
    exclusions: dict[Name, str]
    final: dict[Name, Judgment]
    summary: dict


def resolve(items: list[Item], plan: Assignment, report: Comparison, review: Resolution) -> Outcome:
    if review.lock != report.lock or review.adjudicator != plan.adjudicator:
        raise ValueError("Wrong adjudication assignment or submission lock")
    if review.evidence.keys() != set(plan.reviewers):
        raise ValueError("Check implicit evidence for both reviewers")
    needed = set(report.adjudicate)
    issues = Counter()
    for index, role in enumerate(plan.reviewers):
        implicit = {
            k for k, pair in report.paired.items() if pair[index].explicitness == "implicit"
        }
        if review.evidence[role].keys() != implicit:
            raise ValueError("Inspect every implicit judgment, including agreements")
        for key, problems in review.evidence[role].items():
            if problems:
                needed.add(key)
                issues.update(set(problems))
    if review.decisions.keys() != needed:
        raise ValueError("Resolve precisely the flagged items and disagreements")
    labels, exclusions, final = {}, {}, {}
    flags = Counter()
    for item in items:
        key = item.id
        if key in needed:
            result = review.decisions[key]
            result.check(item.text, adjudicating=True)
        else:
            result = Judgment.model_validate(report.paired[key][0].model_dump(exclude={"id"}))
        final[key] = result
        flags.update(result.flags)
        reason = next(
            (f for f in ("context_required", "target_required") if f in result.flags), None
        )
        if reason or result.label == "indeterminate":
            exclusions[key] = reason or "indeterminate"
        labels[key] = None if key in exclusions else result.label
    n = len(items)
    unresolved = sum(r.label == "indeterminate" for r in final.values())
    return Outcome(
        review_sha256=digest(review.model_dump()),
        labels=labels,
        exclusions=exclusions,
        final=final,
        summary={
            "reviewed": n,
            "adjudicated": len(needed),
            "adjudication_rate": len(needed) / n,
            "unresolved": unresolved,
            "unresolved_rate": unresolved / n,
            "flags": dict(flags),
            "exclusions": dict(Counter(exclusions.values())),
            "active_ms": review.active_ms,
            "implicit_inspected": sum(map(len, review.evidence.values())),
            "issues": dict(issues),
        },
    )


class Support(Contract):
    min_groups_per_domain: int = Field(ge=2)
    min_class_rows: int = Field(ge=1)
    min_class_groups: int = Field(ge=1)


def natural_support(items: list[Item], outcome: Outcome, minima: Support) -> dict:
    if {i.id for i in items} != outcome.labels.keys() or len(items) != len(outcome.labels):
        raise ValueError("Incomplete disposition inventory")
    retained = [i for i in items if outcome.labels[i.id] is not None]

    def counts(rows):
        return {"rows": len(rows), "groups": len({i.group for i in rows})}

    domains = {d: counts([i for i in retained if i.stratum == d]) for d in DOMAINS}
    classes = {k: counts([i for i in retained if outcome.labels[i.id] == k]) for k in LABELS}
    supported = all(c["groups"] >= minima.min_groups_per_domain for c in domains.values()) and all(
        c["groups"] >= minima.min_class_groups and c["rows"] >= minima.min_class_rows
        for c in classes.values()
    )
    return {
        "retained": counts(retained),
        "domains": domains,
        "classes": classes,
        "supported": supported,
    }
