"""Private Stage 5 construction checks, downstream of locked sentiment decisions."""

from collections import Counter
from collections.abc import Iterator
from typing import Annotated, Literal, Self, get_args

from pydantic import Field, model_validator

from .artifacts import digest
from .datasets.audit import normalize
from .schemas import Contract, Label, Name, Text

Register = Literal["formal", "informal"]
Condition = Literal["explicit", "sarcastic", "implicit"]
Construction = Condition | Literal["praise"]
Exclusion = Literal[
    "context_required",
    "target_required",
    "indeterminate",
    "invalid_manipulation",
    "incomplete_family",
]
OpaqueID = Annotated[str, Field(pattern=r"^[a-f0-9]{16,64}$")]
Fingerprint = Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]
Check = Literal["yes", "no", "uncertain"]
Equivalence = Literal["target", "event", "outcome", "stance", "facts"]


class Scenario(Contract):
    id: Name
    group: Name
    author: Name
    context: Text
    target: Text
    event: Text
    facts: Text
    failure: Text
    stance: Literal["negative"]


class Comment(Contract):
    id: OpaqueID
    text: Text


class Draft(Comment):
    residual_differences: Text


class Pair(Contract):
    formal: Draft
    informal: Draft


class Family(Contract):
    scenario: Scenario
    attempt: int = Field(strict=True, ge=1)
    explicit: Pair
    sarcastic: Pair
    implicit: Pair

    def cells(self) -> Iterator[tuple[Condition, Register, Draft]]:
        for condition in get_args(Condition):
            for register in get_args(Register):
                yield condition, register, getattr(getattr(self, condition), register)

    @property
    def bundle_id(self) -> str:
        return digest(sorted(cell.id for _, _, cell in self.cells()))


class Item(Comment):
    group: Name
    author: Name


class Control(Item):
    intended_register: Register
    outcome: Text


class Inventory(Contract):
    revision: Name
    families: tuple[Family, ...] = Field(min_length=1)
    controls: tuple[Control, ...]

    @property
    def items(self) -> tuple[Item, ...]:
        complaints = (
            Item(id=cell.id, text=cell.text, group=f.scenario.group, author=f.scenario.author)
            for f in self.families
            for _, _, cell in f.cells()
        )
        controls = (
            Item(id=c.id, text=c.text, group=c.group, author=c.author) for c in self.controls
        )
        return (*complaints, *controls)

    @model_validator(mode="after")
    def unique(self) -> Self:
        if len({f.scenario.id for f in self.families}) != len(self.families):
            raise ValueError("Expected one family per scenario in this revision")
        if len({f.scenario.group for f in self.families}) != len(self.families):
            raise ValueError("Primary families must use independent connected groups")
        items = self.items
        if len({i.id for i in items}) != len(items) or len(
            {normalize(i.text) for i in items}
        ) != len(items):
            raise ValueError("Repeated diagnostic ID or wording")
        return self


class Bundle(Contract):
    id: Fingerprint
    items: tuple[Comment, ...]


class Packet(Contract):
    reviewer: Name
    packet_id: Fingerprint
    items: tuple[Comment | Bundle, ...]


class IndividualAnswer(Contract):
    id: OpaqueID
    natural: Check
    perceived_register: Register | Literal["uncertain"]
    sarcasm: Check
    surface_praise: Check
    stated_failure: Check
    evaluation: Literal["explicit", "implicit", "absent", "uncertain"]
    rationale: Text

    def _mismatches(self, condition: Construction, register: Register) -> Iterator[str]:
        if self.natural != "yes":
            yield "natural"
        if self.perceived_register != register:
            yield "register"
        if self.sarcasm != ("yes" if condition == "sarcastic" else "no"):
            yield "sarcasm"
        if self.evaluation in ("absent", "uncertain") or (
            condition in ("explicit", "implicit") and self.evaluation != condition
        ):
            yield "evaluation"
        if condition == "sarcastic" and self.stated_failure != "yes":
            yield "stated_failure"
        if condition in ("sarcastic", "praise") and self.surface_praise != "yes":
            yield "surface_praise"
        if condition == "implicit" and self.surface_praise != "no":
            yield "surface_praise"


class FamilyAnswer(Contract):
    id: Fingerprint
    checks: dict[Equivalence, Check]
    reasons: dict[Equivalence, Text]

    @model_validator(mode="after")
    def complete(self) -> Self:
        if self.checks.keys() != set(get_args(Equivalence)):
            raise ValueError("Missing equivalence check")
        if any(v != "yes" and k not in self.reasons for k, v in self.checks.items()):
            raise ValueError("Explain every failed or uncertain equivalence check")
        return self


class IndividualSubmission(Contract):
    reviewer: Name
    packet_id: Fingerprint
    responses: tuple[IndividualAnswer, ...]


class FamilySubmission(Contract):
    reviewer: Name
    packet_id: Fingerprint
    responses: tuple[FamilyAnswer, ...]


class Finding(Contract):
    id: OpaqueID
    reviewer: Name | None
    check: Name


class Result(Contract):
    revision: Name
    reason_by_id: dict[OpaqueID, Exclusion | None]
    findings: tuple[Finding, ...]
    summary: dict


