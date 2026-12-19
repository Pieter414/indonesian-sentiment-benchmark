"""Check only the excluded P05d writing rehearsal. No labels or predictions required."""

import json
from collections import Counter
from pathlib import Path
from typing import Literal

from pydantic import ValidationError

from sentbench.schemas import Contract, Name, Text
from sentbench.trial import read_private

ROOT = Path("private/prep-p05d")
CONDITIONS = ("explicit", "sarcastic", "implicit")
REGISTERS = ("formal", "informal")


class Scenario(Contract):
    id: Name
    group: Name
    context: Text
    target: Text
    event: Text
    facts: Text
    failure: Text
    stance: Literal["negative"]
    control: Text


class Plan(Contract):
    revision: Literal["P05d-rehearsal-v1"]
    benchmark_eligible: Literal[False]
    origin: Text
    scenarios: list[Scenario]


class Item(Contract):
    id: Name
    text: Text


class Pair(Contract):
    formal: Item
    informal: Item


class Family(Contract):
    scenario: Name
    explicit: Pair
    sarcastic: Pair
    implicit: Pair
    praise: Pair


class Drafts(Contract):
    revision: Text
    families: list[Family]


def unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate JSON key in rehearsal")
    return result


def check() -> dict:
    if ROOT.is_symlink() or ROOT.parent.is_symlink():
        raise ValueError("Expected private rehearsal directories without symlinks")
    try:
        plan = Plan.model_validate(
            json.loads(read_private(ROOT / "scenarios.json"), object_pairs_hook=unique_object),
            strict=True,
        )
        drafts = Drafts.model_validate(
            json.loads(read_private(ROOT / "drafts.json"), object_pairs_hook=unique_object),
            strict=True,
        )
    except ValidationError:
        raise ValueError("Check scenario fields, all six cells and both praise controls") from None
    ids = {s.id for s in plan.scenarios}
    if (
        not ids
        or len(ids) != len(plan.scenarios)
        or len(ids) != len(drafts.families)
        or ids != {f.scenario for f in drafts.families}
        or plan.revision != drafts.revision
    ):
        raise ValueError("Expected one family per registered scenario in this revision")
    seen_ids = set()
    seen_texts = set()
    summaries = {}
    for condition in (*CONDITIONS, "praise"):
        pairs = [getattr(f, condition) for f in drafts.families]
        lengths = {}
        questions = {}
        for register in REGISTERS:
            items = [getattr(p, register) for p in pairs]
            for item in items:
                normalized = " ".join(item.text.casefold().split())
                if item.id in seen_ids or normalized in seen_texts:
                    raise ValueError("Repeated item ID or wording across rehearsal texts")
                seen_ids.add(item.id)
                seen_texts.add(normalized)
            lengths[register] = [len(item.text.split()) for item in items]
            questions[register] = sum("?" in item.text for item in items)
        gaps = [i - f for i, f in zip(lengths["informal"], lengths["formal"], strict=True)]
        summaries[condition] = {
            "pairs": len(pairs),
            "informal_minus_formal_words": dict(sorted(Counter(gaps).items())),
            "texts_with_question_mark": questions,
        }
    return {
        "revision": plan.revision,
        "benchmark_eligible": False,
        "scenarios": len(ids),
        "declared_groups": len({s.group for s in plan.scenarios}),
        "complaint_texts": len(ids) * len(CONDITIONS) * len(REGISTERS),
        "complaints": {c: summaries[c] for c in CONDITIONS},
        "praise_controls": summaries["praise"],
    }


if __name__ == "__main__":
    try:
        print(json.dumps(check(), indent=2))
    except (ValueError, OSError) as error:
        raise SystemExit(str(error)) from None
