import json
from pathlib import Path

import pytest

from sentbench import inference
from sentbench import reference_v0 as ref
from sentbench.artifacts import digest, fingerprint, run_dir, save_run
from sentbench.benchmark import Sizes, experiments, suite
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
