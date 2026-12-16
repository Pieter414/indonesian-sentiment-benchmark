import hashlib
import json
from itertools import combinations
from pathlib import Path
from urllib.error import HTTPError

import pytest
from typer.testing import CliRunner

from sentbench.cli import app
from sentbench.datasets import public, public_setup, stage4
from sentbench.datasets.audit import V1_POLICY, Decisions, audit, near_matches, verify_membership
from sentbench.datasets.loaders import prepare
from sentbench.datasets.public import SOURCES, Corpus, InputFile, demo_corpus
from sentbench.registry import load_config
from sentbench.schemas import Dataset


def test_mendeley_denial_reports_manual_recovery_and_verifies_staged_file(monkeypatch):
    def denied(url, timeout):
        raise HTTPError(url, 403, "Forbidden", {}, None)

    monkeypatch.setattr(public, "urlopen", denied)
    path = Path("private/stage4/inputs/prdect_id-ind-test.csv")
    with pytest.raises(ValueError, match="403") as error:
        stage4.build("public01", ["prdect_id"], fetch=True)
    assert "https://data.mendeley.com/datasets/574v66hf2v/1" in str(error.value)
    assert str(path) in str(error.value)
    assert not path.exists() and not stage4.folder("public01").exists()

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"Customer Review,Sentiment\nBagus,Positive\n")
    with pytest.raises(ValueError, match="checksum"):
        stage4.build("public01", ["prdect_id"], fetch=True)


def test_source_specific_labels_and_original_text():
    c = Corpus()
    c.add(InputFile("smsa", "train"), "  ａBa  \t0\napa\t2\n".encode())
    c.add(InputFile("nusax", "test"), b"id,text,label\n3,apa,0\n4,aba,2\n")
    c.add(
        InputFile("prdect_id", "test"),
        b'Emotion;Sentiment;Customer Review\nLove;Negative;"Rusak; parah"\nLove;Neutral;abc\n',
    )
    c.add(InputFile("indolem", "test"), b"sentence,sentiment\nok,1\n,0\nwrong-width\n")
    assert [r.label for r in c.rows] == [
        "positive",
        "negative",
        "negative",
        "positive",
        "negative",
        "positive",
    ]
    assert c.invalid == {
        ("prdect_id", "test", "label"): 1,
        ("indolem", "test", "text"): 1,
        ("indolem", "test", "width"): 1,
    }
    result = audit(c)
    assert any(r.text == "  ａBa  " for r in result.official)
    assert any(r.text == "Rusak; parah" for r in result.controlled)
    assert result.counts["official_cross_split"] == 2
    assert all(r.split == "test" for r in result.controlled)
    with pytest.raises(ValueError, match="duplicate ID"):
        Corpus().add(InputFile("nusax", "test"), b"id,text,label\n1,foo,0\n1,bar,1")


def test_family_link_must_be_via_indonesian_and_propagates_to_other_languages():
    c = demo_corpus()
    result = audit(c)
    family = [r for r in result.official if r.source == "nusax" or r.text == "pesanan terlambat"]
    assert len(family) == 3 and len({r.source_group for r in family}) == 1
    assert {r.language for r in result.controlled if r.source == "nusax"} == {"ind", "jav"}
    assert not any(r.text == "pesanan terlambat" for r in result.controlled)
    c.add(InputFile("nusax", "validation", "ind"), b"id,text,label\n2,abc,positive")
    c.add(InputFile("nusax", "validation", "jav"), b"id,text,label\n2,Barang bagus,positive")
    result = audit(c)
    assert result.counts["unresolved_parallel"] == 1
    assert not any(r.text in ("abc", "Barang bagus") for r in result.controlled)


