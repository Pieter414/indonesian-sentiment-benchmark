"""Private, label-blind candidate retrieval for unmatched NusaX families."""

import json
from collections import Counter, defaultdict
from heapq import nsmallest
from pathlib import Path

from pydantic import Field

from ..artifacts import digest, write_json
from ..schemas import Contract
from .audit import MIN_LENGTH, THRESHOLD, Audit, normalize, trigrams
from .public import ROOT, Record
from .stage4 import replay_public

VERSION = "nusax-map-v1"
LIMIT = 5


def compact(text: str) -> str:
    return "".join(c for c in text if c.isalnum())


class SourceIndex:
    """Index all SmSA splits, retaining duplicate identities under each normalized text."""

    def __init__(self, rows: list[Record]):
        self.rows = defaultdict(list)
        self.lengths = {}
        self.postings = defaultdict(list)
        self.compact = defaultdict(list)
        for row in rows:
            if row.source == "smsa":
                self.rows[normalize(row.text)].append(row)
        for text in sorted(self.rows):
            grams = trigrams(text)
            self.lengths[text] = len(grams)
            for gram in grams:
                self.postings[gram].append(text)
            if key := compact(text):
                self.compact[key].append(text)

    def shortlist(self, query: str) -> tuple[str, list[dict]]:
        text = normalize(query)
        grams = trigrams(text)
        hits = Counter(t for g in grams for t in self.postings.get(g, ()))
        scores = {t: n / (len(grams) + self.lengths[t] - n) for t, n in hits.items()}
        best = max((score for t, score in scores.items() if len(t) >= MIN_LENGTH), default=0.0)
        if len(text) < MIN_LENGTH:
            band = "short_query"
        elif best >= THRESHOLD / 100:
            band = "at_or_above_cutoff"
        elif best >= 0.80:
            band = "80_to_85"
        elif best >= 0.70:
            band = "70_to_80"
        elif best >= 0.50:
            band = "50_to_70"
        else:
            band = "below_50"
        ranked = nsmallest(LIMIT, scores, key=lambda t: (-scores[t], t))
        same_characters = self.compact.get(compact(text), ())
        candidates = []
        for match in dict.fromkeys([*ranked, *same_characters]):
            rows = sorted(self.rows[match], key=lambda row: row.example_id)
            ids = [row.example_id for row in rows]
            candidates.append(
                {
                    "key": digest(ids),
                    "ids": ids,
                    "text": rows[0].text,
                    "score": scores.get(match, 0.0),
                    "compact": match in same_characters,
                    "short": min(len(match), len(text)) < MIN_LENGTH,
                }
            )
        return band, candidates


def make_queue(result: Audit) -> dict:
    index = SourceIndex(result.official)
    items = []
    for key, family in sorted(result.unmatched.items()):
        texts = {r.language: r.text for r in family}
        band, candidates = index.shortlist(texts["ind"])
        items.append(
            {
                "key": key,
                "split": family[0].split,
                "texts": texts,
                "band": band,
                "candidates": candidates,
            }
        )
    payload = {
        "schema": VERSION,
        "threshold": THRESHOLD,
        "audit": digest(result.review.model_dump()),
        "items": items,
    }
    return {**payload, "queue": digest(payload)}


class Answer(Contract):
    choice: str
    note: str = Field(max_length=2000)


class LinkReview(Contract):
    queue: str
    answers: dict[str, Answer]


def validate_review(queue: dict, review: LinkReview) -> None:
    if review.queue != queue["queue"] or review.answers.keys() != {
        i["key"] for i in queue["items"]
    }:
        raise ValueError("Review belongs to a different queue or is missing families")
    for item in queue["items"]:
        choice = review.answers[item["key"]].choice
        if choice not in ("pending", "none", "unsure") and not any(
            c["key"] == choice for c in item["candidates"]
        ):
            raise ValueError("Selection outside this family's candidate list")


def review_counts(queue: dict, review: LinkReview) -> dict:
    validate_review(queue, review)
    counts = Counter()
    by_band = defaultdict(Counter)
    selected = []
    for item in queue["items"]:
        choice = review.answers[item["key"]].choice
        if choice in ("pending", "none", "unsure"):
            outcome = choice
        else:
            selected.append(next(c for c in item["candidates"] if c["key"] == choice))
            outcome = "proposed"
        counts[outcome] += 1
        by_band[item["band"]][outcome] += 1
    sources = Counter(c["key"] for c in selected)
    return {
        "totals": dict(counts),
        "by_best_eligible_band": dict(by_band),
        "proposed_in_80_to_85": sum(
            not c["short"] and 0.80 <= c["score"] < THRESHOLD / 100 for c in selected
        ),
        "proposals_with_duplicate_source_rows": sum(len(c["ids"]) > 1 for c in selected),
        "sources_proposed_by_multiple_families": sum(n > 1 for n in sources.values()),
    }


def map_nusax(run: str, verify: bool) -> tuple[Path, dict]:
    result = replay_public(run)
    if not result.unmatched:
        raise ValueError("No NusaX families with no_smsa_match in this run")
    queue = make_queue(result)
    items = queue["items"]
    directory = ROOT / "maps" / run
    summary = {
        "families": len(items),
        "by_split": dict(Counter(i["split"] for i in items)),
        "best_eligible_jaccard_percent": dict(Counter(i["band"] for i in items)),
        "same_alphanumeric_sequence": sum(
            any(c["compact"] for c in i["candidates"]) for i in items
        ),
        "empty_shortlist": sum(not i["candidates"] for i in items),
    }
    if verify:
        path = directory / "review.json"
        review = LinkReview.model_validate_json(path.read_bytes())
        summary["review"] = review_counts(queue, review)
    else:
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        path = directory / "queue.json"
        if path.exists():
            if json.loads(path.read_bytes()) != queue:
                raise ValueError("Existing queue differs; retain it with its original review")
        else:
            write_json(path, queue)
    return path, summary
