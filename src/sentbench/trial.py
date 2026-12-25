"""Offline analysis of the two completed P05a guide-trial submissions."""

import hashlib
import json
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Literal, get_args

from pydantic import Field, NonNegativeInt, ValidationError

from .artifacts import digest, write_json
from .schemas import LABELS, Contract, Label, Text

ROOT = Path("private/prep-p05a")
GUIDE_REVISION = "54beac125c6e4636eb92d5fd84e6802f6421f9d0"
GUIDE_SHA256 = "566963950d702069318a013c6d67ca9487b61bf7e8c06f1f6eeb3f54e375d272"
OUTCOMES = (*LABELS, "indeterminate")
DESIGN = {
    "Evaluasi tersurat": 8,
    "Laporan faktual": 6,
    "Permintaan informasi": 6,
    "Ketidakpuasan tersirat": 8,
    "Sarkasme": 8,
    "Negasi": 6,
    "Evaluasi campuran": 6,
    "Pendapat yang dilaporkan": 6,
    "Ungkapan yang bergantung pada konteks": 6,
}
SIZE = sum(DESIGN.values())


class Item(Contract):
    id: Text
    scenario: Text
    category: Text
    text: Text


class Assignment(Contract):
    seed: int
    packet_id: str
    order: list[str]
    file: str
    sha256: str


class Manifest(Contract):
    trial: Literal["P05a"]
    guide_version: Literal["0.1"]
    guide_revision: str
    guide_sha256: str
    manuscript_sha256: str
    inventory_sha256: str
    id_seed: int
    items: list[Item]
    minimum_position_gap: int
    order_method: str
    template_sha256: str
    renderer_sha256: str
    assignments: dict[str, Assignment]

    def check(self) -> None:
        items = {i.id: i for i in self.items}
        if (
            self.guide_revision != GUIDE_REVISION
            or self.guide_sha256 != GUIDE_SHA256
            or self.assignments.keys() != {"A", "B"}
            or len(items) != SIZE
            or len({i.text for i in self.items}) != SIZE
            or Counter(i.category for i in self.items) != DESIGN
            or digest([i.model_dump() for i in self.items]) != self.inventory_sha256
        ):
            raise ValueError("P05a guide or inventory differs from the trial design")
        for reviewer, assignment in self.assignments.items():
            if len(assignment.order) != SIZE or set(assignment.order) != items.keys():
                raise ValueError(f"Invalid P05a assignment for reviewer {reviewer}")
            packet = {
                "trial": self.trial,
                "reviewer": reviewer,
                "guide_revision": self.guide_revision,
                "inventory_sha256": self.inventory_sha256,
                "items": [{"id": k, "text": items[k].text} for k in assignment.order],
            }
            # The distributed HTML hashes insertion-ordered JSON with '<' escaped.
            encoded = json.dumps(packet, ensure_ascii=False).replace("<", "\\u003c")
            if hashlib.sha256(encoded.encode()).hexdigest() != assignment.packet_id:
                raise ValueError(f"Packet identity mismatch for reviewer {reviewer}")


class Judgment(Contract):
    label: Label | Literal["indeterminate"]
    explicitness: Literal["explicit", "implicit"] | None
    quotes: list[Text]
    rationale: str
    flags: list[Literal["mixed", "ambiguous", "context_required", "target_required"]]

    def check(self, text: str, *, adjudicating: bool = False) -> None:
        polar = self.label in ("negative", "positive")
        if polar != (self.explicitness is not None):
            raise ValueError("Explicitness required only for a polarity decision")
        if len(set(self.flags)) != len(self.flags) or (
            self.label == "indeterminate" and not self.flags
        ):
            raise ValueError("Use distinct flags and give a reason flag for indeterminate")
        if any(q not in text for q in self.quotes):
            raise ValueError("Evidence must be quoted verbatim from this comment")
        if (adjudicating or self.explicitness == "implicit") and (
            not self.quotes or not self.rationale.strip()
        ):
            raise ValueError("Missing quoted evidence or rationale")
        if self.label == "indeterminate" and not self.rationale.strip():
            raise ValueError("Missing rationale for indeterminate")


