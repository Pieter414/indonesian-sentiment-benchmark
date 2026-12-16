"""Build private, reproducible split artifacts and a row-free dashboard summary."""

import json
import re
import subprocess
from collections import Counter, defaultdict
from collections.abc import Iterator
from pathlib import Path
from tempfile import TemporaryDirectory

from ..artifacts import digest, write_json
from ..schemas import Dataset, DatasetManifest, Example, labels_for
from .audit import POLICY, V1_POLICY, Audit, Decisions, audit, audit_snapshot, verify_membership
from .public import (
    LANGUAGES,
    ROOT,
    SOURCES,
    SPLITS,
    Corpus,
    FoldApproval,
    Record,
    SupervisionApproval,
    demo_corpus,
    files_for,
    metadata,
    read_input,
)
from .validation import validate

PREPARATION_SOURCES = ("smsa", "nusax", "prdect_id")
PARTIAL_COVERAGE = "Partial source coverage"
REFERENCE_SIZES = {
    "smsa": {"train": 11000, "validation": 1260, "test": 500},
    "nusax": {"train": 500, "validation": 100, "test": 400},
    "indolem": {"train": 3638, "validation": 399, "test": 1011},
}


def folder(run: str) -> Path:
    if run == "data" or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_]*", run):
        raise ValueError("Use a run name with letters, numbers and underscores")
    return ROOT / "runs" / run


def counts(rows: list[Record]) -> dict:
    class_groups = defaultdict(set)
    for row in rows:
        class_groups[row.label].add(row.source_group)
    return {
        "rows": len(rows),
        "groups": len({r.source_group for r in rows}),
        "classes": dict(Counter(r.label for r in rows)),
        "groups_by_class": {label: len(groups) for label, groups in class_groups.items()},
        "languages": dict(Counter(r.language for r in rows)),
    }


def partitions(rows: list[Record]) -> dict[tuple[str, str], list[Record]]:
    result = defaultdict(list)
    for row in rows:
        result[row.source, row.split].append(row)
    return result


def overview(corpus: Corpus, result: Audit, demo: bool) -> dict:
    membership = verify_membership(corpus, result)
    official = partitions(result.official)
    controlled = partitions(result.controlled)
    sources = {source for source, _ in official}
    splits = []
    blockers = []
    if demo:
        blockers.append("Synthetic example only")
    if sources != SOURCES.keys():
        blockers.append(PARTIAL_COVERAGE)
    if corpus.invalid:
        blockers.append("Invalid source records")
    if not demo:
        expected_inputs = {spec.name for source in sources for spec in files_for(source)}
        if corpus.files.keys() != expected_inputs:
            blockers.append("Incomplete source file coverage")
        if "indolem" in sources and not corpus.indolem:
            blockers.append("IndoLEM authorization outstanding")
        if sources == SOURCES.keys() and not corpus.smsa:
            blockers.append("SmSA supervision authorization not verified")
        if result.counts["controlled_cross_split"]:
            blockers.append("Controlled groups cross split boundaries")
    for source, split in sorted(official, key=lambda key: (key[0], SPLITS.index(key[1]))):
        original = official[source, split]
        kept = controlled[source, split]
        invalid = {
            reason: n for (s, t, reason), n in corpus.invalid.items() if (s, t) == (source, split)
        }
        lost = [r for r in original if r.example_id in result.excluded]
        splits.append(
            {
                "source": source,
                "split": split,
                "invalid": invalid,
                "official": counts(original),
                "controlled": counts(kept),
                "removed": dict(Counter(r.label for r in lost)),
                "reasons": dict(Counter(result.excluded[r.example_id] for r in lost)),
            }
        )
        if not kept:
            blockers.append(f"{source} {split} has no controlled examples")
        if not demo and source in REFERENCE_SIZES:
            languages = LANGUAGES if source == "nusax" else ("ind",)
            expected = dict.fromkeys(languages, REFERENCE_SIZES[source][split])
            if splits[-1]["official"]["languages"] != expected:
                blockers.append(f"{source} {split} differs from reference counts")
        if not demo:
            expected_labels = set(labels_for(SOURCES[source].task))
            if {r.label for r in original} != expected_labels:
                blockers.append(f"Missing official {source} class in {split}")
            if (
                source == "smsa"
                and split in ("train", "validation")
                and {r.label for r in kept} != expected_labels
            ):
                blockers.append(f"Missing controlled SmSA class in {split}")
    return {
        "schema": "sentbench-public-v1",
        "demo": demo,
        "frozen": False,
        "policy": POLICY,
        "sources": metadata(sources),
        "splits": splits,
        "audit": result.counts,
        "membership": membership,
        "linkage": result.linkage,
        "blockers": blockers,
        "nuansa_original": "unreplicated",
    }


