"""Refresh the standalone review page from the synthetic Release 0 fixture."""

import argparse
import hashlib
import json
from pathlib import Path

from sentbench.datasets.validation import validate
from sentbench.registry import load_config
from sentbench.schemas import Dataset

SOURCE = Path("configs/datasets/release0.yaml")
PAGE = Path("docs/stages/03-review.html")
SITE = Path("dist/release0-review/index.html")
MARKER = '<script id="fixture" type="application/json">'


def fixture_json() -> str:
    dataset = load_config("datasets", "release0", Dataset)
    validate(dataset)
    manifest = dataset.manifest
    if manifest.population != "synthetic" or manifest.split != "smoke":
        raise ValueError("The static reviewer is only for the synthetic Release 0 smoke suite")
    cases = []
    for row in dataset.examples:
        if row.split != "smoke":
            raise ValueError("Unexpected split in the smoke fixture")
        cases.append(
            {
                "id": row.example_id,
                "text": row.text,
                "domain": row.domain,
                "language": row.language,
                "tags": row.phenomena,
                "pair": row.pair_id,
                "expected": row.label
                if row.annotation_status == "eligible"
                else manifest.expected_errors[row.example_id],
            }
        )
    payload = {
        "name": manifest.name,
        "version": manifest.version,
        "sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "cases": cases,
    }
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if the embedded cases are stale")
    args = parser.parse_args()
    html = PAGE.read_text(encoding="utf-8")
    before, embedded = html.split(MARKER)
    _, after = embedded.split("</script>", 1)
    updated = f"{before}{MARKER}\n{fixture_json()}\n</script>{after}"
    if args.check:
        if html != updated:
            raise SystemExit("Stale review page. Run uv run scripts/build_review.py")
        return
    if html != updated:
        PAGE.write_text(updated, encoding="utf-8")
    SITE.parent.mkdir(parents=True, exist_ok=True)
    SITE.write_text(updated, encoding="utf-8")
    print(f"Open {PAGE} directly or deploy {SITE.parent}/")


if __name__ == "__main__":
    main()
