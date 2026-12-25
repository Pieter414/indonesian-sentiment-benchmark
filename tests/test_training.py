from copy import deepcopy
from pathlib import Path
from shutil import copyfile

import pytest

from sentbench.artifacts import digest, write_json
from sentbench.datasets.public import SOURCES
from sentbench.schemas import LABELS, Dataset, DatasetManifest, Example
from sentbench.training import __main__ as cli
from sentbench.training import final, pilots, preflight, search


@pytest.fixture
def plan(workspace):
    root = Path(__file__).resolve().parents[1]
    for path in (
        Path("manifests/public/stage1-candidates.toml"),
        Path("manifests/public/track-b-search-files.json"),
        Path("uv.lock"),
    ):
        path.parent.mkdir(parents=True, exist_ok=True)
        copyfile(root / path, path)
    return pilots.plan()


@pytest.fixture
def splits(monkeypatch):
    monkeypatch.setattr(pilots, "SIZES", {"train": 3, "validation": 3})
    return {
        split: Dataset(
            manifest=DatasetManifest(
                name=f"stage4-frozen01-controlled-smsa-{split}",
                population="public",
                task="sentiment_3class",
                version="fixture",
                source=SOURCES["smsa"].revision,
                license="synthetic fixture",
                split=split,
            ),
            examples=[
                Example(
                    example_id=f"{split}-{label}",
                    source_group=f"{split}-{i}",
                    split=split,
                    domain="fixture",
                    platform="fixture",
                    language="ind",
                    label=label,
                    text="uji",
                )
                for i, label in enumerate(LABELS)
            ],
        )
        for split in pilots.SIZES
    }


def inventory(splits):
    ids = {s: [r.example_id for r in d.examples] for s, d in splits.items()}
    return {"version": "fixture", **ids}, {s: digest(d.model_dump()) for s, d in splits.items()}


def test_frozen_inventory_is_exact_and_disjoint(splits):
    ids, pins = inventory(splits)
    train, dev = pilots.checked_splits(splits, ids, pins)
    assert {x.example_id for x in train[0]} == set(ids["train"])
    assert not hasattr(dev[0][0], "label")
    with pytest.raises(ValueError, match="Only training"):
        pilots.checked_splits({**splits, "test": splits["validation"]}, ids, pins)
    with pytest.raises(ValueError, match="validation changed"):
        pilots.checked_splits(splits, {**ids, "validation": ids["train"]}, pins)
    rows = splits["validation"].examples
    rows[0] = rows[0].model_copy(update={"text": "berubah"})
    with pytest.raises(ValueError, match="validation changed"):
        pilots.checked_splits(splits, ids, pins)
    rows[0] = rows[0].model_copy(update={"source_group": "train-0"})
    with pytest.raises(ValueError, match="Cross-split"):
        pilots.checked_splits(splits, *inventory(splits))


def test_pilot_schedule_covers_tail_once(plan):
    batches = list(pilots.windows(10520, plan["effective_batch"], plan["seed"]))
    assert len(batches) == 329 and len(batches[-1]) == 24
    assert sorted(i for b in batches for i in b) == list(range(10520))
    assert batches == list(pilots.windows(10520, 32, 42))
    assert batches != list(pilots.windows(10520, 32, 13))


def test_validation_replay_rejects_wrong_ids_probabilities_and_scores(splits, tmp_path):
    gold = splits["validation"].examples
    rows = {r.example_id: [int(r.label == label) for label in LABELS] for r in gold}
    result = pilots.score(gold, rows)
    assert result["macro_f1"] == 1
    with pytest.raises(ValueError, match="Incomplete"):
        pilots.score(gold, {**rows, "other": [0, 0, 1]})
    for bad in ([0.0, 0.0], [float("nan"), 1, 0], [0, 0, 0]):
        with pytest.raises(ValueError, match="probabilities"):
            pilots.score(gold, {**rows, gold[0].example_id: bad})
    report = {
        "spec": "fixture",
        "model": tmp_path.name,
        "metrics": result,
        "predictions": digest(rows),
        "reload": "passed",
    }
    write_json(tmp_path / "probabilities.json", rows)
    write_json(tmp_path / "report.json", report)
    assert pilots.replay(tmp_path, gold, "fixture")["metrics"]["macro_f1"] == 1
    result["macro_f1"] = 0
    write_json(tmp_path / "report.json", report)
    with pytest.raises(ValueError, match="mismatch"):
        pilots.replay(tmp_path, gold, "fixture")