def _align(packets, submissions, expected_type):
    expected = {p.reviewer: p for p in packets}
    if (
        len(submissions) != 2
        or not all(isinstance(s, expected_type) for s in submissions)
        or {s.reviewer for s in submissions} != expected.keys()
    ):
        raise ValueError("Expected both independent reviewers")
    answers = {}
    for submission in submissions:
        packet = expected[submission.reviewer]
        if submission.packet_id != packet.packet_id:
            raise ValueError("Wrong reviewer, packet, revision or prior lock")
        rows = {row.id: row for row in submission.responses}
        if len(rows) != len(submission.responses) or rows.keys() != {i.id for i in packet.items}:
            raise ValueError("Expected one answer per assigned ID")
        answers[submission.reviewer] = rows
    return answers


def _counts(reasons):
    counts = Counter(reasons)
    accepted = counts.pop(None, 0)
    rejected = counts.total()
    return {
        "reviewed": accepted + rejected,
        "accepted": accepted,
        "rejected": rejected,
        "by_reason": dict(counts),
    }


class ConstructionReview(Contract):
    """Coordinator only. Pass the verified sentiment lock, never draft judgments."""

    inventory: Inventory
    sentiment_sha256: Fingerprint
    dispositions: dict[OpaqueID, Label | None]
    sentiment_exclusions: dict[
        OpaqueID, Literal["context_required", "target_required", "indeterminate"]
    ] = Field(default_factory=dict)
    reviewers: tuple[Name, Name]
    adjudicator: Name

    @model_validator(mode="after")
    def ready(self) -> Self:
        items = self.inventory.items
        if self.dispositions.keys() != {i.id for i in items}:
            raise ValueError("Lock a sentiment disposition for every diagnostic item")
        if any(self.dispositions.get(k, "missing") is not None for k in self.sentiment_exclusions):
            raise ValueError("Unexpected sentiment exclusion")
        roles = {self.adjudicator, *self.reviewers}
        if len(roles) != 3 or roles.intersection(i.author for i in items):
            raise ValueError(
                "Assign two independent reviewers and a separate non-author adjudicator"
            )
        return self

    def individual_packets(self) -> tuple[Packet, ...]:
        lock = digest(self.model_dump())
        items = [Comment(id=i.id, text=i.text) for i in self.inventory.items]
        return tuple(
            Packet(
                reviewer=r,
                packet_id=digest(["individual", lock, r]),
                items=tuple(sorted(items, key=lambda i: digest([r, lock, i.id]))),
            )
            for r in self.reviewers
        )

    def family_packets(self, individuals: tuple[IndividualSubmission, ...]) -> tuple[Packet, ...]:
        _align(self.individual_packets(), individuals, IndividualSubmission)
        lock = digest({s.reviewer: s.model_dump() for s in individuals})
        packets = []
        for reviewer in self.reviewers:
            packet_id = digest(["family", lock, reviewer])
            bundles = []
            for family in self.inventory.families:
                items = [Comment(id=c.id, text=c.text) for _, _, c in family.cells()]
                items.sort(key=lambda i: digest([packet_id, i.id]))
                bundles.append(Bundle(id=family.bundle_id, items=tuple(items)))
            bundles.sort(key=lambda b: digest([packet_id, b.id]))
            packets.append(Packet(reviewer=reviewer, packet_id=packet_id, items=tuple(bundles)))
        return tuple(packets)

    def close(
        self,
        individuals: tuple[IndividualSubmission, ...],
        families: tuple[FamilySubmission, ...],
    ) -> Result:
        grouped = _align(self.family_packets(individuals), families, FamilySubmission)
        single = _align(self.individual_packets(), individuals, IndividualSubmission)
        findings = []
        reasons = {}

        def inspect(item: Comment, condition: Construction, register: Register):
            label = self.dispositions[item.id]
            expected = "positive" if condition == "praise" else "negative"
            failed = label != expected
            if failed:
                findings.append(Finding(id=item.id, reviewer=None, check="sentiment"))
            for reviewer, rows in single.items():
                for check in rows[item.id]._mismatches(condition, register):
                    findings.append(Finding(id=item.id, reviewer=reviewer, check=check))
                    failed = True
            if label is None:
                reasons[item.id] = self.sentiment_exclusions.get(item.id, "indeterminate")
            else:
                reasons[item.id] = "invalid_manipulation" if failed else None

        family_reasons = []
        for family in self.inventory.families:
            ids = []
            for condition, register, item in family.cells():
                inspect(item, condition, register)
                ids.append(item.id)
            for reviewer, rows in grouped.items():
                answer = rows[family.bundle_id]
                for check, value in answer.checks.items():
                    if value != "yes":
                        findings.append(Finding(id=answer.id, reviewer=reviewer, check=check))
                        for key in ids:
                            reasons[key] = reasons[key] or "invalid_manipulation"
            rejected = {reasons[k] for k in ids if reasons[k]}
            if rejected:
                for key in ids:
                    reasons[key] = reasons[key] or "incomplete_family"
            family_reasons.append(next((r for r in get_args(Exclusion) if r in rejected), None))
        for control in self.inventory.controls:
            inspect(control, "praise", control.intended_register)
        summary = {
            "families": {
                "proposed": len(self.inventory.families),
                "unique_scenarios": len(self.inventory.families),
                "revised": sum(f.attempt > 1 for f in self.inventory.families),
                **_counts(family_reasons),
            },
            "controls": {
                r: _counts(
                    reasons[c.id] for c in self.inventory.controls if c.intended_register == r
                )
                for r in get_args(Register)
            },
            "items": _counts(reasons.values()),
        }
        return Result(
            revision=self.inventory.revision,
            reason_by_id=reasons,
            findings=tuple(findings),
            summary=summary,
        )
