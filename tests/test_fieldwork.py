import itertools
import json
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pytest
from typer.testing import CliRunner

from sentbench import annotation as ann
from sentbench import benchmark
from sentbench import sampling as sam
from sentbench.artifacts import digest, write_json
from sentbench.cli import app
from sentbench.datasets.audit import POLICY
from sentbench.datasets.public import SOURCES, SPLITS, metadata
from sentbench.datasets.screening import REQUIRED, Entry, FrozenInputs, screen
from sentbench.datasets.stage4 import folder
from sentbench.fieldwork import run


def references():
    return {k: [Entry(id=f"ref_{k}", text=f"ref {k}")] for k in REQUIRED}


def test_read_only_frozen_references_include_official_losses_and_verify_supervision():
    spec = benchmark.suite()
    root = folder(spec.audit)
    root.mkdir(parents=True)
    documents = {}
    for protocol in ("official", "controlled"):
        fingerprints = {}
        for source, contract in SOURCES.items():
            for split in ("test",) if source == "prdect_id" else SPLITS:
                name = f"stage4-frozen01-{protocol}-{source}-{split}"
                rows = [
                    {
                        "example_id": f"{source}_{split}_{n}",
                        "source_group": f"group{n}",
                        "language": "ind",
                        "platform": "test",
                        "domain": "test",
                        "split": split,
                        "label": "negative",
                        "text": f"fixture {source} {split} {n}",
                    }
                    for n in range(2 if protocol == "official" else 1)
                ]
                obj = {
                    "manifest": {
                        "name": name,
                        "population": "public",
                        "task": contract.task,
                        "source": contract.revision,
                        "version": protocol,
                        "license": "test",
                        "split": split,
                    },
                    "examples": rows,
                }
                write_json(root / f"{name}.json", obj)
                fingerprints[name] = digest(obj)
        documents[protocol] = {
            "version": protocol,
            "protocol": protocol,
            "snapshot": "fixture",
            "policy": POLICY,
            "code_revision": spec.revision,
            "sources": metadata(set(SOURCES)),
            "cross_split": 0,
            "fingerprints": fingerprints,
        }
    documents["track_b"] = {
        "version": "controlled",
        "train": ["smsa_train_0"],
        "validation": ["smsa_validation_0"],
    }
    for name, obj in documents.items():
        write_json(root / f"{name}.json", obj)
    frozen = FrozenInputs(**{k: digest(v) for k, v in documents.items()})
    refs = frozen.references()
    assert refs.keys() == SOURCES.keys()
    assert {row.id for row in refs["smsa"]} == {f"smsa_{s}_{n}" for s in SPLITS for n in range(2)}
    assert all(set(row.model_dump()) == {"id", "text", "links"} for row in refs["smsa"])
    changed = {**documents["track_b"], "train": ["smsa_train_1"]}
    write_json(root / "track_b.json", changed)
    with pytest.raises(ValueError, match="Changed frozen"):
        frozen.references()
    with pytest.raises(ValueError, match="Track B membership"):
        frozen.model_copy(update={"track_b": digest(changed)}).references()


def test_links_and_near_reviews_quarantine_whole_components():
    refs = references()
    text = "pengiriman percobaan selesai menjelang sore"
    refs["indolem"] = [Entry(id="other", text=text)]
    rows = [
        Entry(id="a", text=text + "!", links=("thread",)),
        Entry(id="b", text="lain", links=("thread", "translation")),
        Entry(id="c", text="baru", links=("translation",)),
        Entry(id="d", text="  ＲＥＦ  TRIAL "),
    ]
    result = screen(rows, refs)
    assert result.excluded == {"a": "overlap", "b": "overlap", "c": "overlap", "d": "trial_related"}
    (key,) = result.pending
    assert screen(rows[::-1], refs, {key: "reject"}).excluded == {"d": "trial_related"}
    accepted = screen(rows, refs, {key: "accept"})
    assert not accepted.pending and accepted.excluded == result.excluded
    with pytest.raises(ValueError, match="snapshot"):
        screen(rows[:-1], refs, {key: "reject"})
    del refs["nusax"]
    with pytest.raises(ValueError, match="missing reference"):
        screen(rows, refs)


def test_privacy_spans_and_contact_checks():
    text = "Halo @contoh, lama! 😞"
    with pytest.raises(ValueError, match="privacy"):
        sam.redact(text, [])
    mask = sam.Mask(start=5, end=12, kind="account")
    assert sam.redact(text, [mask]) == "Halo [account], lama! 😞"
    with pytest.raises(ValueError, match="overlapping"):
        sam.redact(text, [mask, mask])
    with pytest.raises(ValueError, match="privacy"):
        sam.redact("pesanan 123-456-789", [])


