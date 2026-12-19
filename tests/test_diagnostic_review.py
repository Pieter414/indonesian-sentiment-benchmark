import json
from copy import deepcopy
from datetime import date, timedelta
from pathlib import Path

import pytest
from typer.testing import CliRunner

from sentbench.artifacts import digest, write_json
from sentbench.cli import app
from sentbench.datasets.screening import REQUIRED
from sentbench.diagnostic import (
    ConstructionReview,
    FamilyAnswer,
    FamilySubmission,
    IndividualAnswer,
    IndividualSubmission,
    Inventory,
)


def key(n):
    return f"{n:016x}"


def inventory():
    def pair(n):
        return {
            register: {
                "id": key(i),
                "text": f"Synthetic comment {i}",
                "residual_differences": "Private writing note",
            }
            for register, i in (("formal", n), ("informal", n + 1))
        }

    return {
        "revision": "draft-2",
        "families": [
            {
                "scenario": {
                    "id": "scenario-X",
                    "group": "group-X",
                    "author": "writer",
                    "context": "Test platform",
                    "target": "Test target",
                    "event": "Test event",
                    "facts": "Private facts",
                    "failure": "Private outcome",
                    "stance": "negative",
                },
                "attempt": 2,
                "explicit": pair(1),
                "sarcastic": pair(3),
                "implicit": pair(5),
            }
        ],
        "controls": [
            {
                "id": key(n),
                "text": f"Synthetic comment {n}",
                "author": "control-writer",
                "group": "group-X" if n == 7 else "group-Y",
                "intended_register": register,
                "outcome": "Test success",
            }
            for n, register in ((7, "formal"), (8, "informal"), (9, "informal"))
        ],
    }


def review(**updates):
    inputs = {
        "inventory": inventory(),
        "sentiment_sha256": "a" * 64,
        "dispositions": {key(i): "negative" if i <= 6 else "positive" for i in range(1, 10)},
        "reviewers": ["A", "B"],
        "adjudicator": "C",
    }
    return ConstructionReview.model_validate_json(json.dumps(inputs | updates), strict=True)


def individuals(run, overrides=None):
    def answer(reviewer, item):
        n = int(item.id, 16)
        fields = {
            "id": item.id,
            "natural": "yes",
            "perceived_register": "formal" if n in (1, 3, 5, 7) else "informal",
            "sarcasm": "yes" if n in (3, 4) else "no",
            "surface_praise": "yes" if n in (3, 4, 7, 8, 9) else "no",
            "stated_failure": "yes" if n <= 6 else "no",
            "evaluation": "implicit" if n in (3, 5, 6) else "explicit",
            "rationale": "Synthetic individual explanation",
        }
        if reviewer == "B" and overrides:
            fields.update(overrides.get(n, {}))
        return IndividualAnswer(**fields)

    return tuple(
        IndividualSubmission(
            reviewer=p.reviewer,
            packet_id=p.packet_id,
            responses=tuple(answer(p.reviewer, item) for item in p.items),
        )
        for p in run.individual_packets()
    )


CHECKS = dict.fromkeys(("target", "event", "outcome", "stance", "facts"), "yes")


def families(run, first, **overrides):
    return tuple(
        FamilySubmission(
            reviewer=p.reviewer,
            packet_id=p.packet_id,
            responses=tuple(
                FamilyAnswer(
                    id=bundle.id,
                    checks=CHECKS | overrides if p.reviewer == "B" else CHECKS,
                    reasons={k: "Meaning changed" for k in overrides} if p.reviewer == "B" else {},
                )
                for bundle in p.items
            ),
        )
        for p in run.family_packets(first)
    )


def test_two_independent_construction_passes_disclose_only_the_assigned_texts():
    run = review()
    assert all(
        set(i.model_dump()) == {"id", "text", "group", "author"} for i in run.inventory.items
    )
    a, b = run.individual_packets()
    assert a.packet_id != b.packet_id
    assert a.items != b.items
    for packet in (a, b):
        assert set(packet.model_dump()) == {"reviewer", "packet_id", "items"}
        assert {row.id for row in packet.items} == {key(n) for n in range(1, 10)}
        assert all(set(row.model_dump()) == {"id", "text"} for row in packet.items)
    first = individuals(run)
    for packet in run.family_packets(first):
        (bundle,) = packet.items
        assert set(bundle.model_dump()) == {"id", "items"}
        assert {row.id for row in bundle.items} == {key(n) for n in range(1, 7)}
        assert all(set(row.model_dump()) == {"id", "text"} for row in bundle.items)
    second = families(run, first)
    result = run.close(first[::-1], second)
    assert result.reason_by_id == dict.fromkeys(key(i) for i in range(1, 10))
    assert result.summary["families"]["revised"] == 1
    assert result.summary["families"]["accepted"] == 1
    assert result.summary["controls"]["informal"]["accepted"] == 2
    assert result.summary["items"]["accepted"] == 9


