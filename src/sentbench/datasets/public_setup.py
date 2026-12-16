"""Private, offline setup for the Stage 4 server audit."""

import hashlib
import json
import re
from pathlib import Path
from tempfile import NamedTemporaryFile

import typer

from .public import (
    INDOLEM_FILES,
    ROOT,
    SOURCES,
    FoldApproval,
    SupervisionApproval,
    files_for,
    read_input,
)


def private_value(prompt: str) -> str:
    value = typer.prompt(prompt, hide_input=True).strip()
    if not value:
        raise ValueError("A nonempty private reference is required")
    return value


def evidence(revision: str, **details: str) -> bytes:
    record = {"revision": revision, "decision_by": "study maintainer", **details}
    return (json.dumps(record, ensure_ascii=False, indent=2) + "\n").encode()


def review_indolem() -> tuple[FoldApproval, bytes]:
    revision = SOURCES["indolem"].revision
    typer.echo(f"{revision}: private overlap audit and binary test evaluation, fold 0 only.")
    typer.echo("Use original terms or written permission for each component, not catalog defaults.")
    twitter = private_value("Twitter: authority, terms/reference, scope and restrictions")
    typer.confirm("Do those terms permit the stated Twitter use?", abort=True)
    hotel = private_value("Hotel reviews: authority, terms/reference, scope and restrictions")
    typer.confirm("Do those terms permit the stated hotel review use?", abort=True)
    typer.echo("Use independently trusted SHA-256 values, not hashes of the staged inputs.")
    origin = private_value("Source of the reference hashes for this revision")
    hashes = {}
    for name in INDOLEM_FILES.values():
        value = private_value(f"Reference SHA-256 for {name}").lower()
        if not re.fullmatch("[a-f0-9]{64}", value):
            raise ValueError(f"Expected a 64-digit hexadecimal SHA-256 for {name}")
        hashes[name] = value
    content = evidence(
        revision,
        scope="Private fold 0 overlap audit and binary test evaluation; aggregate results only",
        twitter=twitter,
        hotel_reviews=hotel,
        hotel_source="annisanurulazhar/absa-playground@96d9e309b8a6b06e1ac8efc53d753b7276c69d3f",
        label_source="SEACrowd/indolem_sentiment@09de504208dd5bdb658dedf113a4af7b00334425",
        checksum_source=origin,
    )
    approval = FoldApproval(
        revision=revision,
        evidence_sha256=hashlib.sha256(content).hexdigest(),
        twitter_research_use="approved",
        hotel_reviews_research_use="approved",
        fold=0,
        labels={"0": "negative", "1": "positive"},
        sha256=hashes,
    )
    return approval, content


def review_smsa() -> tuple[SupervisionApproval, bytes]:
    revision = SOURCES["smsa"].revision
    typer.echo(f"{revision}: controlled training, validation and evaluation.")
    basis = private_value("SmSA: authority, terms/reference, scope and restrictions")
    typer.confirm("Do those terms permit controlled SmSA supervision and evaluation?", abort=True)
    content = evidence(
        revision,
        scope="Private controlled training, validation and evaluation; aggregate results only",
        supervision=basis,
    )
    approval = SupervisionApproval(
        revision=revision,
        evidence_sha256=hashlib.sha256(content).hexdigest(),
        controlled_supervision="approved",
    )
    return approval, content


def publish(files: dict[Path, bytes]) -> None:
    created = []
    try:
        for path, content in files.items():
            with NamedTemporaryFile(dir=ROOT) as tmp:
                tmp.write(content)
                tmp.flush()
                path.hardlink_to(tmp.name)
                created.append(path)
    except (OSError, KeyboardInterrupt):
        for path in reversed(created):
            path.unlink(missing_ok=True)
        raise


def setup(*, check: bool) -> None:
    if ROOT.parent.is_symlink() or ROOT.is_symlink():
        raise ValueError("Expected a private authorization directory without symlinks")
    missing = []
    for source in ("indolem", "smsa"):
        pair = (ROOT / f"{source}.json", ROOT / f"{source}-evidence")
        if not any(p.is_symlink() or p.exists() for p in pair):
            missing.append(source)
        elif any(p.is_symlink() or not p.is_file() for p in pair):
            raise ValueError(f"Restore the original {source} record and evidence before retrying")
    if check and missing:
        raise ValueError(
            f"Missing private records: {', '.join(missing)}. Run sentbench setup-public."
        )
    if missing:
        typer.echo("Private answers are hidden. Cancel with Ctrl-C if evidence is unavailable.")

    files = {}
    if "indolem" in missing:
        fold, files[ROOT / "indolem-evidence"] = review_indolem()
        files[ROOT / "indolem.json"] = fold.model_dump_json(indent=2).encode()
    else:
        fold = FoldApproval.read()
    if "smsa" in missing:
        smsa, files[ROOT / "smsa-evidence"] = review_smsa()
        files[ROOT / "smsa.json"] = smsa.model_dump_json(indent=2).encode()
    else:
        SupervisionApproval.read()

    for spec in files_for("indolem"):
        raw = read_input(spec, fetch=False)
        fold.verify_digest(spec.split, hashlib.sha256(raw).hexdigest())
    if files:
        publish(files)
        FoldApproval.read()
        SupervisionApproval.read()
