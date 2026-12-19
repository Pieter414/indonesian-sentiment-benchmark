"""Private, blinded phenomenon review of a bounded sample of public test comments."""

import json
from collections import Counter
from datetime import date
from hashlib import sha256
from pathlib import Path
from typing import Literal, get_args

from pydantic import Field, PositiveInt, ValidationError

from . import annotation as ann
from .artifacts import digest
from .datasets.overlap import connected_groups
from .datasets.screening import Fingerprint
from .fieldwork import record, unique
from .schemas import Contract, Dataset, Name, Text

Source = Literal["smsa", "nusax", "indolem", "prdect_id"]
Feature = Literal[
    "slang",
    "code_switching",
    "question",
    "contrast",
    "sarcasm",
    "implicit_complaint",
    "misleading_praise",
]
GUIDE = Path("docs/stages/04-layer-review-id.md")


class Budget(Contract):
    authorization: Text
    expires: date
    groups: PositiveInt


class Plan(Contract):
    assignment: ann.Assignment
    sources: dict[Source, Budget] = Field(min_length=1)


class Clearance(Contract):
    sample_sha256: Fingerprint
    coordinator: Name
    decisions: dict[Name, Literal["safe", "exclude"]]


class Tags(Contract):
    style: Literal["formal", "informal", "uncertain"] = Field(alias="register")
    features: dict[Feature, Literal["yes", "no", "uncertain"]]
    reason: Text

    def values(self) -> dict[str, str]:
        if self.features.keys() != set(get_args(Feature)):
            raise ValueError("Assess every phenomenon for every comment")
        return {"register": self.style, **self.features}


class Votes(Contract):
    reviewer: Name
    packet_id: Fingerprint
    answers: dict[Name, Tags]


class Adjudication(Contract):
    lock: Fingerprint
    adjudicator: Name
    decisions: dict[Name, Tags]


def _read(folder, key, schema):
    path = folder / f"{key}.json"
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Missing regular private file: {key}.json")
    try:
        return schema.model_validate(json.loads(path.read_bytes(), object_pairs_hook=unique))
    except (ValidationError, UnicodeError, json.JSONDecodeError):
        raise ValueError(f"Invalid private {key}.json") from None


def item_id(source, row):
    return digest([source, row.example_id, row.text])


def _sample(plan: Plan, official: dict[str, Dataset]) -> list[ann.Item]:
    items = []
    for source, limit in sorted(plan.sources.items()):
        dataset = official[source]
        candidates = []
        for group in connected_groups(dataset.examples):
            choices = [r for r in group if r.language == "ind"]
            if not choices:
                continue
            row = min(choices, key=lambda r: digest([plan.assignment.seed, source, r.example_id]))
            candidates.append(
                ann.Item(
                    id=item_id(source, row),
                    text=row.text,
                    group=digest(sorted({r.source_group for r in group})),
                    language="ind",
                    stratum=source,
                )
            )
        if len(candidates) < limit.groups:
            raise ValueError(f"Requested more groups than available in {source}")
        candidates.sort(key=lambda c: digest([plan.assignment.seed, source, c.group]))
        items.extend(candidates[: limit.groups])
    return items


def _blank():
    return {"register": None, "features": dict.fromkeys(get_args(Feature)), "reason": ""}


def read_plan(folder: Path) -> Plan:
    plan = _read(folder, "plan", Plan)
    assignment = plan.assignment
    if any(b.expires <= date.today() for b in plan.sources.values()):
        raise ValueError("Review permission expired")
    if sha256(GUIDE.read_bytes()).hexdigest() != assignment.guide_sha256:
        raise ValueError("Review guide fingerprint mismatch")
    if len({*assignment.reviewers, assignment.adjudicator}) != 3:
        raise ValueError("Require two independent reviewers and a separate adjudicator")
    for role in (*assignment.reviewers, assignment.adjudicator):
        if not {"ind", "eng"} <= set(assignment.languages.get(role, ())):
            raise ValueError("Require Indonesian and English coverage for code-switching review")
    return plan