def test_linkage_explanation_counts_families_and_distinct_transfer_groups():
    corpus = Corpus()
    corpus.add(InputFile("smsa", "train"), b"bagus\tpositive\npesanan belum tiba\tnegative")
    corpus.add(InputFile("smsa", "test"), b"buruk\tnegative")
    corpus.add(
        InputFile("nusax", "test"),
        b"id,text,label\n1,bagus,2\n2,BAGUS,2\n3,buruk,0\n4,pesanan belum tiba!,0\n"
        b"5,asing,1\n6,bagus,0\n7,halo,2\n8,dunia,0",
    )
    corpus.add(
        InputFile("nusax", "test", "jav"),
        b"id,text,label\n1,a,2\n2,b,2\n3,c,0\n4,d,0\n5,e,1\n6,f,0\n7,g,0\n9,i,0",
    )
    result = audit(corpus)
    assert result.linkage["smsa_train_or_validation_to_nusax_test_groups"] == 1
    assert result.linkage["nusax_families_by_split"]["test"] == {
        "resolved": 3,
        "pending_smsa_candidate": 1,
        "no_smsa_match": 1,
        "smsa_label_conflict": 1,
        "family_label_conflict": 1,
        "incomplete_languages": 1,
        "missing_or_duplicate_indonesian": 1,
    }
    assert result.counts["unresolved_parallel"] == 6
    assert result.counts["parallel_families"] == 9


def test_explain_replays_applied_decisions_without_overwriting_run():
    stage4.build("demo", [], demo=True)
    root = stage4.folder("demo")
    (root / "decisions.json").write_text("in progress")
    saved = {p.name: p.read_bytes() for p in root.iterdir()}
    output = CliRunner().invoke(app, ["explain-public", "--run", "demo"], catch_exceptions=False)
    assert output.exit_code == 0
    assert json.loads(output.output) == {
        "nusax_families_by_split": {"test": {"resolved": 1}},
        "smsa_train_or_validation_to_nusax_test_groups": 1,
    }
    assert saved == {p.name: p.read_bytes() for p in root.iterdir()}
    (root / "excluded.json").write_text("{}")
    with pytest.raises(ValueError, match="Replay differs"):
        stage4.explain_public("demo")


def test_transitive_source_thread_and_pair_links_preserve_boundaries():
    c = Corpus()
    c.add(
        InputFile("indolem", "train"),
        b"sentence,sentiment,pair_id,thread_id,source_id\na,0,p,,\nb,1,p,t,\nc,1,,t,x",
    )
    c.add(InputFile("indolem", "validation"), b"sentence,sentiment,source_id\nd,0,x")
    c.add(InputFile("smsa", "test"), b"D\tnegative")
    result = audit(c)
    assert len(result.official) == 5
    assert [r.text for r in result.controlled] == ["D"]
    assert result.counts["controlled_cross_split"] == 0
    assert set(result.excluded.values()) == {"higher_priority_split"}


def test_candidate_search_matches_exhaustive_jaccard_at_boundary():
    base = "abcdefghijklmnopqrstuv"
    texts = {str(i): base[:i] for i in range(10, 23)}
    texts.update({"repeated": "a" * 20, "long": "a" * 55, "short": "a" * 11, "other": base + "XYZ"})
    grams = {k: {s[i : i + 3] for i in range(len(s) - 2)} for k, s in texts.items() if len(s) >= 12}
    expected = {
        frozenset((a, b))
        for a, b in combinations(grams, 2)
        if len(grams[a] & grams[b]) / len(grams[a] | grams[b]) >= 0.85
    }
    actual = {frozenset((a, b)) for a, b, _ in near_matches(texts)}
    assert frozenset(("19", "22")) in actual
    assert actual == expected


def test_near_review_quarantines_then_accepts_or_rejects_and_detects_drift():
    c = Corpus()
    c.add(InputFile("smsa", "train"), b"Barangnya belum juga dikirim\tnegative")
    c.add(InputFile("smsa", "test"), b"Barangnya belum juga dikirim!\tnegative")
    pending = audit(c)
    assert not pending.controlled
    (key,) = pending.review.decisions

    def decide(value):
        return Decisions(snapshot=pending.review.snapshot, decisions={key: value})

    assert [r.split for r in audit(c, decide("accept")).controlled] == ["test"]
    assert len(audit(c, decide("reject")).controlled) == 2
    with pytest.raises(ValueError, match="Missing candidate"):
        audit(c, Decisions(snapshot=pending.review.snapshot, decisions={}))
    c.add(InputFile("smsa", "validation"), b"halo\tneutral")
    with pytest.raises(ValueError, match="different inputs"):
        audit(c, decide("accept"))