def test_reservation_requires_both_checks_and_survives_interruption(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "ROOT", tmp_path)
    smoke = {"spec": "s", "gpu": "g", "passed": {}}
    for code in pilots.CODES:
        write_json(tmp_path / "smoke.json", smoke)
        with pytest.raises(ValueError, match="Both encoders"):
            cli.reserve("s", "g")
        smoke["passed"][code] = {"initial_loss": 1, "final_loss": 0.1, "max_reload_delta": 0}
    write_json(tmp_path / "smoke.json", smoke)
    with pytest.raises(ValueError, match="Both encoders"):
        cli.reserve("changed", "g")
    cli.reserve("s", "g")
    with pytest.raises(ValueError, match="already started"):
        cli.reserve("s", "g")


def test_accumulation_matches_full_batch_and_reloads(tmp_path: Path, plan):
    torch = pytest.importorskip("torch")
    hf = pytest.importorskip("transformers")
    from sentbench.training.encoders import Classifier, fit, probabilities, verify_reload

    torch.manual_seed(42)
    config = hf.BertConfig(
        vocab_size=20,
        hidden_size=8,
        num_hidden_layers=1,
        num_attention_heads=2,
        intermediate_size=16,
        hidden_dropout_prob=0.0,
        attention_probs_dropout_prob=0.0,
    )
    encoder = hf.AutoModel.from_config(config, add_pooling_layer=False, attn_implementation="sdpa")
    model = Classifier(encoder, 0, 42)
    other = deepcopy(model)
    cfg = {**plan, "effective_batch": 4, "micro_batch": 2, "dropout": 0}
    ids = [[1, 3, 5], [1, 4], [1, 9]] * 5
    labels = [0, 1, 2] * 5
    cpu = torch.device("cpu")
    before = probabilities(model, ids, 0, 2, cpu)
    stats = fit(model, ids, labels, 0, cfg, cpu)
    fit(other, ids, labels, 0, {**cfg, "micro_batch": 4}, cpu)
    assert stats["steps"] == 4 and stats["examples"] == len(ids)
    pred = probabilities(model, ids, 0, 2, cpu)
    assert not torch.equal(before, pred)
    torch.testing.assert_close(pred, probabilities(other, ids, 0, 2, cpu), rtol=0, atol=1e-6)
    path = tmp_path / "tiny.safetensors"
    assert verify_reload("B02", model, cfg, path, ids, 0, cpu, pred) == 0


def test_search_requires_complete_histories_and_uses_fixed_ties(plan):
    cfg = preflight.plan()
    trials = {
        name: [
            {
                "learning_rate": rate,
                "epoch": e,
                "metrics": {"macro_f1": 0.85 if e >= 2 else 0.8, "scored": 1252},
            }
            for e in range(1, 6)
        ]
        for name, (_, rate) in search.matrix(cfg).items()
    }
    assert len(trials) == 21
    winners = search.choose(cfg, trials)
    assert len(winners) == 7
    assert all(r["learning_rate"] == 1e-5 and r["epoch"] == 2 for r in winners.values())
    trials["B04-5e-05"][0]["metrics"]["macro_f1"] = 0.85
    assert search.choose(cfg, trials)["B04"]["learning_rate"] == 5e-5
    trials["B04-5e-05"].pop()
    with pytest.raises(ValueError, match="incomplete validation history"):
        search.choose(cfg, trials)
    trials.pop("B04-5e-05")
    with pytest.raises(ValueError, match="all 21"):
        search.choose(cfg, trials)


