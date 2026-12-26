import hashlib
import io
import json
import stat
from itertools import repeat
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import pytest
from typer.testing import CliRunner

from sentbench.cli import app
from sentbench.datasets import igar

ROWS = [
    ("A", "2023-01-01", "Bagus 😊"),
    ("A", "2023-01-15", "Bagus 😊"),
    ("A", "2023-03-15", "  BAGUS   😊"),
    ("B", "2023-04-02", "Ｂagus 😊"),
    ("B", "2023-02-29", "Bagus! 😊"),
    ("", "", "  "),
]


def fixture_files():
    return {
        "demo/a.csv": b'app,date,text\nA,2012-01-01,"example, with\nnewline"\n',
        "demo/b.csv": b'app,date,text\nB,2023-03-31,"example, with\nnewline"\n',
        "demo/notes.txt": b"INTEGRITY_ONLY",
        "demo/derived.csv": b"\xff\x00",
        "demo/translations.csv": b"app,date,text\nC,2022-01-01,IGNORED\n",
    }


def manifest(files):
    return {name: (len(body), hashlib.sha256(body).hexdigest()) for name, body in files.items()}


def archive(items):
    buf = io.BytesIO()
    with ZipFile(buf, "w", compression=ZIP_DEFLATED) as output:
        for name, body in items:
            output.writestr(name, body)
    return buf.getvalue()


def assert_demo(report):
    assert report["population"] == "synthetic"
    assert report["eligibility"] == "pending"
    assert report["linkage_fields"] == []
    assert report["grouping"] == "unresolved"
    assert report["independence"] == "unverified"
    assert report["absent_apps"] == ["C", "D", "E", "F"]
    assert report["missing_app_rows"] == 1
    assert report["overall"] == {
        "rows": 6,
        "blank_text_rows": 1,
        "dates": {
            "valid": 4,
            "missing": 1,
            "invalid": 1,
            "first_month": "2023-01",
            "last_month": "2023-04",
            "missing_months": 1,
            "before_2012": 0,
            "after_2023_03": 1,
            "after_retrieval": 0,
        },
        "exact": {"distinct": 4, "repeated_groups": 1, "excess_rows": 1},
        "normalized": {"distinct": 2, "repeated_groups": 1, "excess_rows": 3},
    }
    assert report["cross_app_groups"] == {"exact": 0, "normalized": 1}
    a, b = report["by_app"]["A"], report["by_app"]["B"]
    assert a["rows"] == 3 and b["rows"] == 2
    assert a["normalized"]["excess_rows"] == 2 and b["normalized"]["excess_rows"] == 0
    assert a["dates"]["missing_months"] == 1 and b["dates"]["missing_months"] == 0
    assert a["limit_comparison"] == {"100000": "below", "200000": "below"}


def test_counts_are_order_independent():
    report = igar.summarize(ROWS)
    assert_demo(report)
    assert igar.summarize(reversed(ROWS)) == report


def test_dates_gaps_and_retrieval_limits():
    days = [
        "2011-12-31",
        "2012-01-01",
        "2023-03-31",
        "2023-04-01",
        "2025-09-15",
        "2025-09-16",
        "20240229",
        "2024-W04-1",
        "01/02/2024",
        " ",
    ]
    report = igar.summarize(("C", day, "") for day in days)
    assert report["overall"]["dates"] == {
        "valid": 6,
        "missing": 1,
        "invalid": 3,
        "first_month": "2011-12",
        "last_month": "2025-09",
        "missing_months": 161,
        "before_2012": 1,
        "after_2023_03": 3,
        "after_retrieval": 1,
    }
    assert report["overall"]["exact"]["distinct"] == 0
    at_limit = igar.summarize(repeat(("F", "", ""), 200_000))["by_app"]["F"]
    assert at_limit["limit_comparison"] == {"100000": "above", "200000": "equal"}
    assert at_limit["dates"]["first_month"] is None
    assert at_limit["dates"]["last_month"] is None
    assert at_limit["dates"]["missing_months"] is None


def test_cross_app_groups_count_named_apps_once_and_preserve_emoji():
    rows = [(code, "", "ya") for code in ("A", "A", "B", "C", "")]
    rows += [("A", "", "ya 😊"), ("", "", "ya 😊"), ("B", "", "ya 🙂")]
    report = igar.summarize(rows)
    assert report["cross_app_groups"] == {"exact": 1, "normalized": 1}
    assert report["overall"]["normalized"] == {
        "distinct": 3,
        "repeated_groups": 2,
        "excess_rows": 5,
    }
    assert report["missing_app_rows"] == 2
    assert set(report["by_app"]) == {"A", "B", "C"}
    with pytest.raises(ValueError, match="No synthetic"):
        igar.summarize([])


def test_archive_streams_only_review_members_and_hides_input():
    files = fixture_files()
    report = igar.audit_archive(archive(reversed(files.items())), manifest(files))
    assert set(report["by_app"]) == {"A", "B"}
    assert report["overall"]["rows"] == 2
    assert report["cross_app_groups"] == {"exact": 1, "normalized": 1}
    output = json.dumps(report)
    assert all(key not in output for key in ["example", "IGNORED", "INTEGRITY_ONLY", "demo/"])
    assert hashlib.sha256(b"example, with\nnewline").hexdigest() not in output
    assert not Path("demo").exists()


