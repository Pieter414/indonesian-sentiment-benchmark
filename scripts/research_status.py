"""Render the reviewed checkpoint using only local, approved Markdown records."""

import argparse
import hashlib
import re
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORDS = (
    "docs/README.md",
    "docs/roadmap.md",
    "docs/research/protocol.md",
    "docs/stages/05-independent-benchmark.md",
    "docs/stages/05-f3-design.md",
    "docs/stages/05-source-eligibility.md",
    "docs/stages/09-publication.md",
    "research/decisions.md",
    "research/experiment_log.md",
    "research/f3_plan.md",
    "research/public_blog.md",
    "research/track_a_v1_tables.md",
    "research/track_b_public_v1_tables.md",
)
BRIEF = ("Question", "Progress", "Evidence", "Step back")
VIEWS = {
    "brief": BRIEF,
    "deep": (*BRIEF, "Reflection"),
    "decisions": ("Open decisions",),
    "experiments": ("Experiments",),
    "week": ("Milestones", "Step back"),
}
HANDOFF = ("Next step", "Agent", "Your review")


def read_record(root: Path, name: str) -> str:
    path = root
    for part in Path(name).parts:
        path /= part
        if path.is_symlink():
            raise ValueError(f"Review the unexpected symlink in {name}.")
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise ValueError(f"Restore or review the missing or unreadable record: {name}.") from exc


def evidence(records: dict[str, str]) -> str:
    rows = [
        f"{name} {hashlib.sha256(text.encode()).hexdigest()[:16]}" for name, text in records.items()
    ]
    return "\n".join(["<!-- Evidence", *rows, "-->"])


def checked_links(text: str, records: dict[str, str]) -> str:
    # Resolve only known references, never open a path supplied by the checkpoint.
    paths = {
        name.removeprefix("research/") if name.startswith("research/") else "../" + name: name
        for name in records
    }

    def resolve(match: re.Match[str]) -> str:
        target, _, fragment = match[1].partition("#")
        if target not in paths:
            raise ValueError("Check the evidence links in research/current.md.")
        name = paths[target]
        if fragment:
            headings = re.findall(r"^#+ (.+)$", records[name], re.MULTILINE)
            anchors = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
            if fragment not in anchors:
                raise ValueError(f"Review the checkpoint reference to {name}#{fragment}.")
        return f"]({name}{'#' + fragment if fragment else ''})"

    return re.sub(r"\]\(([^)]+)\)", resolve, text)


def render(checkpoint: str, records: dict[str, str], view: str, today: date) -> str:
    header, *parts = checkpoint.strip().split("\n## ")
    title, _, metadata = header.partition("\n")
    reviewed = re.search(r"^Reviewed: (\d{4}-\d{2}-\d{2})$", metadata, re.MULTILINE)
    if not title.startswith("# ") or not reviewed or date.fromisoformat(reviewed[1]) > today:
        raise ValueError("Check the title and review date in research/current.md.")
    expected = evidence(records)
    if expected not in metadata:
        changed = [line.split()[0] for line in expected.splitlines()[1:-1] if line not in metadata]
        raise ValueError("Reconcile research/current.md with: " + ", ".join(changed or RECORDS))

    sections = {}
    for part in parts:
        heading, _, body = part.partition("\n")
        if heading in sections or not body.strip():
            raise ValueError(f"Check the duplicate or empty section: {heading}.")
        sections[heading] = checked_links(body.strip(), records)
    required = set(HANDOFF).union(*VIEWS.values())
    if sections.keys() != required:
        raise ValueError(
            "Check checkpoint sections: " + ", ".join(sorted(required ^ sections.keys()))
        )

    start = today - timedelta(days=6)
    recent = []
    for line in sections["Milestones"].splitlines():
        match = re.match(r"^- (\d{4}-\d{2}-\d{2}) · .+", line)
        if not match or match[1] > reviewed[1]:
            raise ValueError("Review milestone dates and formatting in research/current.md.")
        if date.fromisoformat(match[1]) >= start:
            recent.append(line)
    sections["Milestones"] = "\n".join(recent) or "No milestones recorded in the last seven days."
    output = [f"{title} · reviewed {reviewed[1]}"]
    if view == "week":
        output.append(f"{start} to {today} · recorded milestones")
    for heading in (*VIEWS[view], *HANDOFF):
        body = sections[heading]
        separator = "\n" if body.startswith("- ") else " "
        output.append(f"**{heading}:**{separator}{body}")
    return "\n\n".join(output)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("view", choices=VIEWS, nargs="?", default="brief")
    parser.add_argument(
        "--evidence", action="store_true", help="Print review markers without writing"
    )
    args = parser.parse_args()
    try:
        records = {name: read_record(ROOT, name) for name in RECORDS}
        if args.evidence:
            print(evidence(records))
        else:
            checkpoint = read_record(ROOT, "research/current.md")
            print(render(checkpoint, records, args.view, date.today()))
    except ValueError as exc:
        print(f"Briefing withheld. {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
