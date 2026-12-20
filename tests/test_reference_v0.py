import json
from hashlib import sha256
from pathlib import Path

import pytest
from typer.testing import CliRunner

from sentbench import inference, layer_review, public_layers, track_a, track_b, two_stage
from sentbench import reference_v0 as ref
from sentbench.adapters.base import Output
from sentbench.artifacts import digest, fingerprint, run_dir, save_run
from sentbench.benchmark import Sizes, experiments, suite
from sentbench.cli import app
from sentbench.datasets.loaders import prepare
from sentbench.datasets.public import LANGUAGES, SOURCES
from sentbench.registry import load_config
from sentbench.schemas import (
    LABELS,
    Dataset,
    DatasetManifest,
    Example,
    Model,
    Prediction,
    RunManifest,
    labels_for,
)


def test_approved_budget_and_order():
    spec = suite()
    assert set(experiments(spec)) == {ref.BASELINE, *ref.REMAINING}
    assert ref.BASELINE not in ref.REMAINING
    assert len(ref.REMAINING) == 7
    assert [name.split("-")[3] for name in ref.REMAINING] == [
        "nusax",
        "nusax",
        "indolem",
        "indolem",
        "prdect_id",
        "prdect_id",
        "smsa",
    ]
    total = sum(
        getattr(spec.sources[source], protocol)
        for _, _, protocol, source in (name.split("-") for name in ref.REMAINING)
    )
    assert total * len(spec.models) == 55209
    assert not spec.inference.retry_individually


@pytest.fixture
def reference(monkeypatch):
    spec = suite()
    models = tuple(load_config("models", key, Model) for key in spec.models)
    sizes = {}
    datasets = {}
    for source, contract in SOURCES.items():
        langs = LANGUAGES if source == "nusax" else ("ind",)
        labels = labels_for(contract.task)
        size = len(langs) * len(labels)
        sizes[source] = Sizes(official=size, controlled=size)
        for protocol in ("controlled", "official"):
            name = f"reference-v0-{protocol}-{source}"
            datasets[name] = Dataset(
                manifest=DatasetManifest(
                    name=f"stage4-frozen01-{protocol}-{source}-test",
                    task=contract.task,
                    population="public",
                    split="test",
                    license="synthetic",
                    version="synthetic",
                    source=contract.revision,
                ),
                examples=[
                    Example(
                        example_id=f"private-{lang}-{label}",
                        text="synthetic fixture",
                        label=label,
                        source_group=f"source-{label}",
                        language=lang,
                        split="test",
                        domain="test",
                        platform="test",
                    )
                    for lang in langs
                    for label in labels
                ],
            )
    spec = spec.model_copy(update={"sources": sizes})
    configs = experiments(spec)
    for name, exp in configs.items():
        scoring = exp.scoring.model_copy(update={"bootstrap_draws": 50})
        configs[name] = exp.model_copy(update={"scoring": scoring})
    monkeypatch.setattr(ref, "experiments", lambda _: configs)
    monkeypatch.setattr(ref, "resolve", lambda name: (configs[name], datasets[name], models))
    monkeypatch.setattr(ref, "NUSAX", dict.fromkeys(("controlled", "official"), ((1, 1, 1),) * 2))

    def save(name, run):
        inputs, gold = prepare(datasets[name])
        predictions = [
            Prediction(
                example_id=r.example_id,
                model=model.name,
                label="neutral",
                probabilities=(0.3, 0.5, 0.2),
                truncated=False,
                status="ok",
            )
            for r in gold
            for model in models
        ]
        manifest = RunManifest(
            run_id=run,
            experiment=configs[name],
            dataset=datasets[name].manifest,
            models=models,
            canonical_labels=LABELS,
            environment={},
            counts={},
            cache_keys={},
            input_fingerprint=digest([r.model_dump() for r in inputs]),
            gold_fingerprint=digest([r.model_dump() for r in gold]),
            prediction_fingerprint=fingerprint(predictions),
        )
        save_run(run_dir(run), manifest, gold, predictions)

    save(ref.BASELINE, ref.BASELINE)
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", "0")
    return spec, models, save, datasets


