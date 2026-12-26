"""Synthetic IGAR feasibility checks. This module has no real source adapter."""

import csv
import hashlib
import io
import stat
import zlib
from collections import Counter, defaultdict
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZIP_STORED, BadZipFile, ZipFile, ZipInfo

from pydantic import TypeAdapter

from ..artifacts import digest
from ..schemas import Name
from .audit import POLICY, normalize

VERSION = "igar-feasibility-v1"
APPS = ("A", "B", "C", "D", "E", "F")
RETRIEVAL = date(2025, 9, 15)
REVIEWS = ("demo/a.csv", "demo/b.csv")
MEMBERS = frozenset((*REVIEWS, "demo/notes.txt", "demo/derived.csv", "demo/translations.csv"))
DEMO_FILES = {
    "demo/a.csv": """app,date,text
A,2023-01-01,Bagus 😊
A,2023-01-15,Bagus 😊
A,2023-03-15,  BAGUS   😊
""".encode(),
    "demo/b.csv": "app,date,text\nB,2023-04-02,Ｂagus 😊\nB,2023-02-29,Bagus! 😊\n,,  \n".encode(),
    "demo/notes.txt": b"Synthetic fixture only.\n",
    "demo/derived.csv": b"Unused derived table.\n",
    "demo/translations.csv": b"Unused translations.\n",
}


def _calendar_date(value: str) -> date | None:
    if len(value) != 10:
        return None
    try:
        day = date.fromisoformat(value)
    except ValueError:
        return None
    return day if day.isoformat() == value else None


def _compare(rows: int, limit: int) -> str:
    if rows == limit:
        return "equal"
    return "below" if rows < limit else "above"


def _repeats(counts: Counter[bytes]) -> dict[str, int]:
    return {
        "distinct": len(counts),
        "repeated_groups": sum(n > 1 for n in counts.values()),
        "excess_rows": counts.total() - len(counts),
    }


@dataclass
class _Counts:
    rows: int = 0
    missing: int = 0
    invalid: int = 0
    after_retrieval: int = 0
    months: Counter[date] = field(default_factory=Counter)
    exact: Counter[bytes] = field(default_factory=Counter)
    normalized: Counter[bytes] = field(default_factory=Counter)

    def report(self) -> dict:
        first, last, gaps = None, None, None
        if self.months:
            start, end = min(self.months), max(self.months)
            first, last = start.isoformat()[:7], end.isoformat()[:7]
            span = 12 * (end.year - start.year) + end.month - start.month + 1
            gaps = span - len(self.months)
        return {
            "rows": self.rows,
            "blank_text_rows": self.rows - self.exact.total(),
            "dates": {
                "valid": self.months.total(),
                "missing": self.missing,
                "invalid": self.invalid,
                "first_month": first,
                "last_month": last,
                "missing_months": gaps,
                "before_2012": sum(n for m, n in self.months.items() if m.year < 2012),
                "after_2023_03": sum(n for m, n in self.months.items() if m > date(2023, 3, 1)),
                "after_retrieval": self.after_retrieval,
            },
            "exact": _repeats(self.exact),
            "normalized": _repeats(self.normalized),
        }


def _cross_app(groups: Iterable[Counter[bytes]]) -> int:
    occurrences = Counter(key for group in groups for key in group)
    return sum(n > 1 for n in occurrences.values())


