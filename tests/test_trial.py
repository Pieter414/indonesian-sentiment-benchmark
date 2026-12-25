import hashlib
import json
import runpy
from pathlib import Path

import pytest
from typer.testing import CliRunner

from sentbench import trial_ai, trial_provisional
from sentbench.artifacts import digest
from sentbench.cli import app
from sentbench.trial import (
    DESIGN,
    GUIDE_REVISION,
    GUIDE_SHA256,
    ROOT,
    analyze_trial,
    verify_trial_review,
)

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


def test_ai_can_freeze_early_but_comparison_requires_verified_humans(packets, monkeypatch):
    monkeypatch.setattr(trial_ai, "GUIDE", Path(__file__).resolve().parents[1] / trial_ai.GUIDE)
    humans = {p: p.read_bytes() for p in (A, B)}
    for p in humans:
        p.unlink()
    cli = CliRunner()
    prepared = cli.invoke(app, ["prepare-trial-ai"], catch_exceptions=False)
    assert prepared.exit_code == 0
    folders = json.loads(prepared.output)
    assert set(folders) == {"gpt-6.3-astra", "gpt-6.2-sol"}
    orders = []
    for model, directory in folders.items():
        folder = Path(directory)
        assert {p.name for p in folder.iterdir()} == {"packet.json", "instructions.md"}
        packet = json.loads((folder / "packet.json").read_bytes())
        assert packet["model"] == model
        assert set(packet) == {"model", "packet_id", "items", "output"}
        assert all(set(item) == {"id", "text"} for item in packet["items"])
        assert trial_ai.GUIDE.read_text() in (folder / "instructions.md").read_text()
        orders.append([item["id"] for item in packet["items"]])
        target = trial_ai.AI / "submissions" / packet["output"]
        export = {
            "packet_id": packet["packet_id"],
            "model": model,
            "responses": [
                dict(judgment("negative" if k == "trial-0" else "neutral"), id=k)
                for k in orders[-1]
            ],
        }
        target.write_text(json.dumps(export))
    assert orders[0] != orders[1]
    assert trial_ai.prepare() == folders
    for bad in (
        dict(export, packet_id="wrong"),
        dict(export, model="wrong"),
        dict(export, responses=export["responses"][:-1]),
        dict(export, responses=export["responses"][1:] + export["responses"][-1:]),
    ):
        target.write_text(json.dumps(bad))
        with pytest.raises(ValueError, match="Check schema"):
            trial_ai.freeze_exports()
    export["responses"][0]["quotes"] = ["invented"]
    target.write_text(json.dumps(export))
    with pytest.raises(ValueError, match="verbatim"):
        trial_ai.freeze_exports()
    export["responses"][0]["quotes"] = []
    target.write_text(json.dumps(export))
    frozen = cli.invoke(app, ["freeze-trial-ai"], catch_exceptions=False)
    assert frozen.exit_code == 0
    assert frozen.output.strip() == "Both AI exports verified and frozen."
    assert not OUTPUT.exists()
    with pytest.raises(ValueError, match="human adjudication"):
        trial_ai.compare()
    for p, raw in humans.items():
        p.write_bytes(raw)
    analyze_trial()
    with pytest.raises(ValueError, match="human adjudication"):
        trial_ai.compare()
    path = OUTPUT / "adjudication.json"
    cases = json.loads(path.read_bytes())
    for case in cases:
        case["decision"] = dict(judgment("neutral"), quotes=["Synthetic"], rationale="Test")
    path.write_text(json.dumps(cases))
    analyze_trial(verify=True)
    originals = {p: p.read_bytes() for p in OUTPUT.iterdir()}
    result = cli.invoke(app, ["annotate-trial-ai"], catch_exceptions=False)
    assert result.exit_code == 0
    assert all(s not in result.output for s in ("Synthetic", "trial-", "Private rationale"))
    scores = json.loads(result.output)["comparisons"]
    assert len(scores) == 7
    assert scores["gpt-6.3-astra vs gpt-6.2-sol"]["agreements"] == 60
    assert scores["gpt-6.2-sol vs final"]["paired"] == 46
    assert scores["gpt-6.3-astra vs A"]["agreements"] == 16
    assert trial_ai.compare() == json.loads(result.output)
    assert originals == {p: p.read_bytes() for p in OUTPUT.iterdir()}
    export["responses"][0]["rationale"] = "Changed"
    target.write_text(json.dumps(export))
    with pytest.raises(ValueError, match="changed after verification"):
        trial_ai.compare()
    (folder / "instructions.md").write_text("Changed")
    with pytest.raises(ValueError, match="packet changed"):
        trial_ai.prepare()