def example():
    rows = []
    checks = {}
    for d, domain in enumerate(sam.DOMAINS):
        for i in range(5):
            key = f"k{d}{i}"
            text = f"Teks {d}-{i}"
            if key == "k00":
                text += " @contoh"
            masks = [sam.Mask(start=9, end=16, kind="account")] if key == "k00" else []
            rows.append(
                sam.Comment(
                    id=key,
                    text=text,
                    links=["common"] if i == 4 else [],
                    language="id",
                    platform="synthetic",
                    window="trial",
                    domains=[domain, "social"],
                )
            )
            checks[key] = sam.PrivacyReview(
                reviewer="r",
                original_sha256=digest(text),
                disposition="safe",
                masks=masks,
                approved_text_sha256=digest(sam.redact(text, masks)),
            )
    rows.append(rows[-1])
    today = date.today()
    clear = sam.Clearance(
        origin="synthetic",
        authorization="fixture",
        reannotation="fixture",
        storage_and_evaluation="fixture",
        reporting_and_redistribution="fixture",
        institutional_review="fixture",
        deletion="fixture",
        retention_until=today + timedelta(days=5),
        task="fixture",
        frame_and_linkage="fixture",
        independence_and_exposure="fixture",
        privacy="fixture",
        input_sha256=digest([c.model_dump() for c in rows]),
    )
    review = sam.SourceReview(
        source="fixture",
        revision="v1",
        reviewer="lead",
        reviewed=today,
        review_due=today + timedelta(days=2),
        disposition="eligible",
        evidence=clear,
        notes="synthetic",
    )
    prep = sam.Preparation(
        verification="synthetic",
        policy_revision="test",
        privacy=checks,
        references=references(),
        decisions={},
        holdout={"k04"},
    )
    return [review], {"fixture": rows}, prep


def allocation(frame):
    return sam.Allocation(
        frame=frame.fingerprint,
        seed=333,
        numpy_version=np.__version__,
        budgets={d: sam.Budget(submit=2, reserve=2) for d in sam.DOMAINS},
    )


def test_masking_cannot_conceal_original_overlap():
    register, exports, prep = example()
    prep.references["trial"] = [Entry(id="old", text=exports["fixture"][0].text)]
    frame = sam.prepare_frame(register, exports, prep, date.today())
    assert frame.removed["k00"] == "trial_related"
    assert "@contoh" not in frame.model_dump_json()


def test_replay_reserves_and_holdout_across_domains():
    register, exports, prep = example()
    frame = sam.prepare_frame(register, exports, prep, date.today())
    assert frame.duplicate_exports == 1
    assert frame.removed == {f"k{d}4": "holdout" for d in range(5)}
    assert "@contoh" not in frame.model_dump_json()
    plan = allocation(frame)
    first = sam.draw(frame, plan, {})
    assert first == sam.draw(frame.model_copy(update={"rows": frame.rows[::-1]}), plan, {})
    blocked = first.initial["delivery"][0]
    r1, r2 = first.reserve["delivery"]
    second = sam.draw(frame, plan, {blocked: "permission", r1: "overlap"})
    assert second.selected == [r2, *first.selected[1:]]
    assert second.skipped == [r1] and second.replacements[0]["replacement_rank"] == 4
    third = sam.draw(frame, plan, {blocked: "permission", r1: "privacy", r2: "privacy"})
    assert third.shortfall["delivery"] == 1 and third.selected == first.selected[1:]
    with pytest.raises(ValueError, match="fingerprint"):
        sam.prepare_frame(register, {"fixture": exports["fixture"][:-1]}, prep, date.today())
    with pytest.raises(ValueError, match="renewed"):
        register[0].require_access(date.today() + timedelta(days=2))


def assignment():
    return ann.Assignment(
        guide_sha256=digest("test"),
        revision="fixture",
        seed=42,
        reviewers=("one", "two"),
        adjudicator="three",
        languages={k: {"id"} for k in ("one", "two", "three")},
    )


def test_blinding_and_impossible_assignments():
    items = [
        ann.Item(
            id=f"item{i}",
            text=str(i),
            group=f"g{i % 2}",
            stratum="hidden",
            author="writer",
            language="id",
        )
        for i in range(8)
    ]
    plan = assignment()
    packets = ann.packets(items, plan)
    assert packets == ann.packets(items[::-1], plan)
    for packet in packets.values():
        assert "hidden" not in json.dumps(packet)
        assert all(set(r) == {"text", "id"} for r in packet["items"])
        groups = [int(r["text"]) % 2 for r in packet["items"]]
        assert all(x != y for x, y in itertools.pairwise(groups))
    with pytest.raises(ValueError, match="independent"):
        ann.packets(items, plan.model_copy(update={"adjudicator": "writer"}))
    with pytest.raises(ValueError, match="unrelated"):
        ann.packets(items[::2], plan)


