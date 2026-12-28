import subprocess
import sys
from datetime import date
from pathlib import Path
from shutil import copyfile

import pytest

TODAY = date(2026, 12, 23)
RECORDS = {"research/decisions.md": "## D1 · Guide\nApproved\n"}


@pytest.fixture
def status(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import research_status

    return research_status


@pytest.fixture
def checkpoint(status):
    return f"""# Stage 5 · Example

Reviewed: 2026-12-23
{status.evidence(RECORDS)}

## Question
Which system generalizes?
## Progress
[Guide approved](decisions.md#d1--guide).
## Evidence
Simulation only.
## Step back
Capacity is unknown.
## Next step
Confirm hours.
## Agent
Compare workloads.
## Your review
Decide scope.
## Reflection
Consider the alternative.
## Open decisions
Allocate time?
## Experiments
Mock trial completed.
## Milestones
- 2026-12-16 · Earlier week.
- 2026-12-17 · First day.
- 2026-12-23 · Last day.
"""


@pytest.mark.parametrize(
    ("view", "included", "excluded"),
    [
        ("brief", "Capacity is unknown.", "Consider the alternative."),
        ("deep", "Consider the alternative.", "Earlier week."),
        ("decisions", "Allocate time?", "Mock trial completed."),
        ("experiments", "Mock trial completed.", "Allocate time?"),
        ("week", "First day.", "Earlier week."),
    ],
)
def test_each_view_keeps_a_single_handoff(status, checkpoint, view, included, excluded):
    text = status.render(checkpoint, RECORDS, view, TODAY)
    assert included in text and excluded not in text
    assert text.count("Confirm hours.") == 1
    assert "**Agent:** Compare workloads." in text
    assert "**Your review:** Decide scope." in text
    if view == "brief":
        assert "(research/decisions.md#d1--guide)" in text
    if view == "week":
        assert "Last day." in text


def test_week_does_not_recycle_old_milestones(status, checkpoint):
    text = status.render(checkpoint, RECORDS, "week", date(2027, 1, 1))
    assert "No milestones recorded" in text
    assert "Last day." not in text
    assert "Confirm hours." not in text


def test_brief_deep_and_experiments_use_the_reviewed_evidence(status, checkpoint):
    brief = status.render(checkpoint, RECORDS, "brief", TODAY)
    assert brief.startswith("# Project status\n")
    assert "**In short:** [Guide approved](research/decisions.md#d1--guide)." in brief
    assert "**What we learned:** Simulation only." in brief
    assert "**What needs attention:** Capacity is unknown." in brief
    deep = status.render(checkpoint, RECORDS, "deep", TODAY)
    assert "## Assumptions worth questioning" in deep
    assert deep.index("Simulation only.") < deep.index("Consider the alternative.")
    experiments = status.render(checkpoint, RECORDS, "experiments", TODAY)
    assert "## Experiment history" in experiments
    assert "Simulation only." in experiments and "Capacity is unknown." in experiments
    assert "Mock trial completed." in experiments


def test_decisions_detail_then_one_checkbox_per_open_choice(status, checkpoint):
    choices = """Recruitment is on hold.

### P4 · Can wait · Choose the report format

The report depends on P2. A table is shorter. A plot shows variation.

### D7 · Do next · Choose a reviewer

The review follows P2.

### P2 · Do first · Confirm the review budget

See the [guide](decisions.md#d1--guide). Choose a cap or defer the trial."""
    checkpoint = checkpoint.replace("Allocate time?", choices)
    text = status.render(checkpoint, RECORDS, "decisions", TODAY)
    assert text == status.render(checkpoint, RECORDS, "decisions", TODAY)
    details, todo = text.split("## Your to-do list")
    todo, assistant = todo.split("## What I can help with afterwards")
    assert "3 open decisions" in details and "1 blocking" in details
    assert details.index("| P2 |") < details.index("| D7 |") < details.index("| P4 |")
    assert details.index("### P2") < details.index("### D7") < details.index("### P4")
    assert "Choose a cap or defer" in details and "Recruitment is on hold." in details
    assert "(research/decisions.md#d1--guide)" in details
    assert "- [ ]" not in details
    assert [line for line in todo.splitlines() if line.startswith("- [")] == [
        "- [ ] P2: Confirm the review budget",
        "- [ ] D7: Choose a reviewer",
        "- [ ] P4: Choose the report format",
    ]
    assert assistant.count("- [ ]") == 1 and "Compare workloads." in assistant
    assert "P2: ___ · D7: ___ · P4: ___" in assistant
    assert text.count("Confirm hours.") == text.count("Decide scope.") == 1


def test_single_choice_omits_summary_table_and_empty_priorities(status, checkpoint):
    choice = "### P3 · Do next · Review the budget\n\nChoose a cap or wait."
    text = status.render(checkpoint.replace("Allocate time?", choice), RECORDS, "decisions", TODAY)
    assert "1 open decision · 0 blocking" in text and "| ID |" not in text
    assert "Do first" not in text and "Can wait" not in text
    assert text.count("- [ ] P3:") == 1
    assert "Suggested reply" in text and "[x]" not in text


@pytest.mark.parametrize("message", ["No open decisions.", "Decision records unavailable."])
def test_no_inferred_tasks_or_approvals(status, checkpoint, message):
    text = status.render(checkpoint.replace("Allocate time?", message), RECORDS, "decisions", TODAY)
    assert message in text and "Your to-do list" not in text and "Suggested reply" not in text


@pytest.mark.parametrize(
    "choices",
    [
        "### P1 · Do first · Confirm hours\n\nContext.\n\n### P1 · Can wait · Set cap\n\nWhy.",
        "### P1 · Done · Confirm hours\n\nContext.",
        "### P1 · Do first · Confirm hours",
        "### P1 · Do first · Choose scope\n\n- [x] Approved",
        "### P1 · Do next · Choose scope\n\n1. [ ] A\n2. [ ] B",
        "### P1 · Do next · Choose scope\n\n*   [X] Approved",
        "### P1 · Do first · Confirm hours\n\n[Evidence](decisions.md#missing)",
    ],
)
def test_invalid_decisions_withhold_even_unrelated_views(status, checkpoint, choices):
    with pytest.raises(ValueError):
        status.render(checkpoint.replace("Allocate time?", choices), RECORDS, "brief", TODAY)


def test_week_groups_dates_and_separates_current_work(status, checkpoint):
    checkpoint += "- 2026-12-23 · Another event.\n"
    text = status.render(checkpoint, RECORDS, "week", TODAY)
    assert "2026-12-17 to 2026-12-23" in text
    assert text.count("**2026-12-23**") == 1
    assert "Earlier week." not in text
    assert "First day." in text and "Last day." in text and "Another event." in text
    assert "Capacity is unknown." not in text
    assert "## Carrying over" in text and "- [ ] Confirm hours." in text


def test_week_marks_the_gap_since_review(status, checkpoint):
    text = status.render(checkpoint, RECORDS, "week", date(2026, 12, 25))
    assert "2026-12-19 to 2026-12-25" in text
    assert "Coverage ends on 2026-12-23" in text
    assert "Coverage ends" not in status.render(checkpoint, RECORDS, "week", TODAY)


@pytest.mark.parametrize("view", ["brief", "deep", "decisions", "experiments", "week"])
def test_stale_record_blocks_every_view(status, checkpoint, view):
    stale = {"research/decisions.md": RECORDS["research/decisions.md"] + "Changed\n"}
    with pytest.raises(
        ValueError, match="Reconcile research/current.md with: research/decisions.md"
    ):
        status.render(checkpoint, stale, view, TODAY)


@pytest.mark.parametrize(
    ("original", "replacement"),
    [
        ("## Agent", "## Next step"),
        ("## Question", "## Unknown"),
        ("Confirm hours.", ""),
        ("Compare workloads.", "- [x] Approved"),
        ("Confirm hours.", "- [ ] Approve"),
        ("d1--guide", "missing"),
        ("decisions.md#", "../unlisted.md#"),
        ("Reviewed: 2026-12-23", "Reviewed: 2026-12-24"),
        ("2026-12-23 · Last", "2026-12-24 · Last"),
    ],
)
def test_invalid_checkpoint_fails_even_in_other_views(status, checkpoint, original, replacement):
    with pytest.raises(ValueError):
        status.render(checkpoint.replace(original, replacement), RECORDS, "week", TODAY)


@pytest.mark.parametrize(
    "name",
    [
        "research/decisions.md",
        "docs/stages/05-source-eligibility.md",
        "docs/stages/09-publication.md",
        "research/public_blog.md",
        "research/track_a_v1_tables.md",
        "research/track_b_public_v1_tables.md",
    ],
)
def test_cli_withholds_stale_or_missing_records(tmp_path, status, checkpoint, name):
    root = tmp_path / "project"
    script = root / "scripts/research_status.py"
    script.parent.mkdir(parents=True)
    copyfile(status.__file__, script)
    for source in status.RECORDS:
        path = root / source
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(RECORDS.get(source, "Synthetic record\n"))

    def invoke(*args):
        return subprocess.run(
            [sys.executable, "-B", str(script), *args],
            cwd=tmp_path,
            capture_output=True,
            text=True,
            check=False,
        )

    marker = invoke("--evidence")
    assert marker.returncode == 0
    current = root / "research/current.md"
    assert not current.exists()
    initial = checkpoint.replace(status.evidence(RECORDS), marker.stdout.strip())
    current.write_text(initial.replace("2026-12-", "2020-12-"))
    before = current.read_bytes()
    assert "Confirm hours." in invoke().stdout
    assert invoke("unknown").returncode == 2
    record = root / name
    record.write_text("## D1 · Guide\nChanged in place\n")
    stale = invoke()
    assert stale.returncode == 1 and stale.stdout == ""
    assert name in stale.stderr
    record.unlink()
    missing = invoke("deep")
    assert missing.returncode == 1 and missing.stdout == ""
    assert current.read_bytes() == before


def test_read_refuses_symlinked_record_directory(tmp_path, status):
    (tmp_path / "research").symlink_to(tmp_path / "elsewhere", target_is_directory=True)
    with pytest.raises(ValueError, match="symlink"):
        status.read_record(tmp_path, "research/decisions.md")


def test_read_refuses_symlinked_record_file(tmp_path, status):
    record = tmp_path / "research/current.md"
    record.parent.mkdir()
    target = tmp_path / "other.md"
    target.write_text("Synthetic checkpoint")
    record.symlink_to(target)
    with pytest.raises(ValueError, match="symlink"):
        status.read_record(tmp_path, "research/current.md")