@pytest.fixture
def provisional_inputs(packets, monkeypatch):
    monkeypatch.setattr(trial_ai, "GUIDE", Path(__file__).resolve().parents[1] / trial_ai.GUIDE)
    A.unlink()
    for model, folder in trial_ai.prepare().items():
        packet = json.loads((Path(folder) / "packet.json").read_bytes())
        votes = {
            "trial-0": "neutral",
            "trial-1": "positive" if model == "gpt-6.3-astra" else "indeterminate",
            "trial-2": "positive",
            "trial-3": "neutral" if model == "gpt-6.3-astra" else "positive",
            "trial-46": "indeterminate",
        }
        export = {
            "model": model,
            "packet_id": packet["packet_id"],
            "responses": [
                dict(judgment(votes.get(i["id"], "negative")), id=i["id"]) for i in packet["items"]
            ],
        }
        (trial_ai.AI / "submissions" / packet["output"]).write_text(json.dumps(export))
    return trial_provisional.FOLDER


def test_provisional_freeze_preserves_votes_and_blinding(provisional_inputs):
    folder = provisional_inputs
    cli = CliRunner()
    with pytest.raises(ValueError, match="verified.json"):
        trial_provisional.freeze_provisional()
    trial_ai.freeze_exports()
    with pytest.raises(ValueError, match="freeze.json"):
        trial_provisional.freeze_provisional(verify=True)
    assert not folder.exists()
    original = B.read_bytes()
    result = cli.invoke(app, ["freeze-trial-provisional"], catch_exceptions=False)
    assert result.exit_code == 0
    assert json.loads(result.output) == {
        "trial": "P05a",
        "items": 60,
        "rule": "D18-v1",
        "benchmark_eligible": False,
    }
    rows = json.loads((folder / "labels.json").read_bytes())
    assert len({r["id"] for r in rows}) == 60
    assert [(r["status"], r["provisional_label"]) for r in rows[:4]] == [
        ("unanimous", "neutral"),
        ("human_plus_one", "positive"),
        ("models_only", None),
        ("three_distinct", None),
    ]
    assert rows[46]["status"] == "human_indeterminate"
    assert rows[46]["provisional_label"] is None
    assert rows[46]["votes"] == dict.fromkeys(["B", *trial_ai.MODELS.values()], "indeterminate")
    saved = {p: p.read_bytes() for p in folder.iterdir()}
    assert trial_provisional.freeze_provisional(verify=True) == json.loads(result.output)
    assert trial_provisional.freeze_provisional() == json.loads(result.output)
    assert not OUTPUT.exists() and not A.exists() and B.read_bytes() == original
    with pytest.raises(ValueError, match="human adjudication"):
        trial_ai.compare()
    B.write_bytes(original + b"\n")
    with pytest.raises(ValueError, match="changed"):
        trial_provisional.freeze_provisional()
    assert saved == {p: p.read_bytes() for p in folder.iterdir()}
    B.write_bytes(original)
    rows[2]["provisional_label"] = "positive"
    (folder / "labels.json").write_text(json.dumps(rows))
    with pytest.raises(ValueError, match="changed"):
        trial_provisional.freeze_provisional(verify=True)


def test_workload_only_needs_bound_timer(provisional_inputs):
    trial_ai.freeze_exports()
    trial_provisional.freeze_provisional()
    (provisional_inputs / "labels.json").unlink()
    script = Path(__file__).resolve().parents[1] / "scripts/trial_workload.py"
    workload = runpy.run_path(str(script))["workload"]
    assert workload() == {
        "trial_items": 60,
        "active_minutes": 2.0,
        "seconds_per_judgment": 2.0,
        "first_pass_person_hours_per_100_texts": [
            {"second_reviewer_time_ratio": 0.75, "person_hours": 0.1},
            {"second_reviewer_time_ratio": 1.0, "person_hours": 0.11},
            {"second_reviewer_time_ratio": 1.5, "person_hours": 0.14},
        ],
    }
    B.write_bytes(B.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="does not match"):
        workload()


def test_provisional_refuses_invalid_inputs(provisional_inputs):
    trial_ai.freeze_exports()
    raw = B.read_bytes()
    submission = json.loads(raw)
    submission["responses"].pop()
    B.write_text(json.dumps(submission))
    with pytest.raises(ValueError, match="exactly one response"):
        trial_provisional.freeze_provisional()
    B.write_bytes(raw)
    path = trial_ai.AI / "submissions" / "jawaban-P05a-Sol.json"
    export = json.loads(path.read_bytes())
    export["responses"][0]["rationale"] = "Changed"
    path.write_text(json.dumps(export))
    with pytest.raises(ValueError, match="changed after verification"):
        trial_provisional.freeze_provisional()
    assert not provisional_inputs.exists()


