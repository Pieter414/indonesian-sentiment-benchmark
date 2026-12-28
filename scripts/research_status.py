"""Render the reviewed checkpoint using only local, approved Markdown records."""

import argparse
import hashlib
import re
import sys
from dataclasses import dataclass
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
VIEWS = {
    "brief": "Project status",
    "deep": "Are we heading in the right direction?",
    "decisions": "Decisions needed",
    "experiments": "Experiment overview",
    "week": "Weekly research review",
}
HANDOFF = ("Next step", "Agent", "Your review")
SECTIONS = {
    "Question",
    "Progress",
    "Evidence",
    "Step back",
    "Reflection",
    "Open decisions",
    "Experiments",
    "Milestones",
    *HANDOFF,
}
PRIORITIES = ("Do first", "Do next", "Can wait")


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


@dataclass(frozen=True)
class Decision:
    identifier: str
    priority: str
    action: str
    details: str


def read_decisions(text: str) -> tuple[str, list[Decision]]:
    """Only explicit choice headings produce checkboxes. Keep other notes as context."""
    context, *choices = re.split(r"^### ", text, flags=re.MULTILINE)
    decisions = []
    seen = set()
    for choice in choices:
        heading, _, body = choice.partition("\n")
        match = re.fullmatch(r"([PD][1-9][0-9]*) · (.+?) · (\S.*)", heading)
        if not match or match[2] not in PRIORITIES or not body.strip():
            raise ValueError(f"Check the decision ID, priority, action and details: {heading}.")
        identifier, priority, action = match.groups()
        if identifier in seen:
            raise ValueError(f"Duplicate open decision: {identifier}.")
        seen.add(identifier)
        decisions.append(Decision(identifier, priority, action.strip(), body.strip()))
    decisions.sort(key=lambda item: PRIORITIES.index(item.priority))
    return context.strip(), decisions


def decision_brief(context: str, choices: list[Decision], sections: dict[str, str]) -> str:
    count = len(choices)
    noun = "decision" if count == 1 else "decisions"
    blockers = sum(item.priority == "Do first" for item in choices)
    output = [f"**{count} open {noun} · {blockers} blocking**"]
    if count > 1:
        rows = ["| ID | Priority | Decision |", "| --- | --- | --- |"]
        for item in choices:
            action = item.action.replace("|", r"\|")
            rows.append(f"| {item.identifier} | {item.priority} | {action} |")
        output.append("\n".join(rows))
    for item in choices:
        output.append(f"### {item.identifier} · {item.priority} · {item.action}\n\n{item.details}")
    if context:
        output.append(context)
    output.append(f"**Your review:** {sections['Your review']}")
    output.append("## Your to-do list")
    for priority in PRIORITIES:
        tasks = [f"- [ ] {c.identifier}: {c.action}" for c in choices if c.priority == priority]
        if tasks:
            output.append(f"**{priority}**\n\n" + "\n".join(tasks))
    output.append(f"**Next step:** {sections['Next step']}")
    output.append("## What I can help with afterwards")
    output.append(f"- [ ] **Agent:** {sections['Agent']}")
    reply = " · ".join(f"{item.identifier}: ___" for item in choices)
    output.append(f"**Suggested reply:** `{reply}`")
    return "\n\n".join(output)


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
        if re.search(r"^[ \t>]*(?:[-*+]|\d+[.)])[ \t]+\[[ xX]\]", body, re.MULTILINE):
            raise ValueError(f"Remove saved checkboxes from {heading}.")
        sections[heading] = checked_links(body.strip(), records)
    if sections.keys() != SECTIONS:
        raise ValueError(
            "Check checkpoint sections: " + ", ".join(sorted(SECTIONS ^ sections.keys()))
        )

    context, choices = read_decisions(sections["Open decisions"])
    start = today - timedelta(days=6)
    recent: dict[str, list[str]] = {}
    for line in sections["Milestones"].splitlines():
        match = re.fullmatch(r"- (\d{4}-\d{2}-\d{2}) · (\S.*)", line)
        if not match or match[1] > reviewed[1]:
            raise ValueError("Review milestone dates and formatting in research/current.md.")
        if date.fromisoformat(match[1]) >= start:
            recent.setdefault(match[1], []).append("- " + match[2])

    output = [f"# {VIEWS[view]}", f"{title[2:]} · reviewed {reviewed[1]}"]
    if view == "brief":
        output.extend(
            [
                f"**Goal:** {sections['Question']}",
                f"**In short:** {sections['Progress']}",
                f"**What we learned:** {sections['Evidence']}",
                f"**What needs attention:** {sections['Step back']}",
            ]
        )
    elif view == "deep":
        output.extend(
            [
                f"**Question:** {sections['Question']}",
                f"**Where we stand:** {sections['Progress']}",
                f"**What the evidence supports:** {sections['Evidence']}",
                f"**What limits the conclusion:** {sections['Step back']}",
                "## Assumptions worth questioning",
                sections["Reflection"],
            ]
        )
    elif view == "decisions":
        if choices:
            output.append(decision_brief(context, choices, sections))
            return "\n\n".join(output)
        output.append(context)
    elif view == "experiments":
        output.extend(
            [
                f"**Main finding:** {sections['Evidence']}",
                "## Experiment history",
                sections["Experiments"],
                f"**What remains uncertain:** {sections['Step back']}",
            ]
        )
    elif view == "week":
        output.append(f"{start} to {today} · recorded milestones")
        if date.fromisoformat(reviewed[1]) < today:
            output.append(f"Coverage ends on {reviewed[1]}. Later changes are unknown.")
        if not recent:
            output.append("No milestones recorded in the last seven days.")
            return "\n\n".join(output)
        output.append("## What changed?")
        for day, entries in sorted(recent.items(), reverse=True):
            output.append(f"**{day}**\n\n" + "\n".join(entries))
        output.append("## Carrying over")

    for heading in HANDOFF:
        if view == "week" and heading == "Next step":
            output.append(f"- [ ] {sections[heading]}")
        else:
            output.append(f"**{heading}:** {sections[heading]}")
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