def test_cli_demo_replay_summary_privacy_and_split_integrity():
    result = CliRunner().invoke(
        app, ["audit-public", "--run", "demo", "--demo"], catch_exceptions=False
    )
    assert result.exit_code == 0 and "Synthetic demo" in result.output
    root = stage4.folder("demo")
    report = json.loads((root / "summary.json").read_bytes())
    page = (Path(__file__).resolve().parents[1] / "docs/stages/04-audit.html").read_text()
    embedded = json.loads(
        page.split('<script id="demo" type="application/json">')[1].split("</script>")[0]
    )
    report.pop("code_revision")
    assert report["policy"].pop("unicode")
    embedded["policy"].pop("unicode")
    assert report == embedded
    summary = json.dumps(report)
    assert all(r.text not in summary and r.example_id not in summary for r in demo_corpus().rows)
    assert "fingerprints" not in summary and "snapshot" not in summary
    key = "stage4-demo-controlled-smsa-train"
    dataset = load_config("datasets", key, Dataset)
    model_inputs, gold = prepare(dataset)
    assert len(model_inputs) == len(gold) == 4
    assert all(set(x.model_dump()) == {"text", "example_id"} for x in model_inputs)
    assert len(load_config("datasets", "stage4-demo-official-smsa-train", Dataset).examples) == 6
    assert not (root / "track_b.json").exists()
    with pytest.raises(ValueError, match="already exists"):
        stage4.build("demo", [], demo=True)
    path = root / f"{key}.json"
    path.write_text(path.read_text().replace("Rasanya enak", "tampered"))
    with pytest.raises(ValueError, match="fingerprint"):
        load_config("datasets", key, Dataset)
    decisions = json.loads((root / "decisions.json").read_bytes())
    (candidate,) = decisions["decisions"]
    decisions["decisions"][candidate] = "reject"
    (root / "decisions.json").write_text(json.dumps(decisions))
    reviewed = stage4.build("second", [], demo=True, review="demo")
    assert reviewed["audit"]["pending"] == 0 and reviewed["audit"]["reject"] == 1


@pytest.fixture
def full_inputs(monkeypatch):
    def miniature(spec, fetch):
        split = spec.split
        if spec.source == "smsa":
            text = f"{split} bagus\tpositive\n{split} ok\tneutral\n{split} rusak\tnegative"
            if split == "train":
                text += "\nPengiriman belum juga sampai\tnegative\ntest bagus\tpositive"
            return text.encode()
        if spec.source == "nusax":
            text = f"id,text,label\n1,{split} bagus,positive\n4,{split} ok,1\n5,{split} rusak,0"
            if split == "test":
                text += "\n2,Pengiriman belum juga sampai!,0\n3,asing,1"
            return text.encode()
        if spec.source == "indolem":
            return public.read_input(spec, fetch)
        return b"Customer Review,Sentiment\nhebat,Positive\njelek,Negative"

    root = public.ROOT
    (root / "inputs").mkdir(parents=True)
    hashes = {}
    for spec in public.files_for("indolem"):
        raw = f"sentence,sentiment\n{spec.split} baik,1\n{spec.split} buruk,0".encode()
        (root / "inputs" / spec.name).write_bytes(raw)
        hashes[public.INDOLEM_FILES[spec.split]] = hashlib.sha256(raw).hexdigest()
    evidence = b"Synthetic fixture only"
    (root / "indolem-evidence").write_bytes(evidence)
    approval = {
        "revision": SOURCES["indolem"].revision,
        "fold": 0,
        "twitter_research_use": "approved",
        "hotel_reviews_research_use": "approved",
        "evidence_sha256": hashlib.sha256(evidence).hexdigest(),
        "labels": {"0": "negative", "1": "positive"},
        "sha256": hashes,
    }
    (root / "indolem.json").write_text(json.dumps(approval))
    evidence = b"Synthetic SmSA supervision terms"
    (root / "smsa-evidence").write_bytes(evidence)
    (root / "smsa.json").write_text(
        json.dumps(
            {
                "revision": SOURCES["smsa"].revision,
                "controlled_supervision": "approved",
                "evidence_sha256": hashlib.sha256(evidence).hexdigest(),
            }
        )
    )
    monkeypatch.setattr(stage4, "read_input", miniature)
    monkeypatch.setattr(stage4, "code_revision", lambda: "a" * 40)
    return approval