def protocol_files(
    run: str, protocol: str, result: Audit, report: dict
) -> Iterator[tuple[str, dict]]:
    rows = result.official if protocol == "official" else result.controlled
    version = digest([result.review.model_dump(), protocol])
    fingerprints = {}
    for (source, split), records in partitions(rows).items():
        info = SOURCES[source]
        name = f"stage4-{run}-{protocol}-{source}-{split}"
        dataset = Dataset(
            manifest=DatasetManifest(
                name=name,
                population="synthetic" if report["demo"] else "public",
                task=info.task,
                version=version,
                source=info.revision,
                license=info.license,
                split=split,
            ),
            examples=[Example.model_validate(r.model_dump(exclude={"source"})) for r in records],
        )
        validate(dataset)
        content = dataset.model_dump()
        fingerprints[name] = digest(content)
        yield f"{name}.json", content
    yield (
        f"{protocol}.json",
        {
            "protocol": protocol,
            "version": version,
            "fingerprints": fingerprints,
            "snapshot": result.review.snapshot,
            "code_revision": report["code_revision"],
            "policy": POLICY,
            "sources": report["sources"],
            "audit": report["audit"],
            "cross_split": result.counts[f"{protocol}_cross_split"],
            "splits": [
                {"source": s["source"], "split": s["split"], **s[protocol]}
                for s in report["splits"]
            ],
        },
    )


def load_split(name: str) -> Dataset:
    _, run, protocol, source, split = name.split("-")
    if protocol not in ("official", "controlled") or source not in SOURCES or split not in SPLITS:
        raise ValueError("Invalid Stage 4 split")
    directory = folder(run)
    manifest = json.loads((directory / f"{protocol}.json").read_bytes())
    content = json.loads((directory / f"{name}.json").read_bytes())
    if digest(content) != manifest["fingerprints"].get(name):
        raise ValueError("Stage 4 split fingerprint mismatch")
    dataset = Dataset.model_validate(content)
    if dataset.manifest.name != name or dataset.manifest.version != manifest["version"]:
        raise ValueError("Stage 4 split identity mismatch")
    return dataset


def read_corpus(sources: list[str], demo: bool, fetch: bool) -> Corpus:
    if demo:
        return demo_corpus()
    requested = set(sources)
    corpus = Corpus(
        indolem=FoldApproval.read() if "indolem" in requested else None,
        smsa=SupervisionApproval.read() if requested == SOURCES.keys() else None,
    )
    for source in sorted(requested):
        for spec in files_for(source):
            corpus.add(spec, read_input(spec, fetch))
    return corpus


def replay_public(run: str) -> Audit:
    """Reproduce a saved audit offline using the decisions applied at build time."""
    directory = folder(run)
    report = json.loads((directory / "summary.json").read_bytes())
    sources = report["sources"].keys()
    if not {"smsa", "nusax"} <= sources <= SOURCES.keys():
        raise ValueError("Expected an audit including both SmSA and NusaX")
    decisions = Decisions.model_validate_json((directory / "applied.json").read_bytes())
    corpus = read_corpus(list(sources), demo=report["demo"], fetch=False)
    if report["policy"] not in (V1_POLICY, POLICY):
        raise ValueError("Unsupported saved audit policy or Unicode version")
    result = audit(corpus, decisions, policy=report["policy"])
    if result.counts != report["audit"] or result.excluded != json.loads(
        (directory / "excluded.json").read_bytes()
    ):
        raise ValueError("Replay differs from the saved audit; check the run and code revision")
    return result