class Response(Judgment):
    id: Text


Issue = Literal[
    "unsupported_stance",
    "weak_rationale",
    "invented_fact",
    "missing_target",
    "keyword_only",
    "event_only",
    "neutral_plausible",
]


class EvidenceReview(Contract):
    inputs: str
    implicit: dict[str, dict[str, list[Issue]]]
    explicitness_notes: dict[str, Text]
    evidence_seconds: NonNegativeInt
    adjudication_seconds: NonNegativeInt


class Submission(Contract):
    trial: Literal["P05a"]
    reviewer: Literal["A", "B"]
    guide_revision: str
    inventory_sha256: str
    packet_id: str
    active_ms: int = Field(ge=0)
    responses: list[Response]

    def align(self, manifest: Manifest, reviewer: str) -> dict[str, Response]:
        rows = {r.id: r for r in self.responses}
        assignment = manifest.assignments[reviewer]
        if (
            self.reviewer != reviewer
            or self.packet_id != assignment.packet_id
            or self.inventory_sha256 != manifest.inventory_sha256
            or self.guide_revision != manifest.guide_revision
        ):
            raise ValueError(f"Wrong packet or revision for reviewer {reviewer}")
        if len(self.responses) != SIZE or rows.keys() != set(assignment.order):
            raise ValueError(f"Reviewer {reviewer}: expected exactly one response per trial item")
        for item in manifest.items:
            try:
                rows[item.id].check(item.text)
            except ValueError as error:
                position = assignment.order.index(item.id) + 1
                raise ValueError(f"Reviewer {reviewer}, position {position}: {error}") from None
        return rows


def agreement(pairs: list[tuple[Response, Response]]) -> dict:
    n = len(pairs)
    matrix = {a: dict.fromkeys(OUTCOMES, 0) for a in OUTCOMES}
    for a, b in pairs:
        matrix[a.label][b.label] += 1
    same = sum(matrix[k][k] for k in OUTCOMES)
    marginal_product = sum(
        sum(matrix[k].values()) * sum(row[k] for row in matrix.values()) for k in OUTCOMES
    )
    denominator = n * n - marginal_product
    return {
        "paired": n,
        "agreements": same,
        "disagreements": n - same,
        "raw_agreement": same / n,
        "cohen_kappa": (n * same - marginal_product) / denominator if denominator else None,
        "matrix_A_rows_B_columns": matrix,
        "neutral_negative": matrix["neutral"]["negative"] + matrix["negative"]["neutral"],
    }


def neutral_negative_directions(pairs: list[tuple[Response, Response]]) -> dict:
    result = {}
    for i, reviewer in enumerate(("A", "B")):
        negatives = [
            pair[i]
            for pair in pairs
            if pair[i].label == "negative" and pair[1 - i].label == "neutral"
        ]
        implicit = sum(r.explicitness == "implicit" for r in negatives)
        result[f"{reviewer}_negative"] = {
            "count": len(negatives),
            "rate": len(negatives) / len(pairs),
            "implicit": implicit,
            "implicit_rate": implicit / len(negatives) if negatives else None,
        }
    return result


