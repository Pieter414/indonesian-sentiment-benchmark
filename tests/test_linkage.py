import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from sentbench.cli import app
from sentbench.datasets import stage4
from sentbench.datasets.audit import audit
from sentbench.datasets.linkage import make_queue, map_nusax
from sentbench.datasets.public import Corpus, InputFile


def miniature():
    corpus = Corpus()
    corpus.add(InputFile("smsa", "train"), b"abcdefghijklmnopqrstu\tnegative\nbagus\tpositive")
    corpus.add(InputFile("smsa", "validation"), b"ABCDEFGHIJKLMNOPQRSTU\tnegative")
    corpus.add(InputFile("smsa", "test"), b"pesanan belum tiba\tnegative\nmahal\tnegative")
    corpus.add(
        InputFile("nusax", "test"),
        b"id,text,label\n1,abcdefghijklmnopqr,2\n2,bagus!,2\n3,pesanan belum tiba!,0\n"
        b"4,mahal,0\n5,zzzz,1\n6,bagus,0",
    )
    corpus.add(
        InputFile("nusax", "test", "jav"),
        b"id,text,label\n1,apik,2\n2,apik tenan,2\n3,durung teka,0\n"
        b"4,larang,0\n5,mahal,1\n6,ora apik,0",
    )
    return corpus


def test_queue_only_unmatched_indonesian_queries_with_no_label_filtering():
    corpus = miniature()
    queue = make_queue(audit(corpus))
    cases = {i["texts"]["ind"]: i for i in queue["items"]}
    assert set(cases) == {"abcdefghijklmnopqr", "bagus!", "zzzz"}
    assert cases["zzzz"]["texts"]["jav"] == "mahal"
    assert cases["zzzz"]["candidates"] == []
    close = cases["abcdefghijklmnopqr"]
    assert close["band"] == "80_to_85"
    top = close["candidates"][0]
    assert top["score"] == pytest.approx(16 / 19)
    assert len(top["ids"]) == 2
    assert "label" not in top
    assert cases["bagus!"]["band"] == "short_query"
    assert cases["bagus!"]["candidates"][0]["compact"]
    corpus.rows.reverse()
    assert make_queue(audit(corpus)) == queue


def test_compact_extra_and_tied_top_five():
    corpus = Corpus()
    corpus.add(
        InputFile("smsa", "train"),
        b"abcg\tneutral\nabcf\tneutral\nabce\tneutral\nabcd\tneutral\nabch\tneutral\n"
        b"abci\tneutral\na b c\tneutral",
    )
    corpus.add(InputFile("nusax", "test"), b"id,text,label\n0,abc,1")
    candidates = make_queue(audit(corpus))["items"][0]["candidates"]
    assert [c["text"] for c in candidates] == ["abcd", "abce", "abcf", "abcg", "abch", "a b c"]
    assert candidates[-1]["score"] == 0 and candidates[-1]["compact"]


def test_offline_map_and_checked_review_leave_audit_untouched(monkeypatch):
    monkeypatch.setattr(stage4, "demo_corpus", miniature)
    stage4.build("trial", [], demo=True)
    run = stage4.folder("trial")
    before = {p.name: p.read_bytes() for p in run.iterdir()}
    args = ["map-nusax", "--run", "trial"]
    output = CliRunner().invoke(app, args, catch_exceptions=False)
    assert output.exit_code == 0 and '"families": 3' in output.output
    assert "bagus" not in output.output
    path = Path("private/stage4/maps/trial/queue.json")
    queue = json.loads(path.read_bytes())
    assert map_nusax("trial", False)[0] == path
    answers = {
        i["key"]: {"choice": i["candidates"][0]["key"] if i["candidates"] else "none", "note": ""}
        for i in queue["items"]
    }
    review = path.with_name("review.json")
    review.write_text(json.dumps({"queue": queue["queue"], "answers": answers}))
    reviewed = map_nusax("trial", True)[1]["review"]
    assert reviewed["totals"] == {"proposed": 2, "none": 1}
    assert reviewed["by_best_eligible_band"]["short_query"] == {"proposed": 1, "none": 1}
    assert reviewed["proposed_in_80_to_85"] == 1
    assert reviewed["proposals_with_duplicate_source_rows"] == 1
    assert before == {p.name: p.read_bytes() for p in run.iterdir()}
    review.write_text(json.dumps({"queue": "stale", "answers": answers}))
    with pytest.raises(ValueError, match="different queue"):
        map_nusax("trial", True)
    answers[queue["items"][0]["key"]]["choice"] = "not-in-list"
    review.write_text(json.dumps({"queue": queue["queue"], "answers": answers}))
    with pytest.raises(ValueError, match="outside"):
        map_nusax("trial", True)