def test_freeze_only_complete_reviewed_smsa_supervision(monkeypatch, full_inputs):
    sources = list(SOURCES)
    first = stage4.build("first", sources)
    assert any("reference counts" in s for s in first["blockers"])
    with pytest.raises(ValueError, match="Cannot freeze"):
        stage4.build("blocked", sources, review="first", freeze=True)
    assert not stage4.folder("blocked").exists()
    monkeypatch.setattr(stage4, "REFERENCE_SIZES", {})
    stage4.build("complete", sources)
    report = stage4.build("frozen", sources, review="complete", freeze=True)
    assert report["frozen"] and not report["blockers"]
    assert report["policy"]["version"] == "public-v2"
    assert report["audit"]["pending"] == 1 and report["audit"]["unresolved_parallel"] == 2
    assert report["membership"]["quarantined_groups"] == 3
    assert report["membership"]["quarantined_rows"] == 25
    assert len(load_config("datasets", "stage4-frozen-official-nusax-test", Dataset).examples) == 60
    retained = load_config("datasets", "stage4-frozen-controlled-nusax-test", Dataset)
    assert len(retained.examples) == 36
    assert {r.text for r in retained.examples} == {"test bagus", "test rusak", "test ok"}
    test = next(s for s in report["splits"] if s["source"] == "nusax" and s["split"] == "test")
    assert test["controlled"]["groups_by_class"] == {"negative": 1, "neutral": 1, "positive": 1}
    ids = json.loads((stage4.folder("frozen") / "track_b.json").read_bytes())
    assert set(ids) == {"train", "validation", "version"}
    for split in ("train", "validation"):
        dataset = load_config("datasets", f"stage4-frozen-controlled-smsa-{split}", Dataset)
        assert len(ids[split]) == 3 and ids[split] == [r.example_id for r in dataset.examples]
        assert ids["version"] == dataset.manifest.version
        assert not {r.source_group for r in dataset.examples} & {
            r.source_group for r in retained.examples
        }
    assert not stage4.verify_public("complete")["frozen"]
    output = CliRunner().invoke(
        app,
        ["verify-public", "--run", "frozen", "--frozen-from", "complete"],
        catch_exceptions=False,
    )
    assert output.exit_code == 0 and "Verified frozen" in output.output
    assert "Pengiriman" not in output.output and ids["train"][0] not in output.output
    assert full_inputs["evidence_sha256"] not in output.output
    approval = json.loads((public.ROOT / "smsa.json").read_bytes())
    assert json.loads((stage4.folder("frozen") / "smsa.json").read_bytes()) == approval
    assert approval["evidence_sha256"] not in output.output
    ids["train"].append(retained.examples[0].example_id)
    (stage4.folder("frozen") / "track_b.json").write_text(json.dumps(ids))
    with pytest.raises(ValueError, match="track_b.json"):
        stage4.verify_public("frozen", "complete")


def test_no_indolem_access_before_verified_permission(monkeypatch):
    monkeypatch.setattr(stage4, "read_input", lambda *_: pytest.fail("Read without permission"))
    with pytest.raises(ValueError, match="authorization missing"):
        stage4.build("trial", list(SOURCES), fetch=True)
    assert not stage4.folder("trial").exists()