class ToyModel:
    def predict(self, rows):
        return {r.example_id: Output([0.25, 0.5, 0.25], 3, False) for r in rows}


def synthetic_queue(index, plan, inputs, stop):
    for name in plan["budget"]["queues"][index]:
        track_b.snapshot(name, ToyModel(), inputs, index, digest(plan))


def test_track_b_public_full_synthetic_replay(reference, monkeypatch):
    import shutil

    from sentbench.artifacts import write_json
    from sentbench.public_layers import Rules

    root = Path(__file__).resolve().parents[1]
    roster = Path("manifests/public/stage1-candidates.toml")
    roster.parent.mkdir(parents=True)
    shutil.copyfile(root / roster, roster)
    spec, _, _, datasets = reference
    configs = ref.experiments(spec)
    monkeypatch.setattr(track_b.benchmark, "suite", lambda: spec)
    monkeypatch.setattr(track_b.benchmark, "experiments", lambda _: configs)
    monkeypatch.setattr(track_b.benchmark, "resolve_reference", lambda k: (configs[k], datasets[k]))
    rules = load_config("benchmarks", "public-layers", Rules)
    previous = {
        "marker_rules": rules.model_dump(),
        "runs": {
            k: {
                **two_stage._population(k, ds, rules, {}).specification(),
                "scoring": configs[k].scoring.model_dump(),
            }
            for k, ds in datasets.items()
        },
    }
    track_b.QUESTIONS.parent.mkdir(parents=True)
    write_json(track_b.QUESTIONS, previous)
    monkeypatch.setattr(track_b, "QUESTIONS_SHA", digest(previous))
    track_b.ROOT.mkdir()
    checks = {
        n: {
            "setup_seconds": 1,
            "validation_seconds": 1,
            "stress_seconds": 1,
            "validation": 50,
            "stress_rows": 50,
        }
        for code, names in track_b.check.families().items()
        if len(names) == 3
        for n in names
    }
    monkeypatch.setattr(
        track_b,
        "readiness",
        lambda: (
            {"length": 256, "micro_batch": 8},
            checks,
            {"policy": track_b.check.config(), "checkpoints": dict.fromkeys(checks, "toy")},
        ),
    )
    monkeypatch.setattr(track_b, "Classical", lambda *args: ToyModel())
    monkeypatch.setattr(track_b, "gpu_queue", synthetic_queue)
    status = track_b.run("prepare")
    assert status["logical_predictions"] == status["physical_predictions"] * 2
    assert status["populations"] == 8 and status["checkpoints"] == 21
    spec = status["spec"]
    hours = status["budget"]["recommended_hours"]
    with pytest.raises(ValueError, match="approval"):
        track_b.run("run", "different", hours)
    with pytest.raises(ValueError, match="approval"):
        track_b.run("run", spec, hours + 1)
    assert not track_b.EXECUTION.exists()
    track_b.run("run", spec, hours)
    with pytest.raises(ValueError, match="reserved"):
        track_b.run("run", spec, hours)
    monkeypatch.setattr(track_b, "readiness", lambda: pytest.fail("accessed weights"))
    assert track_b.run("score") == track_b.run("verify")
    monkeypatch.syspath_prepend(str(root / "scripts"))
    import track_b_public_audit

    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", "")
    track_b_public_audit.audit("scored")
    scored = track_b.read(track_b.ROOT / "scored/scores.json")
    assert scored["track"] == "B"
    languages = scored["runs"]["controlled-nusax"]["original"]["argmax"]
    assert languages["jav"]["comparisons"] == languages["ind"]["comparisons"]
    assert len(languages["equal_language_macro_f1"]) == 9
    assert set(languages["pooled"]["encoder_ranks"]["mean"].values()) == {1}
    assert "private-" not in json.dumps(scored)
    path = track_b.EXECUTION / "B02-13/smsa.json"
    rows = track_b.read(path)
    write_json(path, rows[:-1] + rows[:1])
    with pytest.raises(ValueError, match="coverage"):
        track_b.run("verify")


