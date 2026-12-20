import json
from hashlib import sha256
from pathlib import Path

import pytest

from sentbench import layer_review as review
from sentbench.schemas import Dataset, Example


def save(key, value):
    Path(f"{key}.json").write_text(json.dumps(value))


def read(key):
    return json.loads(Path(f"{key}.json").read_text())


@pytest.fixture
def plan():
    for guide in (review.GUIDE, review.QUESTION_GUIDE):
        guide.parent.mkdir(parents=True, exist_ok=True)
        guide.write_bytes((Path(__file__).resolve().parents[1] / guide).read_bytes())
    return {
        "assignment": {
            "guide_sha256": sha256(review.QUESTION_GUIDE.read_bytes()).hexdigest(),
            "revision": "synthetic",
            "seed": 17,
            "reviewers": ["first", "second"],
            "adjudicator": "third",
            "languages": {role: ["ind"] for role in ("first", "second", "third")},
        },
        "sources": {"smsa": {"authorization": "synthetic", "expires": "2099-01-01", "groups": 4}},
    }


@pytest.fixture
def official():
    texts = ["Buka jam berapa？", "Seperti dulu.", "Kok lambat sekali", "Lewati."]
    return {
        "smsa": Dataset(
            manifest={
                "name": "invented",
                "population": "synthetic",
                "task": "sentiment_binary",
                "version": "1",
                "source": "synthetic",
                "license": "invented",
                "split": "test",
            },
            examples=[
                Example(
                    example_id=f"example{i}",
                    source_group=f"group{i}",
                    split="test",
                    domain="synthetic",
                    platform="synthetic",
                    language="ind",
                    label="positive",
                    text=text,
                )
                for i, text in enumerate(texts)
            ],
        )
    }


def run(step, official, *, questions=True):
    folder = Path.cwd()
    plan = review.read_plan(folder, questions=questions)
    return review.review(folder, step, plan, official, questions=questions)


def packets(plan, official, *, questions=True):
    save("plan", plan)
    assert run("sample", official, questions=questions) == ({}, {"sampled": 4})
    clearance = read("sample/worksheet")
    clearance["coordinator"] = "coordinator"
    clearance["decisions"] = {
        row["id"]: "exclude" if row["text"] == "Lewati." else "safe" for row in read("sample/items")
    }
    save("clearance", clearance)
    assert run("packets", official, questions=questions)[1]["reviewable"] == 3


def answer(**changes):
    return {
        "sentiment": "neutral",
        "function": "information_request",
        "form": "genuine",
        "context": "sufficient",
        "reason": "Alasan pribadi",
        **changes,
    }


def test_question_review_and_adjudication(plan, official):
    packets(plan, official)
    rows = official["smsa"].examples
    direct, ambiguous, disputed, excluded = [review.item_id("smsa", row) for row in rows]
    seen = {direct, ambiguous, disputed, excluded}
    for slot in "AB":
        packet = read(f"packets/packet-{slot}")
        sheet = read(f"packets/worksheet-{slot}")
        for item in packet["items"]:
            assert set(item) == {"id", "text"} and item["text"] != "Lewati."
            assert item["id"] not in seen
            seen.add(item["id"])
            tags = sheet["answers"][item["id"]]
            assert tags == dict.fromkeys(["sentiment", "function", "form", "context"]) | {
                "features": {},
                "reason": "",
            }
            tags.update(answer())
            if item["text"] == rows[1].text:
                tags.update(
                    sentiment="indeterminate",
                    context="insufficient",
                    form="absent",
                    function="other",
                )
            if item["text"] == rows[2].text:
                tags.update(
                    sentiment="negative",
                    function="complaint",
                    form="genuine" if slot == "A" else "rhetorical",
                    features={"contrast": "no"} if slot == "A" else {},
                )
        save(f"answers-{slot}", sheet)

    empty, summary = run("compare", official)
    assert empty == {}
    assert summary["adjudication_required"] == 2
    assert summary["agreement_counts"] == {"sentiment": 3, "function": 3, "form": 2, "context": 3}
    assert set(read("compare/disputed")) == {ambiguous, disputed}
    resolution = read("compare/worksheet")
    for key, case in read("compare/disputed").items():
        assert all(vote["reason"] == "Alasan pribadi" for vote in case["votes"])
        resolution["decisions"][key] = case["votes"][0]
    decision = resolution["decisions"][disputed]
    decision.update(sentiment="positive", form="rhetorical")
    save("resolution", resolution)
    with pytest.raises(ValueError, match="agreed definite"):
        run("reviewed", official)
    decision["sentiment"] = "negative"
    save("resolution", resolution)
    final, summary = run("reviewed", official)
    assert set(final) == {direct, ambiguous, disputed}
    assert final[direct] == {
        "sentiment": "neutral",
        "function": "information_request",
        "form": "genuine",
        "context": "sufficient",
    }
    assert final[disputed]["form"] == "rhetorical" and final[disputed]["contrast"] == "no"
    assert final[ambiguous]["sentiment"] == "indeterminate"
    assert final[ambiguous]["context"] == "insufficient"
    assert summary["unresolved"] == 1
    assert all(isinstance(v, int | dict) for v in summary.values())
    assert "Alasan pribadi" not in json.dumps([summary, final])
    assert run("reviewed", official) == (final, summary)

    votes = read("answers-A")
    next(iter(votes["answers"].values()))["reason"] = "Alasan baru"
    save("answers-A", votes)
    with pytest.raises(ValueError, match="Changed compare"):
        run("reviewed", official)


