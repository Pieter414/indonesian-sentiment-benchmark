import hashlib
import json

import pytest
from typer.testing import CliRunner

from sentbench.artifacts import digest
from sentbench.cli import app
from sentbench.trial import DESIGN, GUIDE_REVISION, GUIDE_SHA256, ROOT, analyze_trial

OUTPUT = ROOT / "analysis"
A = ROOT / "jawaban-P05a-A.json"
B = ROOT / "jawaban-P05a-B.json"


def judgment(label):
    return {
        "label": label,
        "explicitness": "explicit" if label in ("positive", "negative") else None,
        "quotes": [],
        "flags": ["context_required"] if label == "indeterminate" else [],
        "rationale": "Private rationale" if label == "indeterminate" else "",
    }


@pytest.fixture
def packets():
    ROOT.mkdir(parents=True)
    categories = [name for name, count in DESIGN.items() for _ in range(count)]
    items = [
        {
            "id": f"trial-{i}",
            "text": f"Synthetic <é> {i}.",
            "category": category,
            "scenario": str(i),
        }
        for i, category in enumerate(categories)
    ]
    manifest = {
        "trial": "P05a",
        "guide_version": "0.1",
        "guide_revision": GUIDE_REVISION,
        "guide_sha256": GUIDE_SHA256,
        "inventory_sha256": digest(items),
        "id_seed": 1,
        "items": items,
        "assignments": {},
        "minimum_position_gap": 12,
        "order_method": "synthetic",
        "template_sha256": "",
        "renderer_sha256": "",
        "manuscript_sha256": "",
    }
    labels = ["negative"] * 15 + ["neutral"] * 15 + ["positive"] * 15 + ["indeterminate"] * 15
    changes = {0: "neutral", 1: "positive", 15: "negative", 30: "indeterminate", 45: "positive"}
    for reviewer, path in (("A", A), ("B", B)):
        order = list(range(60)) if reviewer == "A" else list(reversed(range(60)))
        meta = {
            "trial": "P05a",
            "reviewer": reviewer,
            "guide_revision": GUIDE_REVISION,
            "inventory_sha256": manifest["inventory_sha256"],
        }
        packet = {
            **meta,
            "items": [{"id": items[i]["id"], "text": items[i]["text"]} for i in order],
        }
        encoded = json.dumps(packet, ensure_ascii=False).replace("<", "\\u003c")
        packet_id = hashlib.sha256(encoded.encode()).hexdigest()
        manifest["assignments"][reviewer] = {
            "seed": 1,
            "order": [items[i]["id"] for i in order],
            "packet_id": packet_id,
            "file": "",
            "sha256": "",
        }
        responses = []
        for i in order:
            label = changes.get(i, labels[i]) if reviewer == "B" else labels[i]
            response = {"id": items[i]["id"], **judgment(label)}
            if i == 2 and reviewer == "A":
                response.update(
                    explicitness="implicit", quotes=["<é>", "2."], rationale="Private rationale"
                )
            responses.append(response)
        path.write_text(
            json.dumps(
                {**meta, "responses": responses, "packet_id": packet_id, "active_ms": 120000}
            )
        )
    (ROOT / "manifest.json").write_text(json.dumps(manifest))
    return manifest