def analyze(manifest: Manifest, submissions: dict[str, Submission]) -> tuple[dict, list[dict]]:
    a, b = (submissions[k].align(manifest, k) for k in ("A", "B"))
    pairs = [(a[i.id], b[i.id]) for i in manifest.items]
    polar = [(x, y) for x, y in pairs if x.explicitness and y.explicitness]
    by_category = {category: {"paired": n, "disagreements": 0} for category, n in DESIGN.items()}
    paired = []
    for item, (left, right) in zip(manifest.items, pairs, strict=True):
        if left.label != right.label:
            by_category[item.category]["disagreements"] += 1
        paired.append(
            {
                "id": item.id,
                "text": item.text,
                "A": left.model_dump(exclude={"id"}),
                "B": right.model_dump(exclude={"id"}),
            }
        )
    for counts in by_category.values():
        counts["raw_agreement"] = (counts["paired"] - counts["disagreements"]) / counts["paired"]
    reviewers = {}
    for k, submission in submissions.items():
        rows = submission.responses
        labels = Counter(r.label for r in rows)
        reviewers[k] = {
            "labels": {label: labels[label] for label in OUTCOMES},
            "indeterminate_rate": labels["indeterminate"] / len(rows),
            "implicit": sum(r.explicitness == "implicit" for r in rows),
            "indeterminate_flags": dict(
                Counter(flag for r in rows if r.label == "indeterminate" for flag in r.flags)
            ),
            "active_seconds": submission.active_ms / 1000,
            "mean_seconds_per_item": submission.active_ms / (1000 * SIZE),
        }
    matches = sum(x.explicitness == y.explicitness for x, y in polar)
    summary = {
        "trial": manifest.trial,
        "phase": "before_adjudication",
        **agreement(pairs),
        "directions": neutral_negative_directions(pairs),
        "explicitness_both_polar": {
            "agreements": matches,
            "paired": len(polar),
            "raw_agreement": matches / len(polar) if polar else None,
        },
        "reviewers": reviewers,
        "by_construction_category": by_category,
    }
    return summary, paired


def read_private(path: Path) -> bytes:
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Expected original private file: {path}")
    return path.read_bytes()


def analyze_trial(*, verify: bool = False) -> dict:
    folder = ROOT / "analysis"
    if any(p.is_symlink() for p in (ROOT.parent, ROOT, folder)):
        raise ValueError("Expected a private P05a directory without symlinks")
    if verify and not folder.is_dir():
        raise ValueError("Record pre-adjudication agreement first")
    paths = [
        ROOT / name for name in ("manifest.json", "jawaban-P05a-A.json", "jawaban-P05a-B.json")
    ]
    if any(path.is_symlink() or not path.is_file() for path in paths):
        raise ValueError("Wait for the original manifest and both final P05a submissions")
    raw = {path.name: read_private(path) for path in paths}
    try:
        manifest = Manifest.model_validate_json(raw["manifest.json"], strict=True)
        manifest.check()
        submissions = {
            k: Submission.model_validate_json(raw[f"jawaban-P05a-{k}.json"], strict=True)
            for k in ("A", "B")
        }
    except ValidationError:
        raise ValueError("Invalid P05a manifest or final export. Do not use drafts.") from None
    summary, paired = analyze(manifest, submissions)
    cases = [row for row in paired if row["A"]["label"] != row["B"]["label"]]
    fingerprints = {name: hashlib.sha256(content).hexdigest() for name, content in raw.items()}
    if not folder.exists() and not verify:
        blank = {"label": "", "explicitness": None, "quotes": [], "rationale": "", "flags": []}
        with TemporaryDirectory(dir=ROOT) as tmp:
            write_json(Path(tmp) / "inputs.json", fingerprints)
            write_json(Path(tmp) / "summary.json", summary)
            write_json(Path(tmp) / "paired.json", paired)
            write_json(Path(tmp) / "adjudication.json", [{**c, "decision": blank} for c in cases])
            write_json(Path(tmp) / "review.json", review_template(fingerprints, paired))
            Path(tmp).rename(folder)
    if (
        json.loads(read_private(folder / "inputs.json")) != fingerprints
        or json.loads(read_private(folder / "summary.json")) != summary
        or json.loads(read_private(folder / "paired.json")) != paired
    ):
        raise ValueError(
            "P05a originals or pre-adjudication statistics changed. Preserve the first run."
        )
    if not verify:
        return summary
    return verify_adjudication(folder, cases, summary)


