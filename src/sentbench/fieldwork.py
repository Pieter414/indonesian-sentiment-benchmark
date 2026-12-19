"""Coordinator-only files. Recompute and check predecessor records at each step."""

import json
import os
from collections import Counter
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Literal, get_args

from pydantic import Field, TypeAdapter, ValidationError

from . import annotation as ann
from . import diagnostic as diag
from . import sampling as sam
from .artifacts import digest, write_json
from .datasets.screening import Entry, ReferencePlan
from .schemas import LABELS, Contract, Name, Text

Step = Literal[
    "register",
    "screen",
    "frame",
    "draw",
    "packets",
    "compare",
    "resolve",
    "individual",
    "families",
    "close",
]
Collection = Literal["natural", "diagnostic"]


class Design(Contract):
    guide_decision: Text
    sampling_decision: Text
    allocation: sam.Allocation
    support: ann.Support
    assignment: ann.Assignment


class DiagnosticDesign(Contract):
    authorization: Text
    guide_decision: Text
    sampling_decision: Text
    assignment: ann.Assignment
    min_families: int = Field(ge=2)
    max_attempt: int = Field(ge=1)
    review_due: date


class DiagnosticFrame(ReferencePlan):
    inventory: diag.Inventory


class Approval(Contract):
    inventory_sha256: sam.Fingerprint
    coordinator: Name
    revision: Name
    date: date


INPUTS = {
    "register": list[sam.SourceReview],
    "exports": dict[Name, list[sam.Comment]],
    "preparation": sam.Preparation,
    "design": Design,
    "withdrawn": dict[Name, sam.Withdrawal],
    "approval": Approval,
    "submission-A": ann.Submission,
    "submission-B": ann.Submission,
    "resolution": ann.Resolution,
    "diagnostic-design": DiagnosticDesign,
    "drafts": DiagnosticFrame,
    "individual-A": diag.IndividualSubmission,
    "individual-B": diag.IndividualSubmission,
    "family-A": diag.FamilySubmission,
    "family-B": diag.FamilySubmission,
}


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return result


def read(folder: Path, key: str):
    path = folder / f"{key}.json"
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Missing regular private file: {key}.json")
    try:
        return TypeAdapter(INPUTS[key]).validate_python(
            json.loads(path.read_bytes(), object_pairs_hook=unique)
        )
    except (ValidationError, UnicodeError, json.JSONDecodeError):
        raise ValueError(f"Invalid private {key}.json; check the input schema") from None


def record(folder: Path, name: str, artifacts: dict, *, create: bool) -> None:
    target = folder / name
    if target.is_symlink():
        raise ValueError("Unexpected private directory link")
    if target.exists():
        for key, value in artifacts.items():
            path = target / f"{key}.json"
            if (
                path.is_symlink()
                or not path.is_file()
                or digest(json.loads(path.read_bytes(), object_pairs_hook=unique)) != digest(value)
            ):
                raise ValueError(f"Changed {name} record; stop and review the amendment")
        return
    if not create:
        raise ValueError(f"Run {name} and review its outputs first")
    with TemporaryDirectory(dir=folder) as tmp:
        for key, value in artifacts.items():
            write_json(Path(tmp) / f"{key}.json", value)
        os.rename(tmp, target)