def test_invalid_authoring_never_reaches_review():
    missing = inventory()
    del missing["families"][0]["implicit"]["formal"]
    repeated = inventory()
    repeated["controls"][0]["id"] = key(2)
    paraphrase = inventory()
    paraphrase["controls"][0]["text"] = "  SYNTHETIC  comment 3  "
    nonopaque = inventory()
    nonopaque["controls"][0]["id"] = "positive_formal"
    duplicate = inventory()
    duplicate["families"].append(deepcopy(duplicate["families"][0]))
    rehearsal = inventory() | {"benchmark_eligible": False}
    for invalid in (missing, repeated, paraphrase, nonopaque, duplicate, rehearsal):
        with pytest.raises(ValueError):
            Inventory.model_validate_json(json.dumps(invalid), strict=True)


@pytest.mark.parametrize(
    "invalid",
    [
        {"reviewers": ["A", "A"]},
        {"reviewers": ["control-writer", "A"]},
        {"reviewers": ["A", "writer"]},
        {"adjudicator": "B"},
        {"dispositions": {}},
        {"sentiment_sha256": ""},
    ],
)
def test_lock_and_role_gates(invalid):
    with pytest.raises(ValueError):
        review(**invalid)


def test_incomplete_or_stale_responses_block_disclosure_and_closeout():
    run = review()
    a, b = first = individuals(run)
    second = families(run, first)
    for invalid in (
        (a,),
        (a, a),
        (a, b.model_copy(update={"responses": b.responses[:-1]})),
        (a, b.model_copy(update={"responses": (*b.responses, b.responses[-1])})),
        (a, b.model_copy(update={"packet_id": a.packet_id})),
    ):
        with pytest.raises(ValueError):
            run.family_packets(invalid)
    changed = inventory()
    changed["families"][0]["explicit"]["formal"]["text"] = "New wording"
    for stale in (
        review(inventory=changed),
        review(inventory=inventory() | {"revision": "draft-3"}),
        review(sentiment_sha256="f" * 64),
        review(dispositions=run.dispositions | {key(1): None}),
    ):
        with pytest.raises(ValueError):
            stale.family_packets(first)
    with pytest.raises(ValueError):
        run.close(individuals(run, {2: {"rationale": "Changed"}}), second)
    with pytest.raises(ValueError):
        run.close(first, second[:1])
    with pytest.raises(ValueError):
        run.close(first, (second[0], second[1].model_copy(update={"responses": ()})))


@pytest.mark.parametrize(
    ("n", "field", "value"),
    [
        (1, "natural", "uncertain"),
        (2, "perceived_register", "formal"),
        (3, "stated_failure", "no"),
        (4, "surface_praise", "uncertain"),
        (5, "sarcasm", "yes"),
        (6, "evaluation", "explicit"),
    ],
)
def test_one_validator_can_exclude_the_complete_family_but_not_related_praise(n, field, value):
    run = review()
    first = individuals(run, {n: {field: value}})
    result = run.close(first, families(run, first))
    assert result.reason_by_id[key(n)] == "invalid_manipulation"
    assert result.findings[0].reviewer == "B"
    assert result.summary["items"]["by_reason"] == {
        "invalid_manipulation": 1,
        "incomplete_family": 5,
    }
    assert result.summary["families"]["rejected"] == 1
    assert result.summary["items"]["accepted"] == 3


def test_preserve_indeterminate_and_independent_control_losses():
    run = review(dispositions=review().dispositions | {key(2): None, key(3): "neutral"})
    first = individuals(run, {8: {"sarcasm": "yes"}})
    result = run.close(first, families(run, first))
    assert result.reason_by_id[key(2)] == "indeterminate"
    assert result.reason_by_id[key(3)] == result.reason_by_id[key(8)] == "invalid_manipulation"
    assert result.summary["families"]["by_reason"] == {"indeterminate": 1}
    assert result.summary["controls"]["informal"]["accepted"] == 1
    assert result.summary["items"]["accepted"] == 2
    run = review(dispositions=review().dispositions | {key(7): "negative"})
    first = individuals(run)
    result = run.close(first, families(run, first))
    assert result.summary["families"]["accepted"] == 1
    assert result.summary["items"]["accepted"] == 8


def test_family_equivalence_requires_reasons_and_both_reviewers():
    with pytest.raises(ValueError):
        FamilyAnswer(id="f" * 64, checks=CHECKS | {"stance": "no"}, reasons={})
    run = review()
    first = individuals(run)
    result = run.close(first, families(run, first, facts="uncertain"))
    assert result.summary["families"]["accepted"] == 0
    assert result.summary["items"]["accepted"] == 3
    assert [(f.check, f.reviewer) for f in result.findings] == [("facts", "B")]