@pytest.fixture
def staged_fold(full_inputs):
    root = public.ROOT
    for name in ("indolem.json", "indolem-evidence", "smsa.json", "smsa-evidence"):
        (root / name).unlink()
    fold = root / "inputs" / "indolem"
    fold.mkdir()
    for spec in public.files_for("indolem"):
        (fold.parent / spec.name).rename(fold / public.INDOLEM_FILES[spec.split])
    return [
        "private synthetic Twitter reference",
        "y",
        "private synthetic hotel reference",
        "y",
        "private synthetic checksum source",
        *full_inputs["sha256"].values(),
        "private synthetic supervision basis",
        "y",
    ]


def test_setup_public_recovers_missing_records_and_replays_without_writes(staged_fold, monkeypatch):
    runner = CliRunner()
    check = ["setup-public", "--check"]
    missing = runner.invoke(app, check)
    assert "indolem, smsa" in str(missing.exception)
    assert not list(public.ROOT.glob("*-evidence"))
    result = runner.invoke(
        app, ["setup-public"], input="\n".join(staged_fold) + "\n", catch_exceptions=False
    )
    assert result.exit_code == 0 and "Verified both private records" in result.output
    assert "private synthetic" not in result.output and staged_fold[5] not in result.output
    records = [p for p in public.ROOT.iterdir() if p.is_file()]
    assert {p.name for p in records} == {
        "indolem.json",
        "indolem-evidence",
        "smsa.json",
        "smsa-evidence",
    }
    assert all(p.stat().st_mode & 0o777 == 0o600 for p in records)
    before = {p: (p.stat().st_ino, p.read_bytes()) for p in records}
    for command in (check, ["setup-public"]):
        assert runner.invoke(app, command, catch_exceptions=False).exit_code == 0
    assert before == {p: (p.stat().st_ino, p.read_bytes()) for p in records}
    monkeypatch.setattr(stage4, "REFERENCE_SIZES", {})
    stage4.build("public02", list(SOURCES))
    assert not stage4.verify_public("public02")["frozen"]
    (public.ROOT / "inputs/indolem/test0.csv").write_bytes(b"changed")
    result = runner.invoke(app, check)
    assert "checksum mismatch" in str(result.exception)
    assert all(p.read_bytes() == content for p, (_, content) in before.items())


@pytest.mark.parametrize("prompt", [1, 3, 9])
def test_setup_requires_each_decision_before_input_access(staged_fold, monkeypatch, prompt):
    monkeypatch.setattr(
        public_setup, "read_input", lambda *_a, **_kw: pytest.fail("Premature input")
    )
    staged_fold[prompt] = "n"
    result = CliRunner().invoke(app, ["setup-public"], input="\n".join(staged_fold) + "\n")
    assert result.exit_code != 0
    assert not any(p.is_file() for p in public.ROOT.iterdir())


def test_setup_rejects_wrong_reference_and_preserves_partial_records(staged_fold):
    staged_fold[6] = "a" * 64
    result = CliRunner().invoke(app, ["setup-public"], input="\n".join(staged_fold) + "\n")
    assert "checksum mismatch" in str(result.exception)
    assert not any(p.is_file() for p in public.ROOT.iterdir())
    path = public.ROOT / "smsa-evidence"
    path.write_bytes(b"previous review")
    result = CliRunner().invoke(app, ["setup-public"])
    assert "Restore the original" in str(result.exception)
    assert path.read_bytes() == b"previous review"


