"""D18: private P05a working labels, separate from human adjudication and F5."""

import hashlib
import json
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from pydantic import ValidationError

from .artifacts import digest, write_json
from .trial import ROOT, Submission, read_private
from .trial_ai import MODELS, check_packets, inputs, verified_exports

FOLDER = ROOT / "provisional-v1"


def disposition(human: str, astra: str, sol: str) -> str:
    if human == "indeterminate":
        return "human_indeterminate"
    if human == astra == sol:
        return "unanimous"
    if human in (astra, sol):
        return "human_plus_one"
    return "models_only" if astra == sol else "three_distinct"


def freeze_provisional(*, verify: bool = False) -> dict:
    manifest, instructions, run = inputs()
    check_packets(instructions, run)
    predictions = verified_exports(manifest, run)
    raw = read_private(ROOT / "jawaban-P05a-B.json")
    try:
        submission = Submission.model_validate_json(raw, strict=True)
    except ValidationError:
        raise ValueError("Expected the final P05a submission for reviewer B") from None
    human = submission.align(manifest, "B")
    by_model = {model: {r.id: r.label for r in rows} for model, rows in predictions.items()}
    labels = []
    for item in manifest.items:
        b = human[item.id].label
        votes = {model: rows[item.id] for model, rows in by_model.items()}
        status = disposition(b, votes[MODELS["Astra"]], votes[MODELS["Sol"]])
        labels.append(
            {
                "id": item.id,
                "votes": {"B": b, **votes},
                "status": status,
                "provisional_label": b if status in ("unanimous", "human_plus_one") else None,
            }
        )

    record = {
        "trial": "P05a",
        "rule": "D18-v1",
        "benchmark_eligible": False,
        "manifest_sha256": run["manifest_sha256"],
        "guide_revision": manifest.guide_revision,
        "reviewer_B_sha256": hashlib.sha256(raw).hexdigest(),
        "ai_run": digest(run),
        "ai_responses": {
            model: digest([r.model_dump() for r in rows]) for model, rows in predictions.items()
        },
        "labels_digest": digest(labels),
        "items": len(labels),
        "dispositions": dict(Counter(row["status"] for row in labels)),
        "unresolved": sum(row["provisional_label"] is None for row in labels),
    }
    if FOLDER.is_symlink():
        raise ValueError("Expected a private provisional directory without symlinks")
    if not verify and not FOLDER.exists():
        with TemporaryDirectory(dir=ROOT) as tmp:
            write_json(Path(tmp) / "labels.json", labels)
            write_json(Path(tmp) / "freeze.json", record)
            Path(tmp).rename(FOLDER)
    if (
        json.loads(read_private(FOLDER / "freeze.json")) != record
        or json.loads(read_private(FOLDER / "labels.json")) != labels
    ):
        raise ValueError("Provisional P05a inputs or labels changed. Preserve the original freeze.")
    return {key: record[key] for key in ("trial", "rule", "benchmark_eligible", "items")}
