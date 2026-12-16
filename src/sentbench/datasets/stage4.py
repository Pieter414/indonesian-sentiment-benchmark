"""Build private, reproducible split artifacts and a row-free dashboard summary."""

import json
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

from ..artifacts import digest, write_json
from ..schemas import Dataset, DatasetManifest, Example, labels_for
from .audit import POLICY, Audit, Decisions, audit
from .public import (
    LANGUAGES,
    ROOT,
    SOURCES,
    SPLITS,
    Corpus,
    Record,
    demo_corpus,
    files_for,
    metadata,
    read_input,
)
from .validation import validate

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
    return {
        "rows": len(rows),
        "groups": len({r.source_group for r in rows}),
        "classes": dict(Counter(r.label for r in rows)),
        "languages": dict(Counter(r.language for r in rows)),
    }


def partitions(rows: list[Record]) -> dict[tuple[str, str], list[Record]]:
    result = defaultdict(list)
    for row in rows:
        result[row.source, row.split].append(row)
    return result


def overview(corpus: Corpus, result: Audit, demo: bool) -> dict:
    official = partitions(result.official)
    controlled = partitions(result.controlled)
    sources = {source for source, _ in official}
    splits = []
    blockers = []
    if demo:
        blockers.append("Synthetic example only")
    if sources != SOURCES.keys():
        blockers.append("Partial source coverage")
    if corpus.invalid:
        blockers.append("Invalid source records")
    if result.counts["pending"]:
        blockers.append("Pending near-match decisions")
    if result.counts["unresolved_parallel"]:
        blockers.append("Unresolved NusaX families")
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
        if (
            source == "smsa"
            and split in ("train", "validation")
            and {r.label for r in kept} != set(labels_for(SOURCES[source].task))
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
        "blockers": blockers,
        "nuansa_original": "unreplicated",
    }


def save_protocol(directory: Path, run: str, protocol: str, result: Audit, report: dict) -> None:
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
        write_json(directory / f"{name}.json", content)
        fingerprints[name] = digest(content)
    write_json(
        directory / f"{protocol}.json",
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
    corpus = Corpus()
    for source in sorted(set(sources)):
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
    result = audit(corpus, decisions)
    if result.counts != report["audit"] or result.excluded != json.loads(
        (directory / "excluded.json").read_bytes()
    ):
        raise ValueError("Replay differs from the saved audit; check the run and code revision")
    return result


def explain_public(run: str) -> dict:
    return replay_public(run).linkage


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
    report = overview(corpus, result, demo)
    try:
        report["code_revision"] = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        report["code_revision"] = None
    if freeze and report["blockers"]:
        raise ValueError("Cannot freeze: " + "; ".join(report["blockers"]))
    report["frozen"] = freeze
    destination.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with TemporaryDirectory(dir=destination.parent) as tmp:
        directory = Path(tmp)
        write_json(directory / "inputs.json", corpus.files)
        write_json(
            directory / "original_groups.json", {r.example_id: r.source_group for r in corpus.rows}
        )
        write_json(directory / "excluded.json", result.excluded)
        write_json(directory / "applied.json", result.review.model_dump())
        write_json(directory / "decisions.json", result.review.model_dump())
        by_id = {r.example_id: r for r in result.official}
        write_json(
            directory / "candidates.json",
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
            save_protocol(directory, run, protocol, result, report)
        if freeze:
            write_json(
                directory / "track_b.json",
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
        write_json(directory / "summary.json", report)
        directory.rename(destination)
    return report