@pytest.mark.parametrize("problem", ["missing", "scope", "revision", "empty", "changed"])
def test_full_audit_requires_smsa_supervision_before_access(monkeypatch, full_inputs, problem):
    path = public.ROOT / "smsa.json"
    evidence = public.ROOT / "smsa-evidence"
    record = json.loads(path.read_bytes())
    if problem == "missing":
        evidence.unlink()
    elif problem == "scope":
        record["controlled_supervision"] = "evaluation_only"
    elif problem == "revision":
        record["revision"] = "main"
    elif problem == "empty":
        evidence.write_bytes(b" \n")
        record["evidence_sha256"] = hashlib.sha256(evidence.read_bytes()).hexdigest()
    else:
        evidence.write_bytes(b"Unreviewed change")
    path.write_text(json.dumps(record))
    monkeypatch.setattr(stage4, "read_input", lambda *_: pytest.fail("Read before authorization"))
    with pytest.raises(ValueError, match="SmSA"):
        stage4.build("trial", list(SOURCES), fetch=True)
    assert not stage4.folder("trial").exists()


def test_replaced_smsa_authorization_requires_fresh_review(monkeypatch, full_inputs):
    monkeypatch.setattr(stage4, "REFERENCE_SIZES", {})
    stage4.build("reviewed", list(SOURCES))
    stage4.build("frozen", list(SOURCES), review="reviewed", freeze=True)
    path = public.ROOT / "smsa.json"
    record = json.loads(path.read_bytes())
    replacement = b"Revised synthetic terms"
    (public.ROOT / "smsa-evidence").write_bytes(replacement)
    record["evidence_sha256"] = hashlib.sha256(replacement).hexdigest()
    path.write_text(json.dumps(record))
    with pytest.raises(ValueError, match="different inputs"):
        stage4.verify_public("frozen", "reviewed")
    with pytest.raises(ValueError, match="different inputs"):
        stage4.build("second", list(SOURCES), review="reviewed", freeze=True)
    assert not stage4.folder("second").exists()


def test_partial_diagnostic_cannot_grant_supervision(monkeypatch, full_inputs):
    monkeypatch.setattr(stage4, "REFERENCE_SIZES", {})
    (public.ROOT / "smsa.json").unlink()
    sources = ["smsa", "nusax", "prdect_id"]
    summary = stage4.build("partial", sources)
    assert "Partial source coverage" in summary["blockers"]
    with pytest.raises(ValueError, match="Cannot freeze"):
        stage4.build("unsafe", sources, review="partial", freeze=True)
    assert not stage4.folder("unsafe").exists()


def write_public01():
    corpus = stage4.read_corpus(["smsa", "nusax", "prdect_id"], demo=False, fetch=False)
    legacy = audit(corpus, policy=V1_POLICY)
    root = stage4.folder("public01")
    root.mkdir(parents=True)
    (root / "inputs.json").write_text(json.dumps(corpus.files))
    (root / "applied.json").write_text(legacy.review.model_dump_json())
    (root / "decisions.json").write_text("unreviewed draft")
    return root


@pytest.fixture
def public01(monkeypatch, full_inputs):
    for filename in ("smsa.json", "indolem.json", "smsa-evidence", "indolem-evidence"):
        (public.ROOT / filename).unlink()
    read = stage4.read_input

    def cached(spec, fetch):
        assert not fetch and spec.source in {"smsa", "nusax", "prdect_id"}
        return read(spec, fetch)

    monkeypatch.setattr(stage4, "read_input", cached)
    return write_public01()


