"""Private, blinded phenomenon review of a bounded sample of public test comments."""

import json
import unicodedata
from collections import Counter
from datetime import date
from hashlib import sha256
from pathlib import Path
from typing import Literal, Self, get_args

from pydantic import Field, PositiveInt, StrictInt, ValidationError, model_validator

from . import annotation as ann
from .artifacts import digest
from .datasets.overlap import connected_groups
from .datasets.screening import Fingerprint
from .fieldwork import record, unique
from .schemas import Contract, Dataset, Label, Name, Text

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
QUESTION_GUIDE = Path("docs/stages/04-question-review-id.md")
UNRESOLVED = {"uncertain", "indeterminate", "insufficient"}


class Budget(Contract):
    authorization: Text
    expires: date
    groups: PositiveInt


class Plan(Contract):
    assignment: ann.Assignment
    sources: dict[Source, Budget] = Field(min_length=1)


class QuestionBudget(Budget):
    question_mark_groups: StrictInt | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def check_quota(self) -> Self:
        if self.question_mark_groups is not None and self.question_mark_groups > self.groups:
            raise ValueError("Question mark quota exceeds group budget")
        return self


class QuestionPlan(Plan):
    sources: dict[Source, QuestionBudget] = Field(min_length=1)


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


class QuestionTags(Contract):
    sentiment: Label | Literal["indeterminate"]
    function: Literal["information_request", "complaint", "praise", "other", "uncertain"]
    form: Literal["genuine", "rhetorical", "absent", "uncertain"]
    context: Literal["sufficient", "insufficient"]
    features: dict[Feature, Literal["yes", "no", "uncertain"]] = Field(default_factory=dict)
    reason: Text

    @model_validator(mode="after")
    def check_tags(self) -> Self:
        if self.context == "insufficient" and self.sentiment != "indeterminate":
            raise ValueError("Insufficient context requires indeterminate sentiment")
        if "question" in self.features:
            raise ValueError("Use form instead of a question feature")
        return self

    def values(self) -> dict[str, str]:
        return {**self.model_dump(exclude={"features", "reason"}), **self.features}


class QuestionVotes(Contract):
    reviewer: Name
    packet_id: Fingerprint
    answers: dict[Name, QuestionTags]


class QuestionAdjudication(Contract):
    lock: Fingerprint
    adjudicator: Name
    decisions: dict[Name, QuestionTags]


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
        if isinstance(limit, QuestionBudget) and limit.question_mark_groups is not None:
            marked, unmarked = [], []
            for candidate in candidates:
                text = unicodedata.normalize("NFKC", candidate.text)
                bucket = marked if "?" in text else unmarked
                bucket.append(candidate)
            quota = limit.question_mark_groups
            if len(marked) < quota or len(unmarked) < limit.groups - quota:
                raise ValueError(f"Insufficient groups for question mark quota in {source}")
            items.extend(marked[:quota])
            items.extend(unmarked[: limit.groups - quota])
        else:
            items.extend(candidates[: limit.groups])
    return items


def _blank(questions=False):
    if questions:
        fields = dict.fromkeys(QuestionTags.model_fields)
        return {**fields, "features": {}, "reason": ""}
    return {"register": None, "features": dict.fromkeys(get_args(Feature)), "reason": ""}


def read_plan(folder: Path, *, questions: bool = False) -> Plan:
    plan = _read(folder, "plan", QuestionPlan if questions else Plan)
    assignment = plan.assignment
    if any(b.expires <= date.today() for b in plan.sources.values()):
        raise ValueError("Review permission expired")
    guide = QUESTION_GUIDE if questions else GUIDE
    if sha256(guide.read_bytes()).hexdigest() != assignment.guide_sha256:
        raise ValueError("Review guide fingerprint mismatch")
    if len({*assignment.reviewers, assignment.adjudicator}) != 3:
        raise ValueError("Require two independent reviewers and a separate adjudicator")
    for role in (*assignment.reviewers, assignment.adjudicator):
        languages = assignment.languages.get(role, ())
        if questions and "ind" not in languages:
            raise ValueError("Require Indonesian coverage for question review")
        if not questions and not {"ind", "eng"} <= set(languages):
            raise ValueError("Require Indonesian and English coverage for code-switching review")
    return plan


