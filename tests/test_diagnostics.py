import json
import runpy
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/check_diagnostics.py"
ROOT = Path("private/prep-p05d")


@pytest.fixture
def drafts():
    ROOT.mkdir(parents=True)
    revision = "P05d-rehearsal-v1"
    scenario = dict.fromkeys(("context", "target", "event", "facts", "failure", "control"), "test")
    scenario.update(id="s1", group="g1", stance="negative")
    plan = {
        "revision": revision,
        "benchmark_eligible": False,
        "origin": "test",
        "scenarios": [scenario],
    }
    (ROOT / "scenarios.json").write_text(json.dumps(plan))
    family = {"scenario": "s1"}
    for index, cell in enumerate(("explicit", "sarcastic", "implicit", "praise")):
        family[cell] = {
            "formal": {"id": f"a{index}", "text": f"private example {index}"},
            "informal": {
                "id": f"b{index}",
                "text": f"private {index}?" if index == 2 else f"private {index}",
            },
        }
    return {"revision": revision, "families": [family]}


def run(drafts):
    (ROOT / "drafts.json").write_text(json.dumps(drafts))
    runpy.run_path(str(SCRIPT), run_name="__main__")


def test_rehearsal_reports_only_aggregate_pairs(drafts, capsys):
    run(drafts)
    output = capsys.readouterr().out
    assert "private" not in output and "s1" not in output
    report = json.loads(output)
    assert report["benchmark_eligible"] is False
    assert report["complaint_texts"] == 6
    assert set(report["complaints"]) == {"explicit", "sarcastic", "implicit"}
    assert report["praise_controls"]["pairs"] == 1
    assert report["complaints"]["implicit"] == {
        "pairs": 1,
        "informal_minus_formal_words": {"-1": 1},
        "texts_with_question_mark": {"formal": 0, "informal": 1},
    }


@pytest.mark.parametrize("bad", ["cell", "control", "id", "text", "family", "revision", "key"])
def test_rehearsal_rejects_incomplete_or_duplicated_material(drafts, bad):
    family = drafts["families"][0]
    if bad == "cell":
        del family["implicit"]["informal"]
    elif bad == "control":
        del family["praise"]
    elif bad == "id":
        family["praise"]["formal"]["id"] = "b1"
    elif bad == "text":
        family["explicit"]["formal"]["text"] = "PRIVATE  example 1"
    elif bad == "family":
        drafts["families"].append(family)
    elif bad == "revision":
        drafts["revision"] = "other"
    else:
        path = ROOT / "scenarios.json"
        path.write_text('{"origin":"duplicate",' + path.read_text()[1:])
    with pytest.raises(SystemExit) as error:
        run(drafts)
    assert "private example" not in str(error.value)
