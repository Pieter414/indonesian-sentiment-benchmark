"""Compare new candidates against private reference inventories without editing either."""

import json
from collections import defaultdict
from typing import Annotated, Literal

from pydantic import Field

from ..artifacts import digest
from ..schemas import Contract, Name, Text
from .audit import POLICY, Components, near_matches, normalize
from .public import SOURCES, SPLITS, metadata
from .stage4 import folder, load_split

REQUIRED = {
    *SOURCES,
    "guide",
    "discussion",
    "trial",
    "feasibility",
    "diagnostic",
}
Decision = Literal["accept", "reject"]
Fingerprint = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]


class Entry(Contract):
    id: Name
    text: Text
    links: tuple[Name, ...] = ()


def _partition(audit: str, protocol: str, source: str, split: str):
    name = f"stage4-{audit}-{protocol}-{source}-{split}"
    if (folder(audit) / f"{name}.json").is_symlink():
        raise ValueError("Unexpected reference split link")
    ds = load_split(name)
    contract = SOURCES[source]
    if (
        ds.manifest.population != "public"
        or ds.manifest.source != contract.revision
        or ds.manifest.split != split
        or ds.manifest.task != contract.task
        or any(r.split != split for r in ds.examples)
    ):
        raise ValueError("Reference split metadata mismatch")
    return ds.examples


class FrozenInputs(Contract):
    official: Fingerprint
    controlled: Fingerprint
    track_b: Fingerprint

    def references(self) -> dict[str, list[Entry]]:
        """Only read verified local manifests. No source fetch or preparation."""
        from ..benchmark import suite

        spec = suite()
        root = folder(spec.audit)
        if any(p.is_symlink() for p in (*reversed(root.parents), root)):
            raise ValueError("Unexpected link in Stage 4 path")
        documents = {}
        for name, expected in self.model_dump().items():
            path = root / f"{name}.json"
            if path.is_symlink() or not path.is_file():
                raise ValueError("Missing frozen reference manifest")
            documents[name] = json.loads(path.read_bytes())
            if digest(documents[name]) != expected:
                raise ValueError("Changed frozen reference manifest")
        for protocol in ("official", "controlled"):
            info = documents[protocol]
            if (
                info.get("protocol") != protocol
                or info.get("policy") != POLICY
                or info.get("code_revision") != spec.revision
                or digest(info.get("sources")) != digest(metadata(set(SOURCES)))
            ):
                raise ValueError("Reference audit metadata mismatch")
        controlled = documents["controlled"]
        supervision = documents["track_b"]
        if (
            controlled.get("cross_split") != 0
            or not controlled.get("snapshot")
            or controlled.get("snapshot") != documents["official"].get("snapshot")
            or supervision.get("version") != controlled.get("version")
        ):
            raise ValueError("Inconsistent reference freeze")
        result = defaultdict(list)
        for source in SOURCES:
            for split in ("test",) if source == "prdect_id" else SPLITS:
                rows = _partition(spec.audit, "official", source, split)
                if source == "smsa" and split != "test":
                    kept = _partition(spec.audit, "controlled", source, split)
                    original = {r.example_id: r for r in rows}
                    if [r.example_id for r in kept] != supervision.get(split) or any(
                        original.get(r.example_id) != r for r in kept
                    ):
                        raise ValueError("Track B membership differs from the verified freeze")
                for r in rows:
                    links = tuple(
                        k for k in (r.example_id, r.source_group, r.thread_id, r.pair_id) if k
                    )
                    result[source].append(Entry(id=r.example_id, text=r.text, links=links))
        return dict(result)


class ReferencePlan(Contract):
    verification: Literal["synthetic"] | FrozenInputs
    references: dict[Name, list[Entry]]
    decisions: dict[str, Decision]

    def check(self, entries: list[Entry]) -> "Screen":
        refs = self.references
        if isinstance(self.verification, FrozenInputs):
            if SOURCES.keys() & refs.keys():
                raise ValueError("Supply public references only through the verified freeze")
            refs = refs | self.verification.references()
        return screen(entries, refs, self.decisions)


class Screen(Contract):
    snapshot: str
    groups: dict[str, str]
    excluded: dict[str, str]
    pending: dict[str, tuple[str, str]]


def screen(
    candidates: list[Entry],
    references: dict[str, list[Entry]],
    decisions: dict[str, Decision] | None = None,
) -> Screen:
    """Use globally unique opaque IDs and namespaced links across all inventories."""
    if not REQUIRED <= references.keys() or not all(references.values()):
        raise ValueError("Independence pending: missing reference inventory")
    sources = {row.id: source for source, rows in references.items() for row in rows}
    rows = sorted([*candidates, *(r for rs in references.values() for r in rs)], key=lambda r: r.id)
    if len({r.id for r in rows}) != len(rows):
        raise ValueError("Use unique candidate and reference IDs")
    snapshot = digest([POLICY, sources, [r.model_dump() for r in rows]])
    groups = Components()
    links, representatives, texts = {}, {}, {}
    for row in rows:
        for link in row.links:
            groups.join(row.id, links.setdefault(link, row.id))
        text = normalize(row.text)
        rep = representatives.setdefault(text, row.id)
        groups.join(rep, row.id)
        texts[rep] = text
    applied = dict(decisions or {})
    pending = {}
    for left, right, _ in near_matches(texts):
        if left in sources and right in sources:
            continue
        key = digest([snapshot, left, right])
        action = applied.pop(key, None)
        if action == "accept":
            groups.join(left, right)
        elif action is None:
            pending[key] = (left, right)
        elif action != "reject":
            raise ValueError("Invalid near-match decision")
    if applied:
        raise ValueError("Near-match decisions do not match this snapshot")
    prohibited = defaultdict(set)
    for key, source in sources.items():
        prohibited[groups.root(key)].add(source)
    for pair in pending.values():
        for key in pair:
            prohibited[groups.root(key)].add("pending")
    membership = {r.id: groups.root(r.id) for r in candidates}
    excluded = {}
    for key, group in membership.items():
        reasons = prohibited.get(group)
        if reasons:
            excluded[key] = (
                "trial_related"
                if reasons & {"guide", "discussion", "trial", "feasibility"}
                else "overlap"
            )
    return Screen(snapshot=snapshot, groups=membership, excluded=excluded, pending=pending)