def test_preflight_budget_and_reservation_require_all_encoders(plan, tmp_path):
    cfg = preflight.plan()
    reports = {
        code: {
            "code": code,
            "plan": digest(cfg),
            "runtime": {"revision": "test"},
            "gpu": {"device": "fixture", "cuda": "fixture"},
            "training_audit": {"rows": 10520},
            "max_reload_delta": 0,
            "stress_length": 256,
            "smoke": {"steps": 48, "initial_loss": 1, "final_loss": 0.1, "max_reload_delta": 0},
            "timing_steps": 36,
            "update_seconds": [0.1, 0.2, 0.3, 0.4, 0.5],
            "setup_seconds": 5,
            "validation_seconds_per_row": 0.01,
            "reload_overhead_seconds": 10,
        }
        for code in preflight.CODES
    }
    budget = preflight.estimate(cfg, reports)
    assert budget["total"]["median"] == pytest.approx(
        21 * (5 + 5 * (329 * 0.3 + 2 * 12.52 + 10)) / 3600
    )
    assert sorted(name for queue in budget["queues"] for name in queue) == sorted(
        search.matrix(cfg)
    )
    folder = tmp_path / "reservation"
    for approval, hours in (("wrong", 100), (digest(budget), 0)):
        with pytest.raises(ValueError, match="approval"):
            search.reserve(folder, {}, budget, approval, hours)
        assert not folder.exists()
    search.reserve(folder, {}, budget, digest(budget), 100)
    with pytest.raises(FileExistsError):
        search.reserve(folder, {}, budget, digest(budget), 100)
    reports["B05"]["smoke"]["max_reload_delta"] = 0.1
    with pytest.raises(ValueError, match="B05"):
        preflight.estimate(cfg, reports)
    reports.pop("B05")
    with pytest.raises(ValueError, match="seven"):
        preflight.estimate(cfg, reports)


def test_synthetic_profile_repeats_with_seed_and_retains_lengths(plan):
    cfg = preflight.plan()
    ids = preflight.synthetic_ids([12, 30], 100, 2, cfg)
    assert ids == preflight.synthetic_ids([12, 30], 100, 2, cfg)
    assert len(ids) == 192 and {len(r) for r in ids} == {12, 30}
    assert all(r[0] == 2 and min(r[1:]) >= 5 and max(r) < 100 for r in ids)