def review(folder: Path, step: str, plan: Plan, official: dict[str, Dataset]) -> tuple[dict, dict]:
    assignment = plan.assignment
    sample = _sample(plan, official)
    inputs = {k: digest(official[k].model_dump()) for k in plan.sources}
    raw = [i.model_dump() for i in sample]
    snapshot = digest([plan.model_dump(mode="json"), inputs, raw])
    record(
        folder,
        "sample",
        {
            "items": raw,
            "worksheet": {
                "sample_sha256": snapshot,
                "coordinator": None,
                "decisions": dict.fromkeys(i.id for i in sample),
            },
        },
        create=step == "sample",
    )
    summary = {"sampled": len(sample)}
    if step == "sample":
        return {}, summary
    clearance = _read(folder, "clearance", Clearance)
    if clearance.sample_sha256 != snapshot or clearance.decisions.keys() != {i.id for i in sample}:
        raise ValueError("Require privacy decisions for the exact review sample")
    items = [i for i in sample if clearance.decisions[i.id] == "safe"]
    summary["reviewable"] = len(items)
    packets = ann.packets(items, assignment)
    inventory = digest([r.model_dump() for r in sorted(items, key=lambda r: r.id)])
    files = {"clearance": clearance.model_dump()}
    for slot, role in zip("AB", assignment.reviewers, strict=True):
        packet = packets[role]
        files[f"packet-{slot}"] = packet
        files[f"worksheet-{slot}"] = {
            "reviewer": role,
            "packet_id": packet["packet_id"],
            "answers": {i["id"]: _blank() for i in packet["items"]},
        }
    record(folder, "packets", files, create=step == "packets")
    if step == "packets":
        return {}, summary
    aligned = []
    for slot, role in zip("AB", assignment.reviewers, strict=True):
        votes = _read(folder, f"answers-{slot}", Votes)
        ids = {i.id: digest([inventory, role, i.id]) for i in items}
        if (
            votes.reviewer != role
            or votes.packet_id != packets[role]["packet_id"]
            or votes.answers.keys() != set(ids.values())
        ):
            raise ValueError("Wrong reviewer, packet, or incomplete annotation coverage")
        aligned.append({key: votes.answers[blind] for key, blind in ids.items()})
    pairs, needed = {}, {}
    agreements = Counter()
    final = {}
    for item in items:
        a, b = (side[item.id] for side in aligned)
        x, y = a.values(), b.values()
        agreements.update(k for k in x if x[k] == y[k])
        pairs[item.id] = [a.model_dump(by_alias=True), b.model_dump(by_alias=True)]
        if x != y or "uncertain" in x.values():
            needed[item.id] = {"text": item.text, "votes": pairs[item.id]}
        else:
            final[item.id] = x
    summary["agreement_counts"] = {k: agreements[k] for k in ("register", *get_args(Feature))}
    summary["adjudication_required"] = len(needed)
    lock = digest([snapshot, clearance.model_dump(), pairs])
    record(
        folder,
        "compare",
        {
            "disputed": needed,
            "summary": summary,
            "worksheet": {
                "lock": lock,
                "adjudicator": assignment.adjudicator,
                "decisions": {k: _blank() for k in needed},
            },
        },
        create=step == "compare",
    )
    if step == "compare":
        return {}, summary
    resolution = _read(folder, "resolution", Adjudication)
    if (
        resolution.lock != lock
        or resolution.adjudicator != assignment.adjudicator
        or resolution.decisions.keys() != needed.keys()
    ):
        raise ValueError("Adjudicate the exact locked disagreements and uncertain answers")
    for key, tags in resolution.decisions.items():
        values = tags.values()
        left, right = (side[key].values() for side in aligned)
        if any(left[k] == right[k] != "uncertain" and values[k] != left[k] for k in values):
            raise ValueError("Preserve agreed definite tags during adjudication")
        final[key] = values
    resolved = resolution.model_dump(by_alias=True)
    record(folder, "resolved", {"resolution": resolved, "tags": final}, create=True)
    summary["review_sha256"] = digest(resolved)
    return final, summary