@pytest.mark.parametrize("missing", [A, B])
def test_missing_submission_blocks_both_reads(packets, missing, monkeypatch):
    missing.unlink()
    monkeypatch.setattr(Path, "read_bytes", lambda path: pytest.fail(f"Opened {path}"))
    with pytest.raises(ValueError, match="both final"):
        analyze_trial()
    assert not OUTPUT.exists()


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
    result = json.loads(verified.output)
    assert result["agreed_indeterminate"] == 14
    assert result["adjudicated_indeterminate"] == 1
    assert result["unresolved"] == 15
    assert result["unresolved_rate"] == 15 / 60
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
    assert summary["directions"]["A_negative"]["implicit_rate"] is None
    assert analyze_trial(verify=True)["adjudicated"] == 0
    review = OUTPUT / "review.json"
    review.write_text(
        json.dumps(
            dict(json.loads(review.read_bytes()), evidence_seconds=0, adjudication_seconds=0)
        )
    )
    result = verify_trial_review()
    assert result["implicit_inspected"] == 0
    assert result["issues"]["event_only"] == {"count": 0, "rate": None}


def test_evidence_review_includes_agreements_without_relabeling(packets):
    b = json.loads(B.read_bytes())
    for row in b["responses"]:
        if row["id"] in {"trial-15", "trial-3"}:
            row.update(explicitness="implicit", quotes=["Synthetic"], rationale="Private")
    B.write_text(json.dumps(b))
    with pytest.raises(ValueError, match="agreement first"):
        analyze_trial(verify=True)
    result = analyze_trial()
    assert result["directions"] == {
        "A_negative": {"count": 1, "rate": 1 / 60, "implicit": 0, "implicit_rate": 0},
        "B_negative": {"count": 1, "rate": 1 / 60, "implicit": 1, "implicit_rate": 1},
    }
    path = OUTPUT / "review.json"
    review = json.loads(path.read_bytes())
    assert review["implicit"] == {"A": {"trial-2": None}, "B": {"trial-3": None, "trial-15": None}}
    assert review["explicitness_notes"] == {"trial-2": None, "trial-3": None}
    with pytest.raises(ValueError, match="Verify human adjudication"):
        verify_trial_review()
    worksheet = OUTPUT / "adjudication.json"
    cases = json.loads(worksheet.read_bytes())
    assert all(c["id"] not in review["explicitness_notes"] for c in cases)
    for case in cases:
        case["decision"] = dict(judgment("neutral"), quotes=["Synthetic"], rationale="Test")
    worksheet.write_text(json.dumps(cases))
    analyze_trial(verify=True)
    sealed = (OUTPUT / "adjudicated.json").read_bytes()
    with pytest.raises(ValueError, match="Complete the evidence"):
        verify_trial_review()
    review.update(evidence_seconds=120, adjudication_seconds=90)
    review["explicitness_notes"] = dict.fromkeys(review["explicitness_notes"], "Private note")
    review["implicit"]["B"] = {"trial-15": [], "trial-3": ["event_only", "weak_rationale"]}
    review["implicit"]["A"] = {}
    path.write_text(json.dumps(review))
    with pytest.raises(ValueError, match="original paired"):
        verify_trial_review()
    review["implicit"]["A"]["trial-2"] = ["event_only", "event_only"]
    path.write_text(json.dumps(review))
    with pytest.raises(ValueError, match="repeat"):
        verify_trial_review()
    assert not (OUTPUT / "reviewed.json").exists()
    review["implicit"]["A"]["trial-2"] = ["event_only"]
    path.write_text(json.dumps(review))
    assert analyze_trial() == result
    verified = CliRunner().invoke(app, ["verify-trial-review"], catch_exceptions=False)
    assert verified.exit_code == 0
    assert all(s not in verified.output for s in ("trial-", "Synthetic", "Private"))
    report = json.loads(verified.output)
    assert report["implicit_inspected"] == 3 and report["with_issues"] == 2
    assert report["issues"]["event_only"] == {"count": 2, "rate": 2 / 3}
    assert report["explicitness_disagreements_reviewed"] == 2
    assert verify_trial_review() == report
    assert (OUTPUT / "adjudicated.json").read_bytes() == sealed
    review["explicitness_notes"]["trial-2"] = "Edited"
    path.write_text(json.dumps(review))
    with pytest.raises(ValueError, match="changed after verification"):
        verify_trial_review()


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