def test_diagnostic_cli_locks_each_pass_and_withholds_short_support():
    folder = Path("private/stage5/construction")
    folder.mkdir(parents=True)

    def put(name, value):
        write_json(folder / f"{name}.json", value)

    def get(name):
        return json.loads((folder / f"{name}.json").read_bytes())

    def invoke(step):
        args = ["stage5", "--run", "construction", "--collection", "diagnostic", "--step", step]
        result = CliRunner().invoke(app, args, catch_exceptions=False)
        assert result.exit_code == 0 and "Private" not in result.output
        return json.loads(result.output)

    put(
        "diagnostic-design",
        {
            "authorization": "fixture",
            "guide_decision": "fixture",
            "sampling_decision": "fixture",
            "assignment": {
                "reviewers": ["A", "B"],
                "adjudicator": "C",
                "guide_sha256": digest("fixture"),
                "revision": "test",
                "seed": 17,
                "languages": {r: ["id"] for r in "ABC"},
            },
            "max_attempt": 2,
            "min_families": 2,
            "review_due": (date.today() + timedelta(days=2)).isoformat(),
        },
    )
    drafts = inventory()
    family = drafts["families"][0]
    for condition, formal, informal in (
        (
            "explicit",
            "Saya kecewa karena alarm itu diam saat pukul enam.",
            "Kesal banget, jam enam alarmnya malah diam.",
        ),
        (
            "sarcastic",
            "Sungguh andal, pukul enam alarm itu tidak berbunyi.",
            "Mantap nih alarm, jam enam malah nggak bunyi.",
        ),
        (
            "implicit",
            "Untuk apa saya memasang alarm pukul enam jika saat itu tidak berbunyi?",
            "Buat apa pasang alarm jam enam kalau jam segitu malah diem?",
        ),
    ):
        family[condition]["formal"]["text"] = formal
        family[condition]["informal"]["text"] = informal
    complaints = {
        family[c][r]["text"]
        for c in ("explicit", "sarcastic", "implicit")
        for r in ("formal", "informal")
    }
    for i, control in enumerate(drafts["controls"]):
        control["text"] = f"Pujian {i}"
    for n in range(10, 15):
        drafts["controls"].append(
            {**drafts["controls"][-1], "id": key(n), "group": f"g{n}", "text": f"Pujian {n}"}
        )
    refs = {s: [{"id": f"ref_{s}", "text": s}] for s in REQUIRED}
    put(
        "drafts",
        {"inventory": drafts, "references": refs, "decisions": {}, "verification": "synthetic"},
    )
    assert invoke("frame")["excluded"] == 0
    assert invoke("packets")["items"] == 14
    put(
        "approval",
        {
            **get("packets/inventory"),
            "coordinator": "role",
            "date": date.today().isoformat(),
            "revision": "v1",
        },
    )
    for role in "AB":
        packet = get(f"packets/packet-{role}")
        assert "scenario" not in json.dumps(packet)
        answers = [
            {
                "id": i["id"],
                "label": "negative" if i["text"] in complaints else "positive",
                "explicitness": "explicit",
                "quotes": [],
                "rationale": "",
                "flags": [],
            }
            for i in packet["items"]
        ]
        put(
            f"submission-{role}",
            {
                "reviewer": role,
                "packet_id": packet["packet_id"],
                "active_ms": 12,
                "responses": answers,
            },
        )
    assert invoke("compare")["disagreements"] == 0
    put("resolution", {**get("compare/worksheet"), "active_ms": 0})
    assert invoke("resolve")["excluded"] == 0
    assert invoke("individual")["items"] == 14
    for role in "AB":
        packet = get(f"individual/packet-{role}")
        worksheet = get(f"individual/worksheet-{role}")
        assert [i["id"] for i in worksheet["responses"]] == [i["id"] for i in packet["items"]]
        assert all(i["perceived_register"] is None for i in worksheet["responses"])
        answers = []
        for item in packet["items"]:
            n = int(item["id"], 16)
            answers.append(
                {
                    "id": item["id"],
                    "natural": "yes",
                    "rationale": "fixture",
                    "perceived_register": "formal" if n in (1, 3, 5, 7) else "informal",
                    "sarcasm": "yes" if n in (3, 4) else "no",
                    "surface_praise": "yes" if n in (3, 4) or n > 6 else "no",
                    "stated_failure": "yes" if n <= 6 else "no",
                    "evaluation": "implicit" if n in (5, 6) else "explicit",
                }
            )
        put(
            f"individual-{role}",
            {"reviewer": role, "packet_id": packet["packet_id"], "responses": answers},
        )
    assert invoke("families")["families"] == 1
    for role in "AB":
        packet = get(f"families/packet-{role}")
        assert get(f"families/worksheet-{role}")["responses"][0]["checks"] == dict.fromkeys(CHECKS)
        put(
            f"family-{role}",
            {
                "reviewer": role,
                "packet_id": packet["packet_id"],
                "responses": [{"id": packet["items"][0]["id"], "checks": CHECKS, "reasons": {}}],
            },
        )
    summary = invoke("close")
    assert summary["items"]["accepted"] == 14 and not summary["supported"]
    assert invoke("close") == summary
    first = get("individual-A")
    first["responses"][0]["rationale"] = "altered"
    put("individual-A", first)
    with pytest.raises(ValueError, match="Changed families"):
        invoke("close")