def explain_public(run: str) -> dict:
    return replay_public(run).linkage


def code_revision() -> str | None:
    try:
        subprocess.run(
            ["git", "diff", "--quiet", "HEAD", "--", "src/sentbench", "pyproject.toml", "uv.lock"],
            check=True,
            stderr=subprocess.DEVNULL,
        )
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def run_files(
    run: str, corpus: Corpus, result: Audit, report: dict
) -> Iterator[tuple[str, dict | list]]:
    yield "summary.json", report
    yield "inputs.json", corpus.files
    if corpus.indolem:
        yield "indolem.json", corpus.indolem.model_dump()
    if corpus.smsa:
        yield "smsa.json", corpus.smsa.model_dump()
    yield "original_groups.json", {r.example_id: r.source_group for r in corpus.rows}
    yield "unresolved.json", result.unresolved
    yield "excluded.json", result.excluded
    yield "applied.json", result.review.model_dump()
    yield "decisions.json", result.review.model_dump()
    by_id = {r.example_id: r for r in result.official}
    yield (
        "candidates.json",
        [
            {
                **pair,
                **{
                    k: by_id[pair[k]].model_dump(
                        include={"example_id", "text", "source", "split", "language"}
                    )
                    for k in ("left", "right")
                },
            }
            for pair in result.candidates
        ],
    )
    for protocol in ("official", "controlled"):
        yield from protocol_files(run, protocol, result, report)
    if report["frozen"]:
        yield (
            "track_b.json",
            {
                "version": digest([result.review.model_dump(), "controlled"]),
                **{
                    split: [
                        r.example_id
                        for r in result.controlled
                        if r.source == "smsa" and r.split == split
                    ]
                    for split in ("train", "validation")
                },
            },
        )


def check_files(directory: Path, run: str, corpus: Corpus, result: Audit, report: dict) -> None:
    expected = set()
    for name, content in run_files(run, corpus, result, report):
        path = directory / name
        if (
            path.is_symlink()
            or not path.is_file()
            or digest(json.loads(path.read_bytes())) != digest(content)
        ):
            raise ValueError(f"Replay mismatch in {run}/{name}")
        expected.add(name)
    if {p.name for p in directory.glob("*.json")} != expected:
        raise ValueError(f"Unexpected audit artifacts in {run}")


def require_ready(report: dict) -> None:
    if report["blockers"]:
        raise ValueError("Cannot freeze: " + "; ".join(report["blockers"]))


def public_report(corpus: Corpus, result: Audit, demo: bool) -> dict:
    report = overview(corpus, result, demo)
    report["code_revision"] = code_revision()
    if not demo and not report["code_revision"]:
        report["blockers"].append("Use a clean, committed checkout")
    return report


def verify_public(
    run: str, frozen_from: str | None = None, *, prepared_from: str | None = None
) -> dict:
    """Rebuild all four sources offline and compare every private artifact."""
    directory = folder(run)
    if not directory.exists():
        raise ValueError(
            f"No audit run {run}. Resolve any audit-public errors before verification."
        )
    decisions = Decisions.model_validate_json((directory / "applied.json").read_bytes())
    corpus = read_corpus(list(SOURCES), demo=False, fetch=False)
    result = audit(corpus, decisions)
    report = public_report(corpus, result, demo=False)
    require_ready(report)
    if frozen_from is not None:
        check_files(folder(frozen_from), frozen_from, corpus, result, report)
        report.update(frozen=True, frozen_from=frozen_from)
    check_files(directory, run, corpus, result, report)
    if prepared_from is not None:
        report["indolem_impact"] = compare_preparation(prepared_from, corpus, result)
    return report