def test_completion_and_offline_replay(reference, monkeypatch, capsys):
    spec, models, save, datasets = reference
    calls = []

    def predict(name, run):
        calls.append(name)
        save(name, run)

    monkeypatch.setattr(inference, "predict", predict)
    frozen = ref.preflight(spec, models)
    ref.run_remaining(spec, models, frozen)
    ref.run_remaining(spec, models, ref.preflight(spec, models))
    assert calls == list(ref.REMAINING)
    datasets.clear()
    ref.replay(spec, models)
    path = Path("results/reference-v0-summary.txt")
    text = path.read_text()
    assert "private-" not in text + capsys.readouterr().out
    assert "controlled / official" in text
    nusax = json.loads((run_dir(ref.REMAINING[0]) / "reference-argmax.json").read_text())
    assert nusax["comparisons"]["groups"] == 3
    assert 0 < nusax["comparisons"]["pairs"][0]["valid_draws"] < 50
    assert nusax["language_comparisons"]["jav"] == nusax["comparisons"]
    assert nusax["scores"]["jav"]["cardiff"]["per_class"]["neutral"]["f1"] == 0.5
    assert nusax["equal_language_macro_f1"]["cardiff"] == pytest.approx(1 / 6)
    assert nusax["shared_errors"]["all"] == 2 * len(LANGUAGES)
    binary = run_dir(ref.REMAINING[2])
    primary = json.loads((binary / "reference-unrestricted.json").read_text())
    secondary = json.loads((binary / "reference-polarity_only.json").read_text())
    assert primary["prediction_fingerprint"] == secondary["prediction_fingerprint"]
    assert primary["scores"]["pooled"]["cardiff"]["neutral_prediction_rate"] == 1
    assert secondary["scores"]["pooled"]["cardiff"]["accuracy"] == 0.5
    assert secondary["shared_errors"]["all_by_gold"] == {"positive": 1}
    ref.replay(spec, models)
    assert path.read_text() == text
    assert calls == list(ref.REMAINING)


def test_interruption_never_retries(reference, monkeypatch):
    spec, models, _, _ = reference
    frozen = ref.preflight(spec, models)
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", "0,1")
    with pytest.raises(ValueError, match="free GPU"):
        ref.run_remaining(spec, models, frozen)
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", "1")

    def interrupt(name, run):
        raise RuntimeError("interrupted")

    monkeypatch.setattr(inference, "predict", interrupt)
    with pytest.raises(RuntimeError, match="interrupted"):
        ref.run_remaining(spec, models, frozen)
    with pytest.raises(FileNotFoundError):
        ref.preflight(spec, models)
    assert not run_dir(ref.REMAINING[1]).exists()


def test_group_drift_blocks_before_inference(reference):
    spec, models, _, datasets = reference
    rows = datasets[ref.REMAINING[0]].examples
    rows[0] = rows[0].model_copy(update={"source_group": "disconnected"})
    with pytest.raises(ValueError, match="connected group support"):
        ref.preflight(spec, models)


def test_official_double_family_and_language_contrasts(reference, monkeypatch):
    spec, models, save, datasets = reference
    name = ref.REMAINING[1]
    rows = datasets[name].examples
    extra = [
        r.model_copy(update={"example_id": r.example_id + "-second"})
        for r in rows
        if r.label == "negative"
    ]
    rows.extend(extra)
    monkeypatch.setitem(ref.NUSAX, "official", ((2, 1, 1), (1, 1, 1)))
    spec.sources["nusax"] = Sizes(official=len(rows), controlled=36)
    save(name, name)
    manifest, gold, systems = ref.check_saved(name, spec, models)
    for r in gold:
        if r.language == "jav":
            p = systems["cardiff"][r.example_id]
            systems["cardiff"][r.example_id] = p.model_copy(update={"label": r.label})
    result = ref.analyze(manifest, gold, systems, None)
    assert result["language_comparisons"]["jav"]["groups"] == 3
    assert result["scores"]["jav"]["cardiff"]["macro_f1"] == 1
    assert result["scores"]["ind"]["cardiff"]["macro_f1"] == pytest.approx(0.4 / 3)
    assert result["equal_language_macro_f1"]["cardiff"] == pytest.approx((1 + 11 * 0.4 / 3) / 12)
    assert result["scores"]["pooled"]["cardiff"]["macro_f1"] != pytest.approx(
        result["equal_language_macro_f1"]["cardiff"]
    )


