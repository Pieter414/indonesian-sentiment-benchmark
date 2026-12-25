import json

import numpy as np
import pytest
from typer.testing import CliRunner

from sentbench import benchmark
from sentbench.artifacts import digest, write_json
from sentbench.cli import app
from sentbench.datasets.audit import POLICY
from sentbench.datasets.public import SOURCES, metadata
from sentbench.datasets.stage4 import folder
from sentbench.evaluation.contrasts import (
    Estimate,
    diagnostic_tests,
    estimate,
    holm,
    interactions,
    natural_scores,
    natural_test,
)
from sentbench.evaluation.metrics import macro_f1
from sentbench.planning import Plan, diagnostic_probabilities, natural_rates, run
from sentbench.registry import load_config, resolve


def test_reference_suite_replays_separate_public_protocols(monkeypatch):
    cli = CliRunner()
    catalog = cli.invoke(app, ["benchmark-v0"], catch_exceptions=False)
    assert catalog.exit_code == 0
    assert not json.loads(catalog.output)["verified"]
    spec = benchmark.suite()
    assert spec.sources["smsa"].controlled == 492
    assert len(benchmark.experiments(spec)) == 8
    with pytest.raises(ValueError, match="GPU server checkout containing frozen01"):
        resolve("reference-v0-controlled-smsa")
    assert not folder(spec.audit).exists()
    # Exercise the real Stage 4 fingerprint loader with tiny synthetic stand-ins.
    small = benchmark.Sizes(official=2, controlled=1)
    spec = spec.model_copy(update={"sources": dict.fromkeys(SOURCES, small)})
    monkeypatch.setattr(benchmark, "suite", lambda: spec)
    directory = folder(spec.audit)
    directory.mkdir(parents=True)
    for protocol in ("official", "controlled"):
        fingerprints = {}
        for source, contract in SOURCES.items():
            name = f"stage4-frozen01-{protocol}-{source}-test"
            split = {
                "manifest": {
                    "name": name,
                    "task": contract.task,
                    "population": "public",
                    "version": "synthetic-test",
                    "license": "test",
                    "split": "test",
                    "source": contract.revision,
                },
                "examples": [
                    {
                        "example_id": str(i),
                        "text": "fixture",
                        "domain": "test",
                        "platform": "test",
                        "language": "ind",
                        "source_group": str(i),
                        "split": "test",
                        "label": "negative",
                    }
                    for i in range(getattr(small, protocol))
                ],
            }
            write_json(directory / f"{name}.json", split)
            fingerprints[name] = digest(split)
        write_json(
            directory / f"{protocol}.json",
            {
                "version": "synthetic-test",
                "protocol": protocol,
                "policy": POLICY,
                "fingerprints": fingerprints,
                "sources": metadata(set(SOURCES)),
                "code_revision": spec.revision,
                "cross_split": 0,
            },
        )
    checked = cli.invoke(app, ["benchmark-v0", "--verify"], catch_exceptions=False)
    assert checked.exit_code == 0
    assert json.loads(checked.output)["verified"]
    for name in benchmark.experiments(spec):
        exp, dataset, models = resolve(name)
        assert len(models) == 3
        assert dataset.manifest.split == "test"
        binary = dataset.manifest.task == "sentiment_binary"
        assert exp.scoring.binary_rule == ("unrestricted" if binary else None)
    with pytest.raises(ValueError, match="Unknown"):
        resolve("reference-v0-controlled-smsa-train")
    write_json(directory / "stage4-frozen01-controlled-smsa-test.json", {})
    with pytest.raises(ValueError, match="fingerprint"):
        resolve("reference-v0-controlled-smsa")
    write_json(directory / "official.json", {})
    with pytest.raises(ValueError, match="verified Stage 4"):
        resolve("reference-v0-official-nusax")


