import json
from hashlib import sha256
from pathlib import Path

import pytest
from typer.testing import CliRunner

from sentbench import inference, layer_review, public_layers
from sentbench import reference_v0 as ref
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