def run(name: str, step: Step, collection: Collection = "natural") -> dict:
    key = TypeAdapter(Name).validate_python(name)
    folder = Path("private/stage5") / key
    if key == "data" or any(p.is_symlink() for p in (folder.parent.parent, folder.parent, folder)):
        raise ValueError("Use a private Stage 5 run without symlinks")
    today = date.today()
    if collection == "diagnostic":
        return diagnostic(folder, step, today)
    if step in ("individual", "families", "close"):
        raise ValueError("Construction review requires a diagnostic collection")
    register = read(folder, "register")
    if not register or len({r.source for r in register}) != len(register):
        raise ValueError("Require one current review per source")
    for source in register:
        source.require_access(today)
    if step == "register":
        return {"current_reviews": len(register)}
    frame = sam.prepare_frame(register, read(folder, "exports"), read(folder, "preparation"), today)
    if step == "screen":
        record(folder, "screen", {"audit": frame.audit.model_dump()}, create=True)
        return {"pending": len(frame.audit.pending)}
    record(folder, "frame", {"audit": frame.model_dump(mode="json")}, create=step == "frame")
    if step == "frame":
        return {
            "eligible": len(frame.rows),
            "pending": len(frame.audit.pending),
            "duplicates": frame.duplicate_exports,
            "removed": len(frame.removed),
        }
    design = read(folder, "design")
    selection = sam.draw(frame, design.allocation, {})
    record(
        folder,
        "draw",
        {
            "selection": selection.model_dump(),
            "design_sha256": digest(design.model_dump(mode="json")),
        },
        create=step == "draw",
    )
    if step == "draw":
        return {"selected": len(selection.selected), "shortfall": selection.shortfall}
    withdrawn = read(folder, "withdrawn")
    selection = sam.draw(frame, design.allocation, withdrawn)
    record(
        folder,
        "replacement",
        {"selection": selection.model_dump(), "withdrawn": withdrawn},
        create=step == "packets",
    )
    if any(selection.shortfall.values()):
        raise ValueError("Review the shortfall before preparing an inventory")
    selected = set(selection.selected)
    items = [
        ann.Item(
            id=c.id,
            text=c.text,
            group=frame.audit.groups[c.id],
            language=c.language,
            stratum=c.domain,
        )
        for c in frame.rows
        if c.id in selected
    ]
    result = review(folder, step, items, design.assignment, digest(selection.model_dump()), today)
    if isinstance(result, dict):
        return result
    support = ann.natural_support(items, result, design.support)
    support["reference_mode"] = frame.reference_mode
    support["flow"] = reconcile(frame, selection, result)
    record(folder, "support", {"natural": support}, create=step == "resolve")
    return {"retained": support["retained"], "supported": support["supported"]}


def reconcile(frame: sam.Frame, selection: sam.Draw, result: ann.Outcome) -> dict:
    counts = {k: Counter(v) for k, v in frame.counts.items()}
    groups = {r.id: counts[f"{r.source}:{r.domain}"] for r in frame.rows}
    initial = {i for ids in selection.initial.values() for i in ids}
    for key in initial:
        groups[key]["initial"] += 1
    for key in selection.withdrawals:
        groups[key]["withdrawn"] += 1
    for key in selection.skipped:
        groups[key]["reserve_skipped"] += 1
    for key in selection.selected:
        bucket = groups[key]
        bucket["submitted"] += 1
        if key not in initial:
            bucket["reserve_used"] += 1
        if key in result.exclusions:
            bucket["excluded_after_review"] += 1
        else:
            bucket[result.labels[key]] += 1
    for bucket in counts.values():
        if bucket["initial"] + bucket["reserve_used"] - bucket["withdrawn"] != bucket[
            "submitted"
        ] or bucket["submitted"] != bucket["excluded_after_review"] + sum(
            bucket[label] for label in LABELS
        ):
            raise ValueError("Unreconciled source and domain counts")
    return counts


def review(
    folder: Path,
    step: Step,
    items: list[ann.Item],
    plan: ann.Assignment,
    predecessor: str,
    today: date,
) -> dict | ann.Outcome:
    packets = ann.packets(items, plan)
    packet_files = {f"packet-{slot}": packets[role] for slot, role in zip("AB", plan.reviewers)}
    fingerprint = digest([predecessor, [i.model_dump() for i in items], packet_files])
    record(
        folder,
        "packets",
        {**packet_files, "inventory": {"inventory_sha256": fingerprint}},
        create=step == "packets",
    )
    if step == "packets":
        return {"packets": 2, "items": len(items)}
    approval = read(folder, "approval")
    if approval.inventory_sha256 != fingerprint or approval.date > today:
        raise ValueError("Require the matching signed-off inventory before comparing responses")
    submissions = [read(folder, "submission-" + slot) for slot in "AB"]
    if tuple(s.reviewer for s in submissions) != plan.reviewers:
        raise ValueError("Submission in the wrong reviewer slot")
    report = ann.compare(items, plan, submissions)
    worksheet = {
        "lock": report.lock,
        "adjudicator": plan.adjudicator,
        "active_ms": None,
        "decisions": dict.fromkeys(report.adjudicate),
        "evidence": {
            role: {k: None for k, p in report.paired.items() if p[i].explicitness == "implicit"}
            for i, role in enumerate(plan.reviewers)
        },
    }
    record(
        folder,
        "compare",
        {
            "report": report.model_dump(),
            "worksheet": worksheet,
            "texts": {i.id: i.text for i in items},
            "approval": approval.model_dump(mode="json"),
        },
        create=step == "compare",
    )
    if step == "compare":
        return {"paired": len(items), "disagreements": report.summary["disagreements"]}
    resolution = read(folder, "resolution")
    outcome = ann.resolve(items, plan, report, resolution)
    record(
        folder,
        "resolve",
        {
            "dispositions": outcome.model_dump(),
            "resolution": resolution.model_dump(),
        },
        create=step == "resolve",
    )
    return outcome