def test_private_cli_recomputes_predecessors_and_reconciles_all_decisions():
    folder = Path("private/stage5/demo")
    folder.mkdir(parents=True)

    def put(key, obj):
        write_json(folder / f"{key}.json", obj)

    def get(key):
        return json.loads((folder / f"{key}.json").read_bytes())

    def invoke(step):
        result = CliRunner().invoke(
            app, ["stage5", "--run", "demo", "--step", step], catch_exceptions=False
        )
        assert result.exit_code == 0 and "Teks" not in result.output
        return json.loads(result.output)

    register, exports, prep = example()
    source = register[0].model_dump(mode="json")
    put("register", [{**source, "disposition": "pending"}])
    with pytest.raises(ValueError, match="clearance"):
        run("demo", "frame")
    put("register", [source])
    assert invoke("register") == {"current_reviews": 1}
    put("exports", {"fixture": [r.model_dump() for r in exports["fixture"]]})
    put("preparation", prep.model_dump(mode="json"))
    assert invoke("frame")["eligible"] == 20
    frame = sam.Frame.model_validate(get("frame/audit"))
    put(
        "design",
        {
            "guide_decision": "synthetic",
            "sampling_decision": "synthetic",
            "allocation": allocation(frame).model_dump(),
            "assignment": assignment().model_dump(mode="json"),
            "support": {"min_groups_per_domain": 2, "min_class_groups": 1, "min_class_rows": 1},
        },
    )
    put("withdrawn", {})
    assert invoke("draw")["selected"] == 10
    assert invoke("packets") == {"packets": 2, "items": 10}
    put(
        "approval",
        {
            **get("packets/inventory"),
            "coordinator": "lead",
            "revision": "fixture",
            "date": date.today().isoformat(),
        },
    )
    texts = [i["text"] for i in get("packets/packet-A")["items"]]
    for slot in "AB":
        packet = get(f"packets/packet-{slot}")
        responses = []
        for row in packet["items"]:
            i = texts.index(row["text"])
            negative = i == 0 or (i == 1 and slot == "A")
            label = "negative" if negative else "neutral" if i != 2 else "indeterminate"
            responses.append(
                {
                    "id": row["id"],
                    "label": label,
                    "explicitness": "implicit" if negative else None,
                    "quotes": ["Teks"],
                    "rationale": "fixture",
                    "flags": ["context_required"] if i == 2 else [],
                }
            )
        put(
            f"submission-{slot}",
            {
                "reviewer": packet["reviewer"],
                "packet_id": packet["packet_id"],
                "active_ms": 15,
                "responses": responses[::-1],
            },
        )
    original = get("submission-A")
    put("submission-A", {**original, "responses": original["responses"][:-1]})
    with pytest.raises(ValueError, match="exactly one"):
        run("demo", "compare")
    put("submission-A", original)
    assert invoke("compare") == {"paired": 10, "disagreements": 1}
    report = get("compare/report")
    assert report["summary"]["directions"]["A_negative"]["implicit_rate"] == 1
    assert report["summary"]["matrix_A_rows_B_columns"]["indeterminate"]["indeterminate"] == 1
    sheet = get("compare/worksheet")
    sheet["active_ms"] = 11
    for key in sheet["decisions"]:
        _, right = report["paired"][key]
        sheet["decisions"][key] = {k: v for k, v in right.items() if k != "id"}
    sheet["evidence"] = {
        role: {key_0: [] for key_0 in rows} for role, rows in sheet["evidence"].items()
    }
    put("resolution", {**sheet, "evidence": {"one": {}, "two": {}}})
    with pytest.raises(ValueError, match="implicit"):
        run("demo", "resolve")
    put("resolution", sheet)
    result = invoke("resolve")
    assert result == {"retained": {"rows": 9, "groups": 9}, "supported": False}
    assert get("resolve/dispositions")["summary"]["exclusions"] == {"context_required": 1}
    assert get("submission-A") == original and invoke("resolve") == result
    put("submission-A", {**original, "active_ms": 16})
    with pytest.raises(ValueError, match="Changed compare"):
        run("demo", "resolve")
    put("withdrawn", {get("draw/selection")["selected"][0]: "privacy"})
    with pytest.raises(ValueError, match="Changed replacement"):
        run("demo", "packets")