def verify_adjudication(folder: Path, cases: list[dict], summary: dict) -> dict:
    worksheet = json.loads(read_private(folder / "adjudication.json"))
    if not isinstance(worksheet, list) or len(worksheet) != len(cases):
        raise ValueError("Adjudication must cover every disagreement exactly once")
    matrix = summary["matrix_A_rows_B_columns"]
    counts = {label: matrix[label][label] for label in OUTCOMES}
    agreed_indeterminate = counts["indeterminate"]
    for position, (row, case) in enumerate(zip(worksheet, cases, strict=True), 1):
        if not isinstance(row, dict) or row != {**case, "decision": row.get("decision")}:
            raise ValueError("Only edit decision fields in the original adjudication worksheet")
        try:
            decision = Judgment.model_validate(row["decision"], strict=True)
            decision.check(case["text"], adjudicating=True)
        except ValueError:
            raise ValueError(
                f"Check the decision, evidence and rationale in case {position}"
            ) from None
        counts[decision.label] += 1
    result = {
        "trial": "P05a",
        "phase": "after_adjudication",
        "paired": SIZE,
        "adjudicated": len(cases),
        "adjudication_rate": len(cases) / SIZE,
        "outcomes": counts,
        "agreed_indeterminate": agreed_indeterminate,
        "adjudicated_indeterminate": counts["indeterminate"] - agreed_indeterminate,
        "unresolved": counts["indeterminate"],
        "unresolved_rate": counts["indeterminate"] / SIZE,
    }
    final = folder / "adjudicated.json"
    record = {"worksheet": digest(worksheet), "summary": result}
    if final.exists() or final.is_symlink():
        if json.loads(read_private(final)) != record:
            raise ValueError("Adjudication changed after verification")
    else:
        write_json(final, record)
    return result


def review_template(fingerprints: dict, paired: list[dict]) -> dict:
    return {
        "inputs": digest(fingerprints),
        "implicit": {
            role: {r["id"]: None for r in paired if r[role]["explicitness"] == "implicit"}
            for role in ("A", "B")
        },
        "explicitness_notes": {
            r["id"]: None
            for r in paired
            if {r["A"]["explicitness"], r["B"]["explicitness"]} == {"explicit", "implicit"}
        },
        "evidence_seconds": None,
        "adjudication_seconds": None,
    }


def verify_trial_review() -> dict:
    """Check evidence coverage without changing the human sentiment decisions."""
    folder = ROOT / "analysis"
    if not (folder / "adjudicated.json").is_file():
        raise ValueError("Verify human adjudication before checking the evidence review")
    analyze_trial(verify=True)
    template = review_template(
        json.loads(read_private(folder / "inputs.json")),
        json.loads(read_private(folder / "paired.json")),
    )
    try:
        review = EvidenceReview.model_validate_json(
            read_private(folder / "review.json"), strict=True
        )
    except ValidationError:
        raise ValueError(
            "Complete the evidence codes, explicitness notes and times in review.json"
        ) from None
    if (
        review.inputs != template["inputs"]
        or review.implicit.keys() != template["implicit"].keys()
        or any(review.implicit[k].keys() != rows.keys() for k, rows in template["implicit"].items())
        or review.explicitness_notes.keys() != template["explicitness_notes"].keys()
    ):
        raise ValueError("Evidence review does not match the original paired judgments")
    inspected = [codes for rows in review.implicit.values() for codes in rows.values()]
    if any(len(set(codes)) != len(codes) for codes in inspected):
        raise ValueError("Do not repeat an issue code within one judgment")
    issues = Counter(code for codes in inspected for code in codes)
    summary = {
        "trial": "P05a",
        "phase": "evidence_review",
        "implicit_inspected": len(inspected),
        "with_issues": sum(bool(codes) for codes in inspected),
        "issues": {
            code: {
                "count": issues[code],
                "rate": issues[code] / len(inspected) if inspected else None,
            }
            for code in get_args(Issue)
        },
        "explicitness_disagreements_reviewed": len(review.explicitness_notes),
        "evidence_seconds": review.evidence_seconds,
        "adjudication_seconds": review.adjudication_seconds,
    }
    record = {
        "review": digest(review.model_dump()),
        "adjudication": digest(json.loads(read_private(folder / "adjudicated.json"))),
        "summary": summary,
    }
    final = folder / "reviewed.json"
    if final.exists() or final.is_symlink():
        if json.loads(read_private(final)) != record:
            raise ValueError("Evidence review changed after verification")
    else:
        write_json(final, record)
    return summary