def diagnostic(folder: Path, step: Step, today: date) -> dict:
    design = read(folder, "diagnostic-design")
    if today >= design.review_due:
        raise ValueError("Renew the diagnostic review before use")
    if step == "register":
        return {"current_reviews": 1}
    if step == "draw":
        raise ValueError("Diagnostic inventories have no natural draw")
    frame = read(folder, "drafts")
    inventory = frame.inventory
    if any(f.attempt > design.max_attempt for f in inventory.families):
        raise ValueError("Diagnostic revision limit exceeded")
    entries = [Entry(id=i.id, text=i.text, links=(i.group,)) for i in inventory.items]
    audit = frame.check(entries)
    if step == "screen":
        record(folder, "screen", {"audit": audit.model_dump()}, create=True)
        return {"pending": len(audit.pending)}
    source_groups = {audit.groups[f.explicit.formal.id] for f in inventory.families}
    predecessor = digest(
        [
            inventory.model_dump(),
            frame.model_dump(include={"verification"}),
            design.model_dump(mode="json"),
            audit.model_dump(),
            frame.decisions,
        ]
    )
    record(
        folder,
        "frame",
        {"audit": audit.model_dump(), "revision": predecessor},
        create=step == "frame",
    )
    if step == "frame":
        return {
            "excluded": len(audit.excluded),
            "pending": len(audit.pending),
            "independent_groups": len(source_groups),
        }
    if audit.excluded or len(source_groups) != len(inventory.families):
        raise ValueError("Revise the diagnostic inventory to isolate independent families")
    if {c.intended_register for c in inventory.controls} != {"formal", "informal"}:
        raise ValueError("Prepare separate praise controls in both registers")
    conditions = {
        cell.id: f"{condition}_{register}"
        for f in inventory.families
        for condition, register, cell in f.cells()
    }
    items = [
        ann.Item(
            id=i.id,
            text=i.text,
            author=i.author,
            group=audit.groups[i.id],
            language="id",
            stratum=conditions.get(i.id, "praise"),
        )
        for i in inventory.items
    ]
    plan = design.assignment
    outcome = review(folder, step, items, plan, predecessor, today)
    if isinstance(outcome, dict):
        return outcome
    if step == "resolve":
        return {"reviewed": len(items), "excluded": len(outcome.exclusions)}
    checks = diag.ConstructionReview(
        inventory=inventory,
        sentiment_sha256=digest([predecessor, outcome.model_dump()]),
        dispositions=outcome.labels,
        sentiment_exclusions=outcome.exclusions,
        reviewers=plan.reviewers,
        adjudicator=plan.adjudicator,
    )

    def distribute(stage, packets):
        files = {}
        for slot, packet in zip("AB", packets, strict=True):
            files[f"packet-{slot}"] = packet.model_dump()
            if stage == "individual":
                fields = dict.fromkeys(diag.IndividualAnswer.model_fields)
            else:
                fields = {"checks": dict.fromkeys(get_args(diag.Equivalence)), "reasons": {}}
            files[f"worksheet-{slot}"] = {
                "reviewer": packet.reviewer,
                "packet_id": packet.packet_id,
                "responses": [{**fields, "id": i.id} for i in packet.items],
            }
        record(folder, stage, files, create=step == stage)

    distribute("individual", checks.individual_packets())
    if step == "individual":
        return {"packets": 2, "items": len(items)}
    individuals = tuple(read(folder, "individual-" + slot) for slot in "AB")
    distribute("families", checks.family_packets(individuals))
    if step == "families":
        return {"packets": 2, "families": len(inventory.families)}
    families = tuple(read(folder, "family-" + slot) for slot in "AB")
    result = checks.close(individuals, families)
    supported = result.summary["families"]["accepted"] >= design.min_families
    record(
        folder,
        "close",
        {
            "result": result.model_dump(),
            "supported": supported,
            "reference_mode": "synthetic" if frame.verification == "synthetic" else "frozen01",
            "submission_sha256": digest([s.model_dump() for s in (*individuals, *families)]),
        },
        create=step == "close",
    )
    return {**result.summary, "supported": supported}