def preparation_audit(corpus: Corpus) -> tuple[Audit, dict]:
    reference = folder("public01")
    original = Decisions.model_validate_json((reference / "applied.json").read_bytes())
    if (
        corpus.files != json.loads((reference / "inputs.json").read_bytes())
        or audit_snapshot(corpus, V1_POLICY) != original.snapshot
    ):
        raise ValueError("Inputs or policy differ from public01. Check the cache and revision.")
    result = audit(corpus)
    report = public_report(corpus, result, demo=False)
    if report["blockers"] != [PARTIAL_COVERAGE]:
        raise ValueError("Preparation failed: " + "; ".join(report["blockers"]))
    return result, report


def compare_preparation(run: str, corpus: Corpus, result: Audit) -> dict:
    """Isolate changes in retained IDs when adding IndoLEM to the same three inputs."""
    if result.counts["accept"] or result.counts["reject"]:
        raise ValueError("Cannot isolate IndoLEM impact with changed near-match decisions")
    directory = folder(run)
    revision = json.loads((directory / "summary.json").read_bytes()).get("code_revision")
    if not isinstance(revision, str) or not re.fullmatch("[0-9a-f]{40}", revision):
        raise ValueError("Missing preparation revision")
    baseline = Corpus(
        rows=[row for row in corpus.rows if row.source in PREPARATION_SOURCES],
        files={
            spec.name: corpus.files[spec.name]
            for source in PREPARATION_SOURCES
            for spec in files_for(source)
        },
        languages=corpus.languages,
    )
    prior, report = preparation_audit(baseline)
    # Reconstruct the archived manifests at their recorded revision, not the integration commit.
    report["code_revision"] = revision
    check_files(directory, run, baseline, prior, report)
    before, after = partitions(prior.controlled), partitions(result.controlled)
    changes = []
    for source, split in sorted(before, key=lambda key: (key[0], SPLITS.index(key[1]))):
        old = {row.example_id for row in before[source, split]}
        new = {row.example_id for row in after[source, split]}
        changes.append(
            {
                "source": source,
                "split": split,
                "retained_before": len(old),
                "retained_after": len(new),
                "lost": len(old - new),
                "gained": len(new - old),
            }
        )
    return {"prepared_from": run, "code_revision": revision, "splits": changes}


def prepare_public(run: str) -> dict:
    """Replay the public01 inputs under public-v2, without importing review decisions."""
    directory = folder(run)
    if directory == folder("public01"):
        raise ValueError("Keep public01 intact. Choose a separate preparation run.")
    corpus = read_corpus(list(PREPARATION_SOURCES), demo=False, fetch=False)
    result, report = preparation_audit(corpus)
    if not directory.exists():
        save_run(run, corpus, result, report)
    check_files(directory, run, corpus, result, report)
    return report


def build(
    run: str,
    sources: list[str],
    *,
    demo: bool = False,
    fetch: bool = False,
    review: str | None = None,
    freeze: bool = False,
) -> dict:
    destination = folder(run)
    if destination.exists():
        raise ValueError("Run already exists. Use a fresh --run name.")
    if demo and (sources or fetch or freeze):
        raise ValueError("Demo uses synthetic fixtures only; omit sources, fetch and freeze")
    if not demo and (not sources or not set(sources) <= SOURCES.keys()):
        raise ValueError("Specify authorized --source values: " + ", ".join(SOURCES))
    if freeze and (not review or fetch):
        raise ValueError("Freeze requires --review from a previous run and cached inputs")
    decisions = None
    if review:
        decisions = Decisions.model_validate_json((folder(review) / "decisions.json").read_bytes())
    corpus = read_corpus(sources, demo, fetch)
    result = audit(corpus, decisions)
    report = public_report(corpus, result, demo)
    if freeze and review:
        require_ready(report)
        check_files(folder(review), review, corpus, result, report)
        report.update(frozen=True, frozen_from=review)
    save_run(run, corpus, result, report)
    return report


def save_run(run: str, corpus: Corpus, result: Audit, report: dict) -> None:
    destination = folder(run)
    destination.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with TemporaryDirectory(dir=destination.parent) as tmp:
        directory = Path(tmp)
        for name, content in run_files(run, corpus, result, report):
            write_json(directory / name, content)
        if report["frozen"]:
            check_files(directory, run, corpus, result, report)
        directory.rename(destination)