def test_indolem_original_fold_replays_preparation_and_reports_linked_losses(
    monkeypatch, full_inputs
):
    monkeypatch.setattr(stage4, "REFERENCE_SIZES", {})
    read = stage4.read_input

    def cached(spec, fetch):
        assert not fetch
        raw = read(spec, fetch)
        if spec.source == "smsa" and spec.split == "train":
            return raw + b"\nluar biasa\tpositive"
        return raw

    monkeypatch.setattr(stage4, "read_input", cached)
    write_public01()
    stage4.prepare_public("prep01")
    monkeypatch.setattr(stage4, "code_revision", lambda: "b" * 40)
    fold = public.ROOT / "inputs" / "indolem"
    fold.mkdir()
    for spec in public.files_for("indolem"):
        (fold.parent / spec.name).rename(fold / public.INDOLEM_FILES[spec.split])
    test = fold / "test0.csv"
    test.write_bytes(test.read_bytes() + b"\ntrain bagus,1")
    with pytest.raises(ValueError, match="checksum mismatch"):
        stage4.build("public02", list(SOURCES))
    full_inputs["sha256"][test.name] = hashlib.sha256(test.read_bytes()).hexdigest()
    (public.ROOT / "indolem.json").write_text(json.dumps(full_inputs))

    stage4.build("public02", list(SOURCES))
    command = ["verify-public", "--run", "public02", "--prepared-from", "prep01"]
    output = CliRunner().invoke(app, command, catch_exceptions=False)
    assert output.exit_code == 0 and "Verified both protocols" in output.output
    assert "train bagus" not in output.output
    assert full_inputs["evidence_sha256"] not in output.output
    report, _ = json.JSONDecoder().raw_decode(output.output)
    assert report["code_revision"] == "b" * 40 and not report["frozen"]
    assert report["audit"]["controlled_cross_split"] == 0
    impact = report["indolem_impact"]
    assert impact["code_revision"] == "a" * 40 and len(impact["splits"]) == 7
    assert {(s["source"], s["split"]): s["lost"] for s in impact["splits"] if s["lost"]} == {
        ("smsa", "train"): 1,
        ("nusax", "train"): 12,
    }
    assert all(
        s["retained_before"] - s["lost"] == s["retained_after"] and not s["gained"]
        for s in impact["splits"]
    )
    assert not (stage4.folder("public02") / "track_b.json").exists()
    (stage4.folder("prep01") / "controlled.json").write_text("{}")
    with pytest.raises(ValueError, match="prep01/controlled.json"):
        stage4.verify_public("public02", prepared_from="prep01")


def test_indolem_rejects_ambiguous_cache_or_symlink(full_inputs):
    fold = public.ROOT / "inputs" / "indolem"
    fold.mkdir()
    with pytest.raises(ValueError, match="Ambiguous IndoLEM cache"):
        stage4.build("mixed", list(SOURCES))
    fold.rmdir()
    fold.symlink_to("another-fold")
    with pytest.raises(ValueError, match="regular IndoLEM fold directory"):
        stage4.build("linked", list(SOURCES))


def test_three_source_preparation_replays_without_importing_or_freezing(public01, monkeypatch):
    monkeypatch.setattr(stage4, "REFERENCE_SIZES", {})
    before = {p.name: p.read_bytes() for p in public01.iterdir()}
    command = ["prepare-public", "--run", "prep01"]
    first = CliRunner().invoke(app, command, catch_exceptions=False)
    assert first.exit_code == 0 and "Track B remains blocked" in first.output
    assert "Pengiriman" not in first.output and "snapshot" not in first.output
    prepared = stage4.folder("prep01")
    report = json.loads((prepared / "summary.json").read_bytes())
    assert set(report["sources"]) == {"smsa", "nusax", "prdect_id"}
    assert report["policy"]["version"] == "public-v2" and report["audit"]["pending"] == 1
    assert report["audit"]["controlled_cross_split"] == 0
    assert report["membership"]["quarantined_groups"] > 0
    assert not report["frozen"] and not (prepared / "track_b.json").exists()
    assert (prepared / "official.json").is_file() and (prepared / "controlled.json").is_file()
    assert CliRunner().invoke(app, command, catch_exceptions=False).output == first.output
    assert before == {p.name: p.read_bytes() for p in public01.iterdir()}
    (prepared / "controlled.json").write_text("{}")
    with pytest.raises(ValueError, match="Replay mismatch"):
        stage4.prepare_public("prep01")
    assert (prepared / "controlled.json").read_text() == "{}"