def test_aggregate_agreement_and_separate_adjudication(packets):
    originals = {p: p.read_bytes() for p in (A, B)}
    cli = CliRunner()
    result = cli.invoke(app, ["analyze-trial"], catch_exceptions=False)
    assert result.exit_code == 0
    assert all(
        value not in result.output
        for value in ("trial-", "Synthetic", "Private rationale", "packet_id")
    )
    summary = json.loads(result.output)
    assert summary["raw_agreement"] == 55 / 60
    assert summary["cohen_kappa"] == pytest.approx(40 / 45)
    assert summary["matrix_A_rows_B_columns"]["negative"]["positive"] == 1
    assert summary["matrix_A_rows_B_columns"]["indeterminate"]["indeterminate"] == 14
    assert summary["neutral_negative"] == 2
    assert summary["explicitness_both_polar"] == {
        "agreements": 27,
        "paired": 28,
        "raw_agreement": 27 / 28,
    }
    assert summary["by_construction_category"]["Evaluasi tersurat"]["raw_agreement"] == 6 / 8
    assert summary["reviewers"]["B"]["mean_seconds_per_item"] == 2
    assert summary["reviewers"]["A"]["labels"]["indeterminate"] == 15
    assert summary["reviewers"]["A"]["indeterminate_rate"] == 0.25
    assert summary["reviewers"]["A"]["implicit"] == 1
    evidence = json.loads((OUTPUT / "paired.json").read_bytes())
    assert len(evidence) == 60
    assert evidence[2]["A"]["quotes"] == ["<é>", "2."]
    assert evidence[2]["B"]["explicitness"] == "explicit"
    path = OUTPUT / "adjudication.json"
    cases = json.loads(path.read_bytes())
    assert len(cases) == 5
    with pytest.raises(ValueError, match="case 1"):
        analyze_trial(verify=True)
    for case in cases:
        case["decision"] = {
            **judgment("neutral"),
            "quotes": ["Synthetic"],
            "rationale": "Observation",
        }
    cases[0]["decision"].update(label="indeterminate", flags=["ambiguous"])
    path.write_text(json.dumps(cases))
    assert analyze_trial() == summary
    verified = cli.invoke(app, ["analyze-trial", "--verify"], catch_exceptions=False)
    assert json.loads(verified.output)["unresolved"] == 15
    assert json.loads((OUTPUT / "summary.json").read_bytes()) == summary
    assert all(path.read_bytes() == raw for path, raw in originals.items())
    cases[0]["decision"]["label"] = "negative"
    cases[0]["decision"]["explicitness"] = "explicit"
    path.write_text(json.dumps(cases))
    with pytest.raises(ValueError, match="changed after verification"):
        analyze_trial(verify=True)
    cases[0]["A"]["label"] = "neutral"
    path.write_text(json.dumps(cases))
    with pytest.raises(ValueError, match="Only edit"):
        analyze_trial(verify=True)


def test_all_neutral_does_not_invent_kappa_or_explicitness_agreement(packets):
    for path in (A, B):
        export = json.loads(path.read_bytes())
        for response in export["responses"]:
            response.update(judgment("neutral"))
        path.write_text(json.dumps(export))
    summary = analyze_trial()
    assert summary["cohen_kappa"] is None and summary["raw_agreement"] == 1
    assert summary["explicitness_both_polar"]["raw_agreement"] is None
    assert analyze_trial(verify=True)["adjudicated"] == 0


@pytest.mark.parametrize(
    "error",
    [
        "missing",
        "draft",
        "same_reviewer",
        "duplicate",
        "wrong_guide",
        "changed_inventory",
        "order",
        "quote",
        "reason",
        "flag",
        "explicitness",
        "time",
    ],
)
def test_reject_invalid_pair_before_writing_any_result(packets, error):
    export = json.loads(A.read_bytes())
    rows = export["responses"]
    if error == "missing":
        B.unlink()
    elif error == "draft":
        export = {"answers": rows}
    elif error == "same_reviewer":
        export = json.loads(B.read_bytes())
    elif error == "duplicate":
        rows[0]["id"] = rows[1]["id"]
    elif error == "wrong_guide":
        export["guide_revision"] = "stale"
    elif error == "changed_inventory":
        packets["items"][0]["text"] = "Changed"
    elif error == "order":
        packets["assignments"]["A"]["order"].reverse()
    elif error == "quote":
        rows[2]["quotes"] = ["not in text"]
    elif error == "reason":
        rows[2]["rationale"] = " "
    elif error == "flag":
        rows[59]["flags"] = []
    elif error == "explicitness":
        rows[0]["explicitness"] = None
    else:
        export["active_ms"] = -1
    (ROOT / "manifest.json").write_text(json.dumps(packets))
    A.write_text(json.dumps(export))
    with pytest.raises(ValueError) as exc:
        analyze_trial()
    assert "Private rationale" not in str(exc.value)
    assert not OUTPUT.exists()


def test_first_submissions_bound_to_report(packets):
    analyze_trial()
    original = (OUTPUT / "summary.json").read_bytes()
    export = json.loads(A.read_bytes())
    export["responses"][2]["rationale"] = "rewritten"
    A.write_text(json.dumps(export))
    with pytest.raises(ValueError, match="originals"):
        analyze_trial()
    assert (OUTPUT / "summary.json").read_bytes() == original