def test_reversal_is_separate_from_exact_tie():
    def scores(value):
        return {"pooled": {"a": {"macro_f1": value}, "b": {"macro_f1": 0.5}}}

    results = {
        ("indolem", "unrestricted", "controlled"): scores(0.6),
        ("indolem", "unrestricted", "official"): scores(0.4),
        ("indolem", "polarity_only", "controlled"): scores(0.5),
        ("indolem", "polarity_only", "official"): scores(0.4),
    }
    _, primary, secondary = ref.protocol_gaps(results)
    assert primary.endswith("0.1000 / -0.1000 reversal")
    assert secondary.endswith("0.0000 / -0.1000 tie")


@pytest.fixture
def saved_layers(reference, monkeypatch):
    spec, models, save, datasets = reference
    monkeypatch.setattr(ref, "locked_suite", lambda: (spec, models))
    monkeypatch.setattr(inference, "predict", lambda *args: pytest.fail("Unexpected inference"))
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", "")
    for name in ref.REMAINING:
        rows = datasets[name].examples
        rows[0] = rows[0].model_copy(update={"text": "Ini nggak good? ❤️"})
        if name == "reference-v0-official-prdect_id":
            for i in range(3):
                rows.extend(
                    r.model_copy(
                        update={
                            "example_id": f"extra-{i}-{r.label}",
                            "source_group": f"extra-{i}-{r.label}",
                            "text": "kata " * (4 if i == 0 else 12),
                        }
                    )
                    for r in rows[:2]
                )
            spec.sources["prdect_id"] = Sizes(official=len(rows), controlled=2)
        save(name, name)
    return datasets


def test_combined_replay_matches_reference_without_writing_to_it(saved_layers):
    spec, models = ref.locked_suite()
    ref.replay(spec, models)
    folder = Path("private/layers/synthetic/auto")
    command = ["public-layers", "--run", "synthetic"]
    cli = CliRunner()
    output = cli.invoke(app, command, catch_exceptions=False)
    assert output.exit_code == 0 and json.loads(output.stdout)["runs"] == 8
    report = (folder / "report.md").read_text()
    scores = (folder / "scores.json").read_text()
    assert "Layer A" in report and "Layer B" in report
    assert (
        "| reference-v0-official-prdect_id | unrestricted | ind | length:short_vs_long |" in report
    )
    for private in ["Ini nggak", "synthetic fixture", "private-ind-", "source-negative"]:
        assert private not in scores + report + output.stdout
    runs = json.loads(scores)["runs"]
    product = runs["reference-v0-official-prdect_id"]["rules"]["unrestricted"]["layer_b"]["ind"]
    length = product["contrasts"]["length:short_vs_long"]
    assert length["selected"]["rows"] == length["reference"]["rows"] == 4
    assert length["comparisons"]["pairs"][0]["ci95"] == [0, 0]
    for name, run in runs.items():
        for rule, layers in run["rules"].items():
            original = run_dir(name) / f"reference-{rule}.json"
            assert layers["layer_a"] == json.loads(original.read_text())
            for lang, section in layers["layer_b"].items():
                counts = layers["layer_a"]["scores"][lang if name.endswith("nusax") else "pooled"]
                for feature, c in section["contrasts"].items():
                    if feature.startswith("marker:"):
                        assert (
                            c["selected"]["rows"] + c["reference"]["rows"]
                            == counts["cardiff"]["scored"]
                        )
                    else:
                        assert feature == "length:short_vs_long"
                assert ("marker:negation_marker" in section["contrasts"]) == (lang == "ind")
    binary = runs["reference-v0-official-indolem"]["rules"]
    for rule, fpr in [("unrestricted", 0), ("polarity_only", 1)]:
        contrast = binary[rule]["layer_b"]["ind"]["contrasts"]["marker:mixed_lexicon"]
        row = contrast["selected"]["models"]["cardiff"]
        assert row["negative_recall"] == fpr and row["negative_fpr"] is None
        assert row["macro_f1"] is None
        assert contrast["reference"]["models"]["cardiff"]["negative_fpr"] == fpr
    sentinel = run_dir(ref.BASELINE) / "reference-argmax.json"
    sentinel.write_text("preserve")
    assert cli.invoke(app, command, catch_exceptions=False).stdout == output.stdout
    assert sentinel.read_text() == "preserve"
    (folder / "report.md").write_text("modified")
    with pytest.raises(ValueError, match="Changed layer report"):
        public_layers.run("synthetic", "auto")
    assert (folder / "report.md").read_text() == "modified"