def review(
    folder: Path,
    step: str,
    plan: Plan,
    official: dict[str, Dataset],
    *,
    questions: bool = False,
    verify_only: bool = False,
) -> tuple[dict, dict]:
    if verify_only and step != "reviewed":
        raise ValueError("Only completed reviews can be verified")
    if questions != isinstance(plan, QuestionPlan):
        raise ValueError("Review mode differs from plan")
    if questions and step not in ("sample", "packets", "compare", "reviewed"):
        raise ValueError("Unknown question review step")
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
            "answers": {i["id"]: _blank(questions) for i in packet["items"]},
        }
    record(folder, "packets", files, create=step == "packets")
    if step == "packets":
        return {}, summary
    aligned = []
    for slot, role in zip("AB", assignment.reviewers, strict=True):
        votes = _read(folder, f"answers-{slot}", QuestionVotes if questions else Votes)
        ids = {i.id: digest([inventory, role, i.id]) for i in items}
        if (
            votes.reviewer != role
            or votes.packet_id != packets[role]["packet_id"]
            or votes.answers.keys() != set(ids.values())
        ):
            raise ValueError("Wrong reviewer, packet, or incomplete annotation coverage")
        aligned.append({key: votes.answers[blind] for key, blind in ids.items()})
    pairs, needed = {}, {}
    agreements, paired = Counter(), Counter()
    final = {}
    for item in items:
        a, b = (side[item.id] for side in aligned)
        x, y = a.values(), b.values()
        if questions and "code_switching" in x.keys() | y.keys():
            for role in (*assignment.reviewers, assignment.adjudicator):
                if "eng" not in assignment.languages[role]:
                    raise ValueError("Require English coverage to review code-switching")
        common = x.keys() & y.keys()
        paired.update(common)
        agreements.update(k for k in common if x[k] == y[k])
        pairs[item.id] = [a.model_dump(by_alias=True), b.model_dump(by_alias=True)]
        if x != y or not UNRESOLVED.isdisjoint(x.values()):
            needed[item.id] = {"text": item.text, "votes": pairs[item.id]}
        else:
            final[item.id] = x
    keys = sorted(paired) if questions else ("register", *get_args(Feature))
    summary["agreement_counts"] = {k: agreements[k] for k in keys}
    if questions:
        summary["paired_counts"] = {k: paired[k] for k in keys}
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
                "decisions": {k: _blank(questions) for k in needed},
            },
        },
        create=step == "compare",
    )
    if step == "compare":
        return {}, summary
    resolution = _read(folder, "resolution", QuestionAdjudication if questions else Adjudication)
    if (
        resolution.lock != lock
        or resolution.adjudicator != assignment.adjudicator
        or resolution.decisions.keys() != needed.keys()
    ):
        raise ValueError("Adjudicate the exact locked disagreements and uncertain answers")
    for key, tags in resolution.decisions.items():
        values = tags.values()
        left, right = (side[key].values() for side in aligned)
        if values.keys() != left.keys() | right.keys():
            raise ValueError("Adjudicate exactly the reviewed tags")
        if any(
            left[k] == right[k] and left[k] not in UNRESOLVED and values[k] != left[k]
            for k in left.keys() & right.keys()
        ):
            raise ValueError("Preserve agreed definite tags during adjudication")
        final[key] = values
    resolved = resolution.model_dump(by_alias=True)
    record(folder, "resolved", {"resolution": resolved, "tags": final}, create=not verify_only)
    if questions:
        summary["unresolved"] = sum(not UNRESOLVED.isdisjoint(v.values()) for v in final.values())
    else:
        summary["review_sha256"] = digest(resolved)
    return final, summary