def test_independent_development_audit_checks_argmax_ties_and_scores(splits, monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    from track_b_audit import check_epoch

    gold = splits["validation"].examples
    probabilities = [[0.5, 0.5, 0], [0, 1, 0], [0.6, 0, 0.4]]
    rows = {r.example_id: p for r, p in zip(gold, probabilities, strict=True)}
    entry = {"metrics": pilots.score(gold, rows)}
    check_epoch(gold, rows, entry)
    entry["metrics"]["macro_f1"] = 1
    with pytest.raises(ValueError, match="macro-F1 mismatch"):
        check_epoch(gold, rows, entry)


def test_synthetic_multiepoch_search_replays_and_detects_corruption(plan, splits, tmp_path):
    torch = pytest.importorskip("torch")
    hf = pytest.importorskip("transformers")
    from sentbench.training.encoders import Classifier, encode

    class Tokenizer:
        cls_token_id, pad_token_id = 1, 0

        def __call__(self, texts, **kwargs):
            return {"input_ids": [[1, 3 + i, 2] for i in range(len(texts))]}

    cfg = {**preflight.plan(), "learning_rate": 2e-5, "effective_batch": 2, "micro_batch": 1}
    train, dev = pilots.checked_splits(splits, *inventory(splits))
    tok = Tokenizer()
    _, audit = encode(tok, train[0], cfg["length"])
    torch.manual_seed(cfg["seed"])
    config = hf.BertConfig(
        vocab_size=20,
        hidden_size=8,
        num_hidden_layers=1,
        num_attention_heads=2,
        intermediate_size=16,
    )
    backbone = hf.AutoModel.from_config(config, add_pooling_layer=False, attn_implementation="sdpa")
    model = Classifier(backbone, cfg["dropout"], cfg["seed"])
    modes = []
    model.register_forward_pre_hook(lambda module, args: modes.append(module.training))
    result = search.train_trial(
        tmp_path, "B02", cfg, tok, model, train, dev, audit, torch.device("cpu")
    )
    assert sum(modes) == 15
    assert result["training"]["steps"] == 10 and result["training"]["examples"] == 15
    assert len(result["history"]) == 5
    write_json(tmp_path / "report.json", {**result, "identity": "test"})
    replay = search.verify_trial(tmp_path, dev[1], "test")
    assert replay["best_epoch"] == min(replay["history"], key=search.rank)["epoch"]
    write_json(tmp_path / "epoch-3.json", {})
    with pytest.raises(ValueError, match="replay"):
        search.verify_trial(tmp_path, dev[1], "test")


def test_final_matrix_locks_three_seeds_and_selected_settings(plan):
    cfg = preflight.plan()
    reports = {}
    for name, (code, rate) in search.matrix(cfg).items():
        reports[name] = {
            "history": [
                {
                    "learning_rate": rate,
                    "epoch": e,
                    "metrics": {
                        "macro_f1": 0.9 if e == 2 and rate == 2e-5 else 0.8,
                        "scored": 1252,
                    },
                }
                for e in range(1, 6)
            ],
            "train": {},
            "validation": {},
            "gpu": {"device": "fixture", "cuda": "fixture"},
        }
    winners = search.choose(cfg, {n: r["history"] for n, r in reports.items()})
    selection = {"winners": winners}
    pins = {
        "name": final.ROOT.name,
        "seeds": [13, 37, 71],
        "search_plan": digest(cfg),
        "reports": digest(reports),
        "selection": digest(selection),
    }
    seconds = dict.fromkeys(reports, 100)
    schedule = final.make_schedule(cfg, pins, selection, reports, seconds)
    expected = {f"{code}-{seed}" for code in preflight.CODES for seed in (13, 37, 71)}
    assert sorted(name for q in schedule["queues"] for name in q) == sorted(expected)
    for name, run in schedule["runs"].items():
        assert name == f"{run['code']}-{run['seed']}"
        assert run["epoch"] == 2 and run["learning_rate"] == 2e-5
    with pytest.raises(ValueError, match="seeds"):
        final.make_schedule(cfg, {**pins, "seeds": [13, 37, 42]}, selection, reports, seconds)
    changed = deepcopy(selection)
    changed["winners"]["B02"]["epoch"] = 3
    with pytest.raises(ValueError, match="inputs changed"):
        final.make_schedule(cfg, pins, changed, reports, seconds)
    with pytest.raises(ValueError, match="histories"):
        final.make_schedule(cfg, {**pins, "selection": digest(changed)}, changed, reports, seconds)


def test_final_training_is_exact_prefix_and_replays(plan, splits, tmp_path):
    torch = pytest.importorskip("torch")
    hf = pytest.importorskip("transformers")
    from safetensors.torch import load_file

    from sentbench.training.encoders import Classifier, encode, fit, train_fixed

    class Tokenizer:
        cls_token_id, pad_token_id = 1, 0

        def __call__(self, texts, **kwargs):
            return {"input_ids": [[1, 3 + i, 2] for i in range(len(texts))]}

    cfg = {
        **preflight.plan(),
        "seed": 13,
        "learning_rate": 5e-5,
        "effective_batch": 2,
        "micro_batch": 1,
    }
    train, dev = pilots.checked_splits(splits, *inventory(splits))
    tok = Tokenizer()
    ids, audit = encode(tok, train[0], cfg["length"])
    torch.manual_seed(cfg["seed"])
    config = hf.BertConfig(
        vocab_size=20,
        hidden_size=8,
        num_hidden_layers=1,
        num_attention_heads=2,
        intermediate_size=16,
    )
    model = Classifier(
        hf.AutoModel.from_config(config, add_pooling_layer=False, attn_implementation="sdpa"),
        cfg["dropout"],
        cfg["seed"],
    )
    cpu = torch.device("cpu")
    expected = {}

    def snapshot(epoch):
        if epoch == 2:
            expected.update(deepcopy(model.state_dict()))

    fresh = deepcopy(model)
    rng = torch.get_rng_state()
    fit(model, ids, [LABELS.index(g.label) for g in train[1]], 0, cfg, cpu, on_epoch=snapshot)
    torch.set_rng_state(rng)
    folder = tmp_path / "B02"
    folder.mkdir()
    run = {
        "code": "B02",
        "seed": 13,
        "epoch": 2,
        "learning_rate": 5e-5,
        "train": audit,
        "validation": audit,
    }
    write_json(folder / "settings.json", run)
    train_fixed(folder, tok, fresh, cfg, train, dev, audit, "spec", cpu, stop_after=2)
    saved = load_file(folder / "model.safetensors")
    assert all(torch.equal(saved[k], value) for k, value in expected.items())
    result = final.verify(folder, dev[1], "spec", run, cfg)
    assert result["steps"] == 4 and result["schedule_steps"] == 10
    with pytest.raises(ValueError, match="mismatch"):
        final.verify(folder, dev[1], "spec", {**run, "seed": 37}, cfg)
    with (folder / "model.safetensors").open("ab") as file:
        file.write(b"corrupted")
    with pytest.raises(ValueError, match="mismatch"):
        final.verify(folder, dev[1], "spec", run, cfg)


def test_final_dispatch_replays_all_seeds_and_blocks_repeat(plan, splits, monkeypatch):
    cfg = preflight.plan()
    root = final.ROOT
    root.mkdir(parents=True)
    dataset = pilots.checked_splits(splits, *inventory(splits))
    monkeypatch.setattr(pilots, "supervision", lambda _: dataset)
    gold = dataset[1][1]
    runs = {
        f"{code}-{seed}": {
            "code": code,
            "seed": seed,
            "learning_rate": 5e-5,
            "epoch": 2,
            "train": {},
            "validation": {},
        }
        for code in preflight.CODES
        for seed in (13, 37, 71)
    }
    schedule = {
        "pins": {"search_plan": digest(cfg), "seeds": [13, 37, 71]},
        "runs": runs,
        "queues": [list(runs)[::2], list(runs)[1::2]],
        "recommended_hours": 2.8,
    }
    spec = digest(schedule)
    write_json(root / "prepared.json", schedule)
    monkeypatch.setattr(final, "checked_plan", lambda _: (cfg, schedule))

    def simulated_worker(args, *, env, timeout, **kwargs):
        assert timeout <= 2.8 * 1800 and env["HF_HUB_OFFLINE"] == "1"
        name = args[-2]
        run = runs[name]
        folder = final.RUNS / name / run["code"]
        folder.mkdir()
        write_json(folder / "settings.json", run)
        rows = {r.example_id: [int(r.label == y) for y in LABELS] for r in gold}
        if run["seed"] == 71:
            rows[gold[0].example_id] = [0, 1, 0]
        write_json(folder / "probabilities.json", rows)
        weights = folder / "model.safetensors"
        weights.write_bytes(name.encode())
        report = {
            **run,
            "model": run["code"],
            "spec": spec,
            "reload": "passed",
            "steps": 2,
            "examples": 6,
            "schedule_steps": 5,
            "warmup_steps": 1,
            "max_reload_delta": 0,
            "training_seconds": 1e-9,
            "metrics": pilots.score(gold, rows),
            "predictions": digest(rows),
            "checkpoint": pilots.sha256(weights),
        }
        write_json(folder / "report.json", report)
        write_json(folder / "completed.json", digest(report))

    monkeypatch.setattr(final.subprocess, "run", simulated_worker)
    with pytest.raises(ValueError, match="budget"):
        final.dispatch(spec, 1.0)
    summary = final.dispatch(spec, 2.8)
    assert all(r["sd"] > 0 and r["values"][:2] == [1, 1] for r in summary["scores"].values())
    assert final.replay()["reports"] == summary["reports"]
    with pytest.raises(FileExistsError):
        final.dispatch(spec, 2.8)
    (final.RUNS / "B02-13").rename(root / "missing")
    with pytest.raises(ValueError, match="Incomplete"):
        final.replay()