def test_layer_replay_stops_on_changed_frozen_text_or_missing_predictions(saved_layers):
    rows = saved_layers[ref.BASELINE].examples
    original = rows[0]
    rows[0] = original.model_copy(update={"text": "changed"})
    with pytest.raises(ValueError, match="differ from frozen01"):
        public_layers.run("drift", "auto")
    rows[0] = original
    (run_dir(ref.REMAINING[-1]) / "predictions.parquet").unlink()
    with pytest.raises(FileNotFoundError):
        public_layers.run("drift", "auto")
    assert not Path("private/layers/drift").exists()


@pytest.fixture
def evaluation_files():
    for name in ["manifests/public/stage1-candidates.toml", "docs/stages/04-question-review-id.md"]:
        path = Path(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((Path(__file__).resolve().parents[1] / path).read_bytes())
    return Path("private/evaluation/synthetic")


def test_prepare_without_predictions_and_replay_match_both_layers(saved_layers, evaluation_files):
    folder = evaluation_files
    cli = CliRunner()
    command = ["two-stage", "--run", "synthetic", "--step"]
    with pytest.raises(ValueError, match="prepare before score"):
        two_stage.run("synthetic", "score")
    Path("results").rename("unavailable")
    prepared = cli.invoke(app, [*command, "prepare"], catch_exceptions=False)
    assert prepared.exit_code == 0 and not Path("results").exists()
    status = json.loads(prepared.stdout)
    spec = json.loads(Path(status["spec"]).read_text())
    assert status["runs"] == 8 and status["spec_sha256"] == digest(spec)
    assert spec["runs"][ref.BASELINE]["sensitivity_rule"] is None
    binary_name = "reference-v0-official-indolem"
    assert spec["runs"][binary_name]["primary_rule"] == "unrestricted"
    assert spec["runs"][binary_name]["support"]["markers"]["ind:question_mark"] == {
        "present": 1,
        "absent": 1,
    }
    assert "prediction_fingerprint" not in json.dumps(spec)
    assert not (folder / "scored").exists()
    Path("unavailable").rename("results")
    public_layers.run("previous", "auto")
    original = Path("private/layers/previous/auto/scores.json")
    before = original.read_bytes()
    legacy = json.loads(before)["runs"]
    scored = cli.invoke(app, [*command, "score"], catch_exceptions=False)
    assert scored.exit_code == 0
    output = json.loads(scored.stdout)
    assert output["spec_sha256"] == status["spec_sha256"]
    text = Path(output["report"]).read_text()
    scores = (folder / "scored/scores.json").read_text()
    assert digest(json.loads(scores)) == output["sha256"]
    assert "No independent judgments" in text
    assert "| ind:question_mark present | cardiff | 1 | 0 | — |" in text
    for private in ("private-ind-", "synthetic fixture", "Ini nggak", "source-negative"):
        assert private not in text + scores + json.dumps(spec)
    for name, run in json.loads(scores)["runs"].items():
        assert run["review"] is None
        for rule, layer in legacy[name]["rules"].items():
            assert run["original"][rule] == layer["layer_a"]
            for marker, rules in run["markers"].items():
                language, feature = marker.split(":")
                assert language == "ind" or feature == "question_mark"
                old = layer["layer_b"][language]["contrasts"]["marker:" + feature]
                assert rules[rule]["comparisons"] == old["comparisons"]
                for side in ("selected", "reference"):
                    for model, row in old[side]["models"].items():
                        assert rules[rule][side]["models"][model]["confusion"] == row["confusion"]
    assert cli.invoke(app, [*command, "score"], catch_exceptions=False).stdout == scored.stdout
    assert original.read_bytes() == before


def test_freeze_rejects_drift_before_scoring(saved_layers, evaluation_files, monkeypatch):
    status = two_stage.run("synthetic", "prepare")
    rows = saved_layers[ref.BASELINE].examples
    original = rows[0]
    rows[0] = original.model_copy(update={"text": "Apakah benar?"})
    monkeypatch.setattr(
        ref, "check_saved", lambda *args: pytest.fail("read predictions before validation")
    )
    with pytest.raises(ValueError, match="Changed prepared"):
        two_stage.run("synthetic", "score")
    rows[0] = original
    path = Path(status["spec"])
    policy = json.loads(path.read_text())
    policy["runs"][ref.BASELINE]["primary_rule"] = "polarity_only"
    path.write_text(json.dumps(policy))
    with pytest.raises(ValueError, match="Changed prepared"):
        two_stage.run("synthetic", "score")
    assert not (evaluation_files / "scored").exists()


def test_two_stage_missing_saved_run_never_publishes_partial_scores(saved_layers, evaluation_files):
    two_stage.run("synthetic", "prepare")
    (run_dir(ref.REMAINING[-1]) / "predictions.parquet").unlink()
    with pytest.raises(FileNotFoundError):
        two_stage.run("synthetic", "score")
    assert not (evaluation_files / "scored").exists()


def test_expansion_freezes_reuses_and_blocks_repeated_inference(
    saved_layers, evaluation_files, monkeypatch, reference, capsys
):
    _, _, save, _ = reference
    for name, ds in saved_layers.items():
        ds.examples[-1] = ds.examples[-1].model_copy(update={"text": f"fixture {name}"})
        save(name, name)
    two_stage.run("synthetic", "prepare")
    replay = two_stage.run("synthetic", "score")
    monkeypatch.setattr(track_a, "REFERENCE", evaluation_files / "scored/scores.json")
    monkeypatch.setattr(track_a, "REFERENCE_SHA", replay["sha256"])
    budget = 2 * sum(len(d.examples) for d in saved_layers.values())
    monkeypatch.setattr(track_a, "BUDGET", budget)
    calls = []

    class Adapter:
        def __init__(self, model, settings):
            self.name = model.name

        def predict(self, batch):
            calls.extend([self.name] * len(batch))
            return {x.example_id: Output([0.8, 0.1, 0.1], 7, False) for x in batch}

    monkeypatch.setattr(inference, "load_adapter", Adapter)
    monkeypatch.setattr(inference, "environment", lambda *_: {"code_revision": "test"})
    monkeypatch.setattr(track_a.subprocess, "check_output", lambda *_args, **_kwargs: b"")
    monkeypatch.setenv("HF_HUB_OFFLINE", "1")
    with pytest.raises(ValueError, match="prepared"):
        track_a.run("run")
    status = track_a.run("prepare")
    assert status["requests"] == budget and not calls
    with pytest.raises(ValueError, match="Missing Track A execution"):
        track_a.run("score")
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", "0")
    with monkeypatch.context() as collision:
        collision.setattr(inference, "cache_key", lambda *_: "same")
        with pytest.raises(ValueError, match="prediction cache"):
            track_a.run("run")
        assert not calls and not (track_a.ROOT / "execution").exists()
    first = track_a.run("run")
    assert first["spec_sha256"] == status["spec_sha256"]
    assert len(calls) == budget and set(calls) == {"nuansa_large", "indonesian_roberta"}
    with pytest.raises(ValueError, match="already started"):
        track_a.run("run")
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", "")
    scored = track_a.run("score")
    scores = json.loads((track_a.ROOT / "scored/scores.json").read_bytes())
    assert digest(scores) == scored["sha256"] and scored == track_a.run("score")
    assert len(calls) == budget and len(scores["runs"]) == 8
    for run in scores["runs"].values():
        for report in run["original"].values():
            assert len(report["comparisons"]["pairs"]) == 15
            pooled = report["scores"]["pooled"]
            assert len(pooled) == 6
            assert pooled["nuansa_ensemble"]["confusion"] == pooled["nuansa_large"]["confusion"]
            assert pooled["indonesian_roberta"]["confusion"] != pooled["nuansa_large"]["confusion"]
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import track_a_tables

    monkeypatch.setattr(track_a_tables, "suite", lambda: reference[0])
    track_a_tables.render(scores)
    text = capsys.readouterr().out
    assert "Pooled macro-F1" in text and "official with ? A06" in text
    assert "private-ind-" not in text
    scores["runs"]["track-a-v1-controlled-smsa"]["original"]["argmax"]["comparisons"]["pairs"].pop()
    with pytest.raises(ValueError, match="missing or duplicate pair"):
        track_a_tables.render(scores)
    (run_dir("track-a-v1-official-smsa") / "predictions.parquet").unlink()
    with pytest.raises(FileNotFoundError):
        track_a.run("score")
    assert len(calls) == budget


def test_blinded_question_review_is_frozen_before_replay(saved_layers, evaluation_files):
    folder = evaluation_files
    folder.mkdir(parents=True)
    cli = CliRunner()

    def run(step):
        result = cli.invoke(
            app,
            ["two-stage", "--run", "synthetic", "--step", step, "--review"],
            catch_exceptions=False,
        )
        assert result.exit_code == 0
        return json.loads(result.stdout)

    def save(key, value):
        (folder / f"{key}.json").write_text(json.dumps(value))

    def read(key):
        return json.loads((folder / f"{key}.json").read_text())

    guide = sha256(layer_review.QUESTION_GUIDE.read_bytes()).hexdigest()
    save(
        "plan",
        {
            "assignment": {
                "guide_sha256": guide,
                "revision": "trial",
                "seed": 17,
                "reviewers": ["a", "b"],
                "adjudicator": "c",
                "languages": {key: ["ind"] for key in "abc"},
            },
            "sources": {
                "indolem": {
                    "authorization": "private authorization",
                    "expires": "2099-01-01",
                    "groups": 2,
                    "question_mark_groups": 1,
                }
            },
        },
    )
    Path("results").rename("unavailable")
    with pytest.raises(ValueError, match="Review plan present"):
        two_stage.run("synthetic", "prepare")
    assert run("sample") == {"sampled": 2}
    clearance = read("sample/worksheet")
    clearance.update(
        coordinator="coordinator", decisions=dict.fromkeys(clearance["decisions"], "safe")
    )
    save("clearance", clearance)
    assert run("packets")["reviewable"] == 2
    for slot in "AB":
        votes = read(f"packets/worksheet-{slot}")
        for item in read(f"packets/packet-{slot}")["items"]:
            marked = "?" in item["text"]
            votes["answers"][item["id"]].update(
                reason="private evidence",
                sentiment="neutral" if marked else "positive",
                function="information_request" if marked else "praise",
                form="genuine" if marked else "absent",
                context="sufficient",
            )
        save(f"answers-{slot}", votes)
    assert run("compare")["adjudication_required"] == 0
    save("resolution", read("compare/worksheet"))
    prepared = run("prepare")
    spec = read("prepared/spec")
    assert spec["review"]["guide_sha256"] == guide
    assert spec["review"]["sampling"]["indolem"]["question_mark_groups"] == 1
    with pytest.raises(ValueError, match="frozen"):
        two_stage.run("synthetic", "sample")
    Path("unavailable").rename("results")
    output = run("score")
    assert output["spec_sha256"] == prepared["spec_sha256"]
    scores = read("scored/scores")
    report = Path(output["report"]).read_text()
    for secret in ("private evidence", "private authorization", "private-ind-", "Ini nggak"):
        assert secret not in report + json.dumps([spec, scores])
    assert "ind:question_mark:present" in report
    assert scores["runs"][ref.BASELINE]["review"] is None
    for protocol in ("official", "controlled"):
        result = scores["runs"][f"reference-v0-{protocol}-indolem"]
        original = result["original"]["unrestricted"]["scores"]["pooled"]["cardiff"]
        assert original["accuracy"] == 0 and "neutral" not in original["gold_counts"]
        review = result["review"]
        assert review["slices"]["all"]["models"]["cardiff"]["accuracy"] == 0.5
        assert review["by_marker"]["ind:question_mark:present"]["sentiments"] == {"neutral": 1}
    assert run("score") == output
    (folder / "resolved").rename(folder / "removed")
    with pytest.raises(ValueError, match="resolved"):
        two_stage.run("synthetic", "score", review=True)
    assert not (folder / "resolved").exists()
    (folder / "removed").rename(folder / "resolved")
    votes = read("answers-A")
    next(iter(votes["answers"].values()))["reason"] = "changed"
    save("answers-A", votes)
    with pytest.raises(ValueError, match="Changed compare"):
        two_stage.run("synthetic", "score", review=True)


def test_blinded_review_and_overlay(saved_layers):
    base = Path("private/layers/review")
    base.mkdir(parents=True)
    guide = layer_review.GUIDE
    guide.parent.mkdir(parents=True)
    guide.write_bytes((Path(__file__).resolve().parents[1] / guide).read_bytes())
    plan = {
        "assignment": {
            "guide_sha256": sha256(guide.read_bytes()).hexdigest(),
            "revision": "test",
            "seed": 42,
            "reviewers": ["first", "second"],
            "adjudicator": "third",
            "languages": {key: ["ind", "eng"] for key in ("first", "second", "third")},
        },
        "sources": {"smsa": {"authorization": "synthetic", "expires": "2000-01-01", "groups": 3}},
    }

    def save(key, value):
        (base / f"{key}.json").write_text(json.dumps(value))

    def read(key):
        return json.loads((base / f"{key}.json").read_text())

    def run(step):
        return public_layers.run("review", step)

    save("plan", plan)
    with pytest.raises(ValueError, match="expired"):
        run("sample")
    plan["sources"]["smsa"]["expires"] = "2099-01-01"
    save("plan", plan)
    assert run("sample") == {"sampled": 3}
    with pytest.raises(ValueError, match="clearance"):
        run("packets")
    clearance = read("sample/worksheet")
    clearance["coordinator"] = "coordinator"
    clearance["decisions"] = {
        r["id"]: "exclude" if "nggak" in r["text"] else "safe" for r in read("sample/items")
    }
    save("clearance", clearance)
    assert run("packets")["reviewable"] == 2
    blind_ids = set()
    for slot in "AB":
        packet = read(f"packets/packet-{slot}")
        for item in packet["items"]:
            assert set(item) == {"id", "text"} and item["text"] == "synthetic fixture"
            assert item["id"] not in blind_ids
            blind_ids.add(item["id"])
        votes = read(f"packets/worksheet-{slot}")
        for tags in votes["answers"].values():
            tags.update(register="informal", reason="private evidence")
            tags["features"] = dict.fromkeys(tags["features"], "no")
            tags["features"]["sarcasm"] = "yes" if slot == "A" else "no"
            tags["features"]["question"] = "uncertain"
        save(f"answers-{slot}", votes)
    summary = run("compare")
    assert summary["adjudication_required"] == 2
    assert summary["agreement_counts"]["sarcasm"] == 0
    resolution = read("compare/worksheet")
    for i, key in enumerate(resolution["decisions"]):
        resolution["decisions"][key] = read("compare/disputed")[key]["votes"][i]
    first = next(iter(resolution["decisions"].values()))
    first["register"] = "formal"
    save("resolution", resolution)
    with pytest.raises(ValueError, match="agreed definite"):
        run("reviewed")
    first["register"] = "informal"
    save("resolution", resolution)
    result = run("reviewed")
    output = read("reviewed/scores")
    assert "private evidence" not in json.dumps(output)
    for protocol in ("controlled", "official"):
        smsa = output["runs"][f"reference-v0-{protocol}-smsa"]["rules"]["argmax"]
        contrasts = smsa["layer_b"]["ind"]["contrasts"]
        assert smsa["layer_a"]["scores"]["pooled"]["cardiff"]["scored"] == 3
        for side in ("selected", "reference"):
            assert contrasts["review:sarcasm"][side]["rows"] == 1
            assert contrasts["review:question"][side]["rows"] == 0
    assert run("reviewed") == result
    votes = read("answers-A")
    next(iter(votes["answers"].values()))["reason"] = "edited"
    save("answers-A", votes)
    with pytest.raises(ValueError, match="Changed compare"):
        run("reviewed")
