import json
from collections import Counter
from pathlib import Path
from string import ascii_lowercase

import pytest
from typer.testing import CliRunner

from sentbench.cli import app
from sentbench.datasets import stage4
from sentbench.datasets.linkage import map_nusax
from sentbench.datasets.public import Corpus, InputFile
from sentbench.datasets.top1 import miss_probability, validate_top1

ROOT = Path("private/stage4/maps/trial")
SAMPLE = ROOT / "top1/sample.json"
REVIEW = ROOT / "top1/top1-review.json"
RESULT = ROOT / "top1/result.json"


def synthetic_population():
    # Each query shares 21 distinct trigrams with its source and one with distractors.
    smsa = []
    nusax = ["id,text,label"]
    for i, length in enumerate([16] * 163 + [13] * 175 + [12] * 139 + [22] * 44):
        text = "abc" + "".join(chr(0xE000 + i) + c for c in ascii_lowercase[:length])
        smsa.append(f"{text}\tpositive")
        nusax.append(f"{i},{text[:23]},2")
    corpus = Corpus()
    corpus.add(InputFile("smsa", "train"), "\n".join(smsa).encode())
    corpus.add(InputFile("nusax", "test"), "\n".join(nusax).encode())
    return corpus


@pytest.fixture
def pilot(monkeypatch):
    corpus = synthetic_population()
    monkeypatch.setattr(stage4, "demo_corpus", lambda: corpus)
    stage4.build("trial", [], demo=True)
    path, _ = map_nusax("trial", False)
    queue = json.loads(path.read_bytes())
    remaining = Counter({"below_50": 1, "50_to_70": 12, "70_to_80": 15, "80_to_85": 12})
    answers = {}
    expected = {}
    for item in queue["items"]:
        band = item["band"]
        key = item["key"]
        top = item["candidates"][0]["key"]
        choice = "pending"
        if remaining[band]:
            remaining[band] -= 1
            choice = "none" if band == "below_50" else top
        elif band != "below_50":
            expected[key] = top
        answers[key] = {"choice": choice, "note": ""}
    (ROOT / "review.json").write_text(json.dumps({"queue": queue["queue"], "answers": answers}))
    return expected


def test_draw_is_minimal_blinded_repeatable_and_excludes_pilot(pilot):
    output = CliRunner().invoke(app, ["validate-nusax", "--run", "trial"], catch_exceptions=False)
    assert output.exit_code == 0
    manifest = json.loads((ROOT / "top1/assignments.json").read_bytes())
    assert len(manifest["assignments"]) == 438
    assert {k: v["source"] for k, v in manifest["assignments"].items()} == pilot
    assert manifest["design"]["min_errors"] == 22
    assert miss_probability(54) > 0.05 > miss_probability(55)
    assert float(miss_probability(55)) == pytest.approx(0.04828916426638655)
    saved = SAMPLE.read_bytes()
    items = json.loads(saved)["items"]
    assert len(items) == len({i["key"] for i in items}) == 55
    assert all(set(i) == {"key", "texts", "candidates"} for i in items)
    assert all(set(c) == {"key", "text"} for i in items for c in i["candidates"])
    assert any(i["candidates"][0]["key"] != pilot[i["key"]] for i in items)
    assert all(i["key"] not in output.output for i in items)
    validate_top1("trial", False)
    assert SAMPLE.read_bytes() == saved


def test_partial_wrong_queue_and_altered_draw_cannot_pass(pilot):
    validate_top1("trial", False)
    sample = json.loads(SAMPLE.read_bytes())
    answers = {i["key"]: {"choice": "pending", "note": ""} for i in sample["items"]}
    REVIEW.write_text(json.dumps({"queue": "wrong", "answers": answers}))
    with pytest.raises(ValueError, match="different queue"):
        validate_top1("trial", True)
    REVIEW.write_text(json.dumps({"queue": sample["queue"], "answers": answers}))
    with pytest.raises(ValueError, match="Incomplete"):
        validate_top1("trial", True)
    sample["items"].pop()
    SAMPLE.write_text(json.dumps(sample))
    with pytest.raises(ValueError, match="differ"):
        validate_top1("trial", True)
    with pytest.raises(ValueError, match="differ"):
        validate_top1("trial", False)
    assert not RESULT.exists()


@pytest.mark.parametrize("error", [None, "different_source", "none", "unsure"])
def test_one_disagreement_fails_and_cannot_be_regraded(pilot, error):
    validate_top1("trial", False)
    sample = json.loads(SAMPLE.read_bytes())
    answers = {i["key"]: {"choice": pilot[i["key"]], "note": ""} for i in sample["items"]}
    first = sample["items"][0]
    key = first["key"]
    if error == "different_source":
        answers[key]["choice"] = next(
            c["key"] for c in first["candidates"] if c["key"] != pilot[key]
        )
    elif error:
        answers[key]["choice"] = error
    REVIEW.write_text(json.dumps({"queue": sample["queue"], "answers": answers}))
    _, summary = validate_top1("trial", True)
    assert summary["decision"] == ("fail" if error else "pass")
    assert summary["errors"] == int(bool(error))
    assert summary["outcomes"] == ({"agree": 54, error: 1} if error else {"agree": 55})
    assert validate_top1("trial", True)[1] == summary
    answers[key]["choice"] = pilot[key] if error else "none"
    REVIEW.write_text(json.dumps({"queue": sample["queue"], "answers": answers}))
    with pytest.raises(ValueError, match="regrade"):
        validate_top1("trial", True)
    assert json.loads(RESULT.read_bytes())["summary"] == summary
    assert not (stage4.folder("trial") / "track_b.json").exists()