@pytest.mark.parametrize("name", ["../SECRET", "/SECRET", "demo/dir/SECRET", "demo\\SECRET"])
def test_archive_rejects_unexpected_layout_even_with_matching_hashes(name):
    files = fixture_files()
    files[name] = files.pop("demo/a.csv")
    with pytest.raises(ValueError, match="archive") as exc:
        igar.audit_archive(archive(files.items()), manifest(files))
    assert "SECRET" not in str(exc.value)


def test_archive_rejects_incomplete_duplicate_symlink_and_corrupt_members():
    files = fixture_files()
    expected = manifest(files)
    items = list(files.items())
    link = ZipInfo("demo/notes.txt")
    link.external_attr = (stat.S_IFLNK | 0o777) << 16
    with pytest.warns(UserWarning, match="Duplicate name"):
        duplicate = archive([*items, items[0]])
    damaged = bytearray(archive(items))
    central_header = damaged.index(b"PK\x01\x02")
    encrypted = damaged.copy()
    encrypted[central_header + 8] |= 1
    damaged[central_header + 16] ^= 1
    for payload in [
        b"SECRET",
        archive(items[:-1]),
        duplicate,
        archive([(link if k == link.filename else k, v) for k, v in items]),
        bytes(damaged),
        bytes(encrypted),
    ]:
        with pytest.raises(ValueError, match="archive") as exc:
            igar.audit_archive(payload, expected)
        assert "SECRET" not in str(exc.value)


def test_archive_checks_all_sizes_and_hashes_before_parsing():
    files = fixture_files()
    files["demo/a.csv"] = b"invalid header"
    expected = manifest(files)
    for body in (b"short", b"INTEGRITY_ONLX"):
        files["demo/notes.txt"] = body
        with pytest.raises(ValueError, match="archive"):
            igar.audit_archive(archive(files.items()), expected)


@pytest.mark.parametrize(
    "body",
    [
        b"app,date,text,rating\nA,,SECRET,1",
        b"app,text,text\nA,,SECRET",
        b"app,date,text\nA,,SECRET,extra",
        b"app,date,text\nSECRET,",
        b"app,date,text\nSECRET,,text",
        b'app,date,text\nA,,"SECRET',
        b"app,date,text\nA,,SECRET\x00",
        b"app,date,text\nA,,SECRET\xff",
    ],
)
def test_archive_rejects_unsafe_records_without_disclosure(body):
    files = fixture_files()
    files["demo/b.csv"] = body
    with pytest.raises(ValueError, match="review") as exc:
        igar.audit_archive(archive(files.items()), manifest(files))
    assert "SECRET" not in str(exc.value)


def test_demo_is_deterministic_and_read_only_by_default():
    runner = CliRunner()
    result = runner.invoke(app, ["audit-igar", "--demo"], catch_exceptions=False)
    assert result.exit_code == 0
    assert_demo(json.loads(result.output))
    assert runner.invoke(app, ["audit-igar", "--demo"]).output == result.output
    assert not Path("private").exists()
    assert not Path("results").exists()
    assert not Path("demo").exists()


@pytest.mark.parametrize(
    "args",
    [
        [],
        ["--run", "SECRET"],
        ["--demo", "--archive", "SECRET"],
        ["--demo", "SECRET"],
        ["--demo", "--run", "../SECRET"],
        ["--demo", "--run", "data"],
        ["--demo", "--run", "SECRET;echo"],
    ],
)
def test_cli_refuses_unsupported_inputs_without_echoing_arguments(args):
    result = CliRunner().invoke(app, ["audit-igar", *args], catch_exceptions=False)
    assert result.exit_code != 0
    assert "SECRET" not in result.output and "population" not in result.output
    assert not Path("private").exists()


@pytest.mark.parametrize("changed", ["receipt.json", "summary.json"])
def test_replay_verifies_both_records_and_never_overwrites(changed):
    runner = CliRunner()
    args = ["audit-igar", "--demo", "--run", "preview"]
    result = runner.invoke(app, args, catch_exceptions=False)
    assert result.exit_code == 0
    root = Path("private/igar/preview")
    assert {p.name for p in root.iterdir()} == {"receipt.json", "summary.json"}
    assert json.loads((root / "summary.json").read_bytes()) == json.loads(result.output)
    before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in root.iterdir()}
    for body, _ in before.values():
        assert b"Bagus" not in body and b"2023-01-15" not in body
        assert hashlib.sha256("Bagus 😊".encode()).hexdigest().encode() not in body
    assert runner.invoke(app, args, catch_exceptions=False).output == result.output
    assert before == {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in root.iterdir()}
    (root / changed).write_text('{"SECRET":1}')
    failed = runner.invoke(app, args, catch_exceptions=False)
    assert failed.exit_code == 1 and "replay" in failed.output
    assert "SECRET" not in failed.output and "population" not in failed.output
    assert (root / changed).read_text() == '{"SECRET":1}'


def test_replay_detects_changed_inputs_even_if_aggregates_match(monkeypatch):
    original = igar.demo("preview")
    monkeypatch.setitem(igar.DEMO_FILES, "demo/notes.txt", b"Changed notes.")
    assert igar.demo() == original
    with pytest.raises(ValueError, match="replay"):
        igar.demo("preview")


@pytest.mark.parametrize("link", ["private", "private/igar", "private/igar/preview"])
def test_replay_rejects_linked_directories(link):
    target = Path("redirect")
    target.mkdir()
    path = Path(link)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.symlink_to(target.resolve(), target_is_directory=True)
    with pytest.raises(ValueError, match="Unsafe"):
        igar.demo("preview")
    assert not list(target.iterdir())