def test_paired_interactions_direction_shared_baseline_and_roster():
    hits = np.ones((4, 7, 3, 3, 2))
    hits[0, :, :, 1, 1] = 0
    hits[1, :, :, 2, 0] = 0
    tests = diagnostic_tests(hits, 200)
    assert tests["C2"].observed == 0.25
    assert tests["C3"].observed == -0.25
    assert tests == diagnostic_tests(hits, 200)
    hits[2, :, :, 0, 1] = 0
    assert np.allclose(interactions(hits).mean(axis=(0, 1, 2)), [0, -0.5])
    assert diagnostic_tests(hits[:1]) == {}
    with pytest.raises(ValueError):
        interactions(hits[:, :-1])
    hits[1, 0, 0, 2, 0] = np.nan
    with pytest.raises(ValueError):
        interactions(hits)


def test_centered_bootstrap_and_holm_keep_family_size_three():
    stat = estimate(0.25, np.array([0, 0.25, 0.375, np.nan]), np.array([0, 0.25, 0.5]))
    assert stat.p == 0.5
    assert stat.valid_draws == 3
    assert stat.seed_sd == 0.25

    def test(p):
        return Estimate(0, -1, 1, p, 10, 0)

    assert holm({"C2": test(0.01)}) == {"C2": 0.03}
    assert holm({"C1": test(0.01), "C2": test(0.012), "C3": test(0.04)}) == {
        "C1": 0.03,
        "C2": 0.03,
        "C3": 0.04,
    }


def test_c1_pools_domain_normalized_counts_before_f1_and_resamples_groups():
    counts = np.tile(np.eye(3), (5, 4, 3, 1, 1))
    counts[0, 0, :, 0] = [0, 1, 0]
    ref = sum(counts[:, 0, 0])
    expected = 1 - macro_f1(ref)
    assert np.allclose(natural_scores(counts), expected)
    counts[0] *= 20
    assert np.allclose(natural_scores(counts), expected)
    # Each of the two connected groups contributes to all five domains.
    blocks = np.stack([counts, np.tile(np.eye(3), counts.shape[:3] + (1, 1))])
    stat = natural_test(blocks, np.zeros(2), draws=200)
    assert stat.valid_draws == 200 and stat.lower == 0 and stat.upper == pytest.approx(expected)
    blocks[:, :, :, :, 1] = 0
    assert natural_test(blocks, np.zeros(2)) is None
    blocks[0, 0, 0, 0, 0, 0] += 1
    with pytest.raises(ValueError, match="Unpaired"):
        natural_test(blocks, np.zeros(2))


@pytest.mark.parametrize(
    "name",
    [
        "stage5-smoke",
        "stage5-v0",
        "stage5-natural",
        "stage5-diagnostics",
        "stage5-f3",
        "stage5-f3-minimum",
    ],
)
def test_population_effects_and_accounting(name):
    plan = load_config("simulations", name, Plan)
    for s in plan.scenarios:
        p = diagnostic_probabilities(s).mean(axis=(0, 1))
        assert np.allclose((p[0, 1] - p[0, 0]) - (p[1:, 1] - p[1:, 0]), s.effects[1:])
        mix, keep, rates = natural_rates(s)
        p = rates[..., None, None]
        joint = (mix * keep)[:, None, None, :, None] * np.where(np.eye(3), p, (1 - p) / 2)
        assert natural_scores(joint).mean() == pytest.approx(s.effects[0], abs=1e-10)
    tiny = plan.model_copy(update={"draws": 30, "replicates": 3})
    result = run(tiny)
    assert result == run(tiny)
    for d in result["designs"]:
        for study in d["studies"]:
            for stat in study["contrasts"].values():
                assert stat["supported"] + sum(stat["unsupported"].values()) == 3
                assert stat["support_and_precision"]["denominator"] == 3


def test_no_surviving_families_cannot_count_as_success():
    plan = load_config("simulations", "stage5-smoke", Plan)
    rejected = plan.scenarios[1].model_copy(update={"rejection": 1})
    result = run(plan.model_copy(update={"scenarios": [rejected], "designs": [plan.designs[0]]}))
    row = result["designs"][0]
    assert row["submitted_texts"] == 32
    assert row["first_pass_person_hours"] == 0.5
    for stat in row["studies"][0]["contrasts"].values():
        assert stat["power"]["rate"] == 0
        assert stat["conditional_coverage"] is None
        assert stat["unsupported"] == {"family_support": plan.replicates}
        assert not stat["passes_planning_targets"]