@pytest.mark.parametrize("problem", ["hash", "snapshot", "reference_counts", "dirty"])
def test_preparation_rejects_drift_before_publishing(public01, monkeypatch, problem):
    if problem != "reference_counts":
        monkeypatch.setattr(stage4, "REFERENCE_SIZES", {})
    if problem == "hash":
        (public01 / "inputs.json").write_text("{}")
    elif problem == "snapshot":
        path = public01 / "applied.json"
        applied = json.loads(path.read_bytes())
        applied["snapshot"] = "0" * 64
        path.write_text(json.dumps(applied))
    elif problem == "dirty":
        monkeypatch.setattr(stage4, "code_revision", lambda: None)
    with pytest.raises(ValueError, match="public01|reference counts|clean, committed"):
        stage4.prepare_public("prep01")
    assert not stage4.folder("prep01").exists()


@pytest.mark.parametrize(
    "problem", ["fold", "labels", "revision", "permission", "evidence", "swap"]
)
def test_fold_contract_blocks_unapproved_or_changed_inputs(full_inputs, problem):
    root = public.ROOT
    if problem == "fold":
        full_inputs["fold"] = 1
    elif problem == "labels":
        full_inputs["labels"] = {"0": "positive", "1": "negative"}
    elif problem == "revision":
        full_inputs["revision"] = "main"
    elif problem == "permission":
        full_inputs["hotel_reviews_research_use"] = "unknown"
    elif problem == "evidence":
        (root / "indolem-evidence").write_bytes(b"changed evidence")
    else:
        (root / "inputs/indolem-ind-test.csv").write_bytes(
            (root / "inputs/indolem-ind-validation.csv").read_bytes()
        )
    (root / "indolem.json").write_text(json.dumps(full_inputs))
    with pytest.raises(ValueError, match="IndoLEM"):
        stage4.build("trial", list(SOURCES))
    assert not stage4.folder("trial").exists()


@pytest.mark.parametrize(
    "file",
    [
        "official.json",
        "controlled.json",
        "stage4-reviewed-controlled-nusax-test.json",
        "stage4-reviewed-official-indolem-validation.json",
        "excluded.json",
        "unresolved.json",
        "decisions.json",
        "inputs.json",
        "smsa.json",
        "indolem.json",
    ],
)
def test_freeze_rejects_drift_in_prior_run(monkeypatch, full_inputs, file):
    monkeypatch.setattr(stage4, "REFERENCE_SIZES", {})
    stage4.build("reviewed", list(SOURCES))
    path = stage4.folder("reviewed") / file
    if file == "decisions.json":
        decisions = json.loads(path.read_bytes())
        decisions["decisions"] = dict.fromkeys(decisions["decisions"], "accept")
        path.write_text(json.dumps(decisions))
    else:
        path.write_text("{}")
    with pytest.raises(ValueError, match="Replay mismatch"):
        stage4.build("frozen", list(SOURCES), review="reviewed", freeze=True)
    assert not stage4.folder("frozen").exists()


def test_independent_quarantine_check_rejects_leaked_translation_or_pending_endpoint(full_inputs):
    corpus = stage4.read_corpus(list(SOURCES), False, False)
    for source, text in (("nusax", "asing"), ("smsa", "Pengiriman belum juga sampai")):
        result = audit(corpus)
        row = next(r for r in result.official if r.source == source and r.text == text)
        result.controlled.append(row)
        del result.excluded[row.example_id]
        with pytest.raises(ValueError, match="Quarantine violation"):
            verify_membership(corpus, result)


def test_v1_review_replays_but_cannot_cross_policy_boundary():
    corpus = demo_corpus()
    legacy = audit(corpus, policy=V1_POLICY)
    root = stage4.folder("legacy")
    root.mkdir(parents=True)
    report = {
        "policy": V1_POLICY,
        "sources": dict.fromkeys(SOURCES),
        "demo": True,
        "audit": legacy.counts,
    }
    (root / "summary.json").write_text(json.dumps(report))
    (root / "applied.json").write_text(legacy.review.model_dump_json())
    (root / "excluded.json").write_text(json.dumps(legacy.excluded))
    assert stage4.replay_public("legacy").review == legacy.review
    with pytest.raises(ValueError, match="audit policy"):
        audit(corpus, legacy.review)
