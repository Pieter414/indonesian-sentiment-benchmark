"""One fixed, blinded acceptance sample for the public01 lexical assignments."""

import json
from collections import Counter
from fractions import Fraction
from math import ceil, comb
from pathlib import Path
from random import Random
from tempfile import NamedTemporaryFile

from ..artifacts import digest
from .linkage import LinkReview, make_queue, review_counts, validate_review
from .public import ROOT
from .stage4 import replay_public

VERSION = "nusax-top1-v1"
SEED = 20261216
PILOT = {
    "50_to_70": {"proposed": 12, "pending": 151},
    "70_to_80": {"proposed": 15, "pending": 160},
    "80_to_85": {"proposed": 12, "pending": 127},
    "below_50": {"none": 1, "pending": 43},
}
POPULATION = sum(counts["pending"] for band, counts in PILOT.items() if band != "below_50")
ERROR_RATE = Fraction(5, 100)
ALPHA = Fraction(5, 100)
MIN_ERRORS = ceil(POPULATION * ERROR_RATE)


def miss_probability(size: int) -> Fraction:
    """Chance of drawing zero errors at the least adverse null population."""
    return Fraction(comb(POPULATION - MIN_ERRORS, size), comb(POPULATION, size))


SAMPLE_SIZE = next(n for n in range(1, POPULATION + 1) if miss_probability(n) <= ALPHA)


def prepare_sample(queue: dict, pilot: LinkReview) -> tuple[dict, dict]:
    if review_counts(queue, pilot)["by_best_eligible_band"] != PILOT:
        raise ValueError("Expected the original public01 pilot; check review.json before sampling")

    eligible = {
        i["key"]: i
        for i in queue["items"]
        if i["band"] != "below_50" and pilot.answers[i["key"]].choice == "pending"
    }
    assignments = {}
    for key, item in eligible.items():
        # The mapper orders normalized groups by descending score, then normalized text.
        best = next((c for c in item["candidates"] if not c["short"] and c["score"] >= 0.50), None)
        if best is None:
            raise ValueError("Missing length-eligible top match; cannot replace a family")
        assignments[key] = {"source": best["key"], "ids": best["ids"]}

    design = {
        "schema": VERSION,
        "seed": SEED,
        "population": POPULATION,
        "sample_size": SAMPLE_SIZE,
        "error_rate": float(ERROR_RATE),
        "alpha": float(ALPHA),
        "min_errors": MIN_ERRORS,
        "probability_zero_at_min_errors": float(miss_probability(SAMPLE_SIZE)),
    }
    manifest = {
        "design": design,
        "queue": queue["queue"],
        "pilot": digest(pilot.model_dump()),
        "assignments": assignments,
    }
    items = []
    for key in Random(SEED).sample(sorted(eligible), SAMPLE_SIZE):
        family = eligible[key]
        candidates = [{"key": c["key"], "text": c["text"]} for c in family["candidates"]]
        candidates.sort(key=lambda c: digest([VERSION, SEED, key, c["key"]]))
        items.append(
            {"key": key, "texts": {"ind": family["texts"]["ind"]}, "candidates": candidates}
        )
    sample = {"schema": VERSION, "queue": digest([manifest, items]), "items": items}
    return manifest, sample


def freeze(path: Path, content: dict) -> None:
    """Publish once, allowing an exact replay but never replacing a previous decision."""
    if not path.exists():
        with NamedTemporaryFile("w", dir=path.parent, encoding="utf-8") as tmp:
            json.dump(content, tmp, ensure_ascii=False, sort_keys=True, indent=2)
            tmp.flush()
            try:
                path.hardlink_to(tmp.name)
            except FileExistsError:
                pass
    if json.loads(path.read_bytes()) != content:
        raise ValueError(f"Frozen {path.name} differs from replay; do not redraw or regrade")


def validate_top1(run: str, verify: bool) -> tuple[Path, dict]:
    queue = make_queue(replay_public(run))
    directory = ROOT / "maps" / run
    pilot = LinkReview.model_validate_json((directory / "review.json").read_bytes())
    manifest, sample = prepare_sample(queue, pilot)
    root = directory / "top1"
    cases = root / "sample.json"
    assignments = root / "assignments.json"
    if not verify:
        root.mkdir(mode=0o700, parents=True, exist_ok=True)
        freeze(assignments, manifest)
        freeze(cases, sample)
        return cases, manifest["design"]

    if json.loads(assignments.read_bytes()) != manifest or json.loads(cases.read_bytes()) != sample:
        raise ValueError("Frozen assignments or blind sample differ from replay")
    review = LinkReview.model_validate_json((root / "top1-review.json").read_bytes())
    validate_review(sample, review)
    choices = {k: a.choice for k, a in review.answers.items()}
    if "pending" in choices.values():
        raise ValueError("Incomplete validation; finish every sampled family before scoring")
    counts = Counter()
    for key, choice in choices.items():
        if choice in ("none", "unsure"):
            counts[choice] += 1
        elif choice == manifest["assignments"][key]["source"]:
            counts["agree"] += 1
        else:
            counts["different_source"] += 1
    errors = SAMPLE_SIZE - counts["agree"]
    summary = {
        **manifest["design"],
        "outcomes": dict(counts),
        "errors": errors,
        "decision": "pass" if errors == 0 else "fail",
    }
    result = root / "result.json"
    freeze(result, {"sample": sample["queue"], "choices": digest(choices), "summary": summary})
    return result, summary