def summarize(rows: Iterable[tuple[str, str, str]]) -> dict:
    """Count wording and calendar coverage without retaining review records."""
    total = _Counts()
    apps = defaultdict(_Counts)
    for app, raw_date, text in rows:
        if app and app not in APPS:
            raise ValueError("Unknown synthetic app code")
        day = _calendar_date(raw_date)
        normalized = normalize(text)
        if normalized:
            raw_key = hashlib.sha256(text.encode()).digest()
            normalized_key = hashlib.sha256(normalized.encode()).digest()
        buckets = (total, apps[app]) if app else (total,)
        for bucket in buckets:
            bucket.rows += 1
            if day:
                bucket.months[day.replace(day=1)] += 1
                bucket.after_retrieval += day > RETRIEVAL
            elif raw_date.strip():
                bucket.invalid += 1
            else:
                bucket.missing += 1
            if normalized:
                bucket.exact[raw_key] += 1
                bucket.normalized[normalized_key] += 1

    if not total.rows:
        raise ValueError("No synthetic review records")
    by_app = {}
    for code, counts in sorted(apps.items()):
        by_app[code] = counts.report()
        by_app[code]["limit_comparison"] = {
            str(limit): _compare(counts.rows, limit) for limit in (100_000, 200_000)
        }
    return {
        "version": VERSION,
        "population": "synthetic",
        "linkage_fields": [],
        "grouping": "unresolved",
        "independence": "unverified",
        "eligibility": "pending",
        "absent_apps": [app for app in APPS if app not in apps],
        "missing_app_rows": total.rows - sum(c.rows for c in apps.values()),
        "overall": total.report(),
        "by_app": by_app,
        "cross_app_groups": {
            "exact": _cross_app(c.exact for c in apps.values()),
            "normalized": _cross_app(c.normalized for c in apps.values()),
        },
    }


def _verify(archive: ZipFile, expected: dict[str, tuple[int, str]]) -> None:
    members = archive.infolist()
    if (
        expected.keys() != MEMBERS
        or len(members) != len(MEMBERS)
        or {info.filename for info in members} != MEMBERS
    ):
        raise ValueError("Unexpected synthetic archive layout")
    for info in members:
        size, checksum = expected[info.filename]
        if (
            info.orig_filename != info.filename
            or info.flag_bits & 1
            or info.external_attr & 0x10
            or stat.S_IFMT(info.external_attr >> 16) not in (0, stat.S_IFREG)
            or info.compress_type not in (ZIP_STORED, ZIP_DEFLATED)
            or info.file_size != size
        ):
            raise ValueError("Invalid synthetic archive member")
        with archive.open(info) as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != checksum:
                raise ValueError("Changed synthetic archive member")


def _reviews(archive: ZipFile) -> Iterator[tuple[str, str, str]]:
    for name in REVIEWS:
        with archive.open(name) as stream, io.TextIOWrapper(stream, "utf-8", newline="") as source:
            rows = csv.reader(source, strict=True)
            if next(rows, None) != ["app", "date", "text"]:
                raise ValueError("Unexpected review header")
            for row in rows:
                if len(row) != 3 or any("\x00" in value for value in row):
                    raise ValueError("Invalid review record")
                yield row[0], row[1], row[2]


def audit_archive(payload: bytes, expected: dict[str, tuple[int, str]]) -> dict:
    """Validate the synthetic ZIP against a separately supplied manifest before parsing."""
    try:
        with ZipFile(io.BytesIO(payload)) as archive:
            _verify(archive, expected)
            try:
                return summarize(_reviews(archive))
            except (ValueError, csv.Error):
                raise ValueError("Invalid synthetic review input") from None
    except (BadZipFile, UnicodeError, EOFError, OSError, RuntimeError, zlib.error):
        raise ValueError("Invalid synthetic archive") from None


def _record_demo(run: str, inputs: str, report: dict) -> None:
    from ..fieldwork import record

    root = Path("private/igar")
    receipt = {
        "version": VERSION,
        "population": "synthetic",
        "manifest_sha256": inputs,
        "normalization": POLICY["normalization"],
        "unicode": POLICY["unicode"],
        "summary_sha256": digest(report),
    }
    try:
        key = TypeAdapter(Name).validate_python(run)
        if key.casefold() == "data" or root.parent.is_symlink() or root.is_symlink():
            raise ValueError
        root.mkdir(mode=0o700, parents=True, exist_ok=True)
        record(root, key, {"receipt": receipt, "summary": report}, create=True)
    except (OSError, ValueError, RecursionError):
        raise ValueError("Unsafe demo run or changed replay record") from None


def demo(run: str | None = None) -> dict:
    expected = {
        name: (len(body), hashlib.sha256(body).hexdigest()) for name, body in DEMO_FILES.items()
    }
    payload = io.BytesIO()
    with ZipFile(payload, "w") as archive:
        for name, body in DEMO_FILES.items():
            archive.writestr(ZipInfo(name), body)
    report = audit_archive(payload.getvalue(), expected)
    if run is not None:
        _record_demo(run, digest(expected), report)
    return report