def test_shared_uncertainty_can_be_resolved_without_relabeling(plan, official):
    packets(plan, official)
    for slot in "AB":
        sheet = read(f"packets/worksheet-{slot}")
        for item in read(f"packets/packet-{slot}")["items"]:
            tags = answer()
            if item["text"].startswith("Buka"):
                tags.update(sentiment="indeterminate", context="insufficient")
            elif item["text"].startswith("Seperti"):
                tags.update(sentiment="indeterminate")
            else:
                tags.update(function="uncertain", features={"contrast": "uncertain"})
            sheet["answers"][item["id"]] = tags
        save(f"answers-{slot}", sheet)
    assert run("compare", official)[1]["adjudication_required"] == 3
    resolution = read("compare/worksheet")
    for key, case in read("compare/disputed").items():
        tags = answer()
        if case["votes"][0]["features"]:
            tags.update(function="uncertain", features={"contrast": "uncertain"})
        resolution["decisions"][key] = tags
    save("resolution", resolution)
    final, summary = run("reviewed", official)
    assert summary["unresolved"] == 1
    assert all(tags["sentiment"] == "neutral" for tags in final.values())
    assert all(row.label == "positive" for row in official["smsa"].examples)


@pytest.mark.parametrize(
    "change",
    [
        {"context": "insufficient"},
        {"sentiment": "uncertain"},
        {"form": "yes"},
        {"function": "genuine"},
        {"features": {"question": "no"}},
        {"reason": " \t "},
    ],
)
def test_reject_invalid_votes(plan, official, change):
    packets(plan, official)
    sheet = read("packets/worksheet-A")
    sheet["answers"] = {key: answer(**change) for key in sheet["answers"]}
    save("answers-A", sheet)
    with pytest.raises(ValueError, match="Invalid private answers-A"):
        run("compare", official)


def test_optional_code_switching_needs_bilingual_reviewers(plan, official):
    packets(plan, official)
    for slot in "AB":
        sheet = read(f"packets/worksheet-{slot}")
        sheet["answers"] = {k: answer(features={"code_switching": "yes"}) for k in sheet["answers"]}
        save(f"answers-{slot}", sheet)
    with pytest.raises(ValueError, match="English coverage"):
        run("compare", official)


def test_group_quota_uses_normalized_text_and_fails_closed(plan, official):
    budget = plan["sources"]["smsa"]
    budget.update(groups=2, question_mark_groups=1)
    rows = official["smsa"].examples
    rows.append(rows[0].model_copy(update={"example_id": "duplicate"}))
    rows.append(
        rows[1].model_copy(update={"example_id": "foreign", "language": "eng", "text": "?"})
    )
    save("plan", plan)
    run("sample", official)
    items = read("sample/items")
    assert len({item["group"] for item in items}) == 2
    assert sum("？" in item["text"] for item in items) == 1
    assert all(item["text"] != "?" for item in items)
    budget["question_mark_groups"] = 2
    save("plan", plan)
    with pytest.raises(ValueError, match="Insufficient groups"):
        run("sample", official)
    budget["question_mark_groups"] = 3
    save("plan", plan)
    with pytest.raises(ValueError, match="Invalid private plan"):
        run("sample", official)
    with pytest.raises(ValueError, match="Invalid private plan"):
        run("sample", official, questions=False)


def test_default_draw_matches_legacy_even_when_labels_change(plan, official):
    plan["sources"]["smsa"]["groups"] = 2
    save("plan", plan)
    run("sample", official)
    expected = read("sample/items")
    legacy = Path("legacy")
    legacy.mkdir()
    plan["assignment"]["guide_sha256"] = sha256(review.GUIDE.read_bytes()).hexdigest()
    for languages in plan["assignment"]["languages"].values():
        languages.append("eng")
    save("legacy/plan", plan)
    rows = official["smsa"].examples
    rows[:] = [row.model_copy(update={"label": "negative"}) for row in reversed(rows)]
    review.review(legacy, "sample", review.read_plan(legacy), official)
    assert read("legacy/sample/items") == expected
    with pytest.raises(ValueError, match="Changed sample"):
        run("packets", official)


def test_mode_guide_and_language_checks(plan, official):
    save("plan", plan)
    with pytest.raises(ValueError, match="guide fingerprint"):
        run("sample", official, questions=False)
    with pytest.raises(ValueError, match="mode"):
        review.review(Path.cwd(), "sample", review.read_plan(Path.cwd(), questions=True), official)
    plan["assignment"]["languages"]["third"] = ["eng"]
    save("plan", plan)
    with pytest.raises(ValueError, match="Indonesian coverage"):
        run("sample", official)
    plan["sources"]["smsa"]["expires"] = "2000-01-01"
    save("plan", plan)
    with pytest.raises(ValueError, match="expired"):
        run("sample", official)


def test_legacy_worksheets_and_guide_are_unchanged(plan, official):
    plan["assignment"]["guide_sha256"] = (
        "3e985c077f49c59358cc39aade0bcab3b30c171dc94a2327c57701cff0940998"
    )
    for languages in plan["assignment"]["languages"].values():
        languages.append("eng")
    packets(plan, official, questions=False)
    for slot in "AB":
        sheet = read(f"packets/worksheet-{slot}")
        for tags in sheet["answers"].values():
            assert set(tags) == {"register", "features", "reason"}
            assert "question" in tags["features"]
            tags.update(register="formal", reason="Contoh")
            tags["features"] = dict.fromkeys(tags["features"], "no")
        save(f"answers-{slot}", sheet)
    assert run("compare", official, questions=False)[1]["agreement_counts"]["question"] == 3
    save("resolution", read("compare/worksheet"))
    final, summary = run("reviewed", official, questions=False)
    assert "review_sha256" in summary
    assert all(tags["question"] == "no" and "form" not in tags for tags in final.values())
