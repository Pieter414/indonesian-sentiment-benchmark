import json
import runpy
from pathlib import Path

import pytest
from pydantic import ValidationError
from typer.testing import CliRunner

from sentbench.artifacts import digest
from sentbench.capacity import Capacity, assess, workload
from sentbench.cli import app
from sentbench.evaluation.contrasts import BOOTSTRAP_SEED, DRAWS
from sentbench.planning import Design, Plan, rate, run
from sentbench.registry import load_config


@pytest.fixture
def capacity():
    return load_config("simulations", "capacity", Capacity)


@pytest.mark.parametrize("name", ["stage5-f3", "stage5-f3-minimum"])
def test_f3_charges_both_readers_and_keeps_the_screen_provisional(name, capsys):
    plan = load_config("simulations", name, Plan)
    capacity = load_config("simulations", "capacity-f3", Capacity)
    result = run(plan.model_copy(update={"draws": 30, "replicates": 2}))
    report = assess(capacity, result)
    assert not report["full_simulation_resolution"]
    assert all(b["least_cost_index"] is None for b in report["budgets"].values())
    for design, row in zip(plan.designs, report["designs"], strict=True):
        assert design.controls > 0 and design.controls % 2 == 0
        tasks = row["workload"]["trial"]["mean_task_hours"]
        for role, seconds in zip(
            ("reviewer_a", "reviewer_b"), plan.seconds_per_review, strict=True
        ):
            assert tasks[role]["first_pass"] == pytest.approx(design.texts * seconds / 3600)
            assert tasks[role]["validation"] > 0
        assert tasks["author"]["writing"] > 0
        assert (
            row["submitted_texts"] == 5 * design.per_domain + 6 * design.families + design.controls
        )
    render = runpy.run_path(str(Path(__file__).parents[1] / "scripts/stage5_report.py"))["render"]
    render(result, capacity)
    html = capsys.readouterr().out
    assert "Preliminary screen" in html
    assert "<th>P90 total</th>" in html
    assert "P90 covers at least 90% of simulated workloads" in html
    for row in report["designs"]:
        for effort in row["workload"].values():
            mean = effort["mean_person_hours"]
            budget = effort["marginal_budget_quantile_hours"]["total"]
            assert f"<td>{mean:.1f}</td><td>{budget:.1f}</td></tr>" in html


@pytest.mark.parametrize(("probability", "label"), [(0.5, "50"), (0.975, "97.5")])
def test_staffing_uses_configured_percentile(capacity, probability, label, capsys):
    plan = load_config("simulations", "stage5-smoke", Plan)
    result = run(plan.model_copy(update={"draws": 30, "replicates": 2}))
    config = capacity.model_copy(update={"min_joint_budget_probability": probability})
    render = runpy.run_path(str(Path(__file__).parents[1] / "scripts/stage5_report.py"))["render"]
    render(result, config)
    html = capsys.readouterr().out
    assert f"<th>P{label} total</th>" in html
    assert f"P{label} covers at least {label}% of simulated workloads" in html
    assert "P90" not in html
    for row in assess(config, result)["designs"]:
        for effort in row["workload"].values():
            budget = effort["marginal_budget_quantile_hours"]["total"]
            assert f"<td>{budget:.1f}</td></tr>" in html


def test_linked_simulation_through_capacity_cli():
    cli = CliRunner()
    aggregate = cli.invoke(
        app, ["simulate-stage5", "--config", "stage5-linked-smoke"], catch_exceptions=False
    )
    assert aggregate.exit_code == 0
    report = cli.invoke(app, ["assess-capacity"], input=aggregate.stdout, catch_exceptions=False)
    assert report.exit_code == 0
    summary = json.loads(report.stdout)
    assert summary["simulation"]["scenarios"][1]["cross_domain_fraction"] == 1
    linked = json.loads(aggregate.stdout)["designs"][0]["studies"][1]
    assert linked["mean_retained_groups"]["natural"] <= 6
    c1 = linked["contrasts"]["C1"]
    assert c1["unsupported"]["invalid_draws"] > 0
    assert "domain_groups" not in c1["unsupported"]
    assert c1["supported"] + sum(c1["unsupported"].values()) == 12
    assert summary["budgets"]["expanded"]["least_cost_index"] is None


def test_all_submissions_consume_time_even_if_none_can_pass_support(capacity):
    design = Design(per_domain=2, families=1, controls=2, min_families=3)
    config = capacity.model_dump(mode="json")
    effort = config["efforts"][0]
    effort.update(evidence_fraction_of_judgments=1, adjudication_fraction_of_texts=1)
    config["budgets"][1].update(reviewer_b=0, total=100)
    report = workload(Capacity.model_validate(config), design)["lighter"]
    tasks = report["mean_task_hours"]
    assert tasks["reviewer_a"]["first_pass"] == pytest.approx(18 * 30 / 3600)
    assert tasks["reviewer_b"]["first_pass"] == pytest.approx(18 * 40 / 3600)
    assert tasks["reviewer_a"]["validation"] == pytest.approx(5 / 60)
    assert tasks["reviewer_b"]["validation"] == pytest.approx(6.5 / 60)
    assert tasks["author"]["writing"] == pytest.approx(19 / 60)
    assert tasks["evidence"]["inspection"] == pytest.approx(36 / 60)
    assert tasks["adjudicator"]["adjudication"] == pytest.approx(18 * 2 / 60)
    assert tasks["administration"] == {"coordination": 1, "breaks": 0.1}
    assert report["mean_person_hours"] == pytest.approx(
        (18 * 70 / 3600 + (5 + 6.5 + 19 + 36 + 36) / 60 + 1) * 1.1
    )
    budget = report["budgets"]["preferred"]
    assert budget["joint_budget_probability"]["rate"] == 0
    assert not budget["passes"]
    assert budget["marginal_shortfall_hours"] == {
        "reviewer_b": pytest.approx((0.2 + 6.5 / 60) * 1.1)
    }


def test_real_smoke_aggregate_is_replayable_but_not_selectable(capacity):
    plan = load_config("simulations", "stage5-smoke", Plan)
    result = json.loads(json.dumps(run(plan.model_copy(update={"draws": 30, "replicates": 3}))))
    summary = assess(capacity, result)
    assert summary == assess(capacity, result)
    assert not summary["full_simulation_resolution"]
    assert summary["budgets"]["expanded"]["within_capacity_indices"] == [0, 1]
    assert summary["budgets"]["expanded"]["least_cost_index"] is None
    assert summary["designs"][0]["contrast_shortfalls"]["C1"] == ["not_simulated"]
    assert (
        summary["designs"][0]["workload"]["heavier"]["mean_person_hours"]
        > (summary["designs"][0]["workload"]["lighter"]["mean_person_hours"])
    )
    result["designs"][0]["studies"].pop()
    with pytest.raises(ValueError):
        assess(capacity, result)


def passing_aggregate():
    plan = load_config("simulations", "stage5-smoke", Plan)
    n = 2000
    plan = plan.model_copy(
        update={
            "draws": DRAWS,
            "replicates": n,
            "designs": [Design(per_domain=20, families=8), Design(per_domain=20, families=6)],
        }
    )
    rows = []
    for design in plan.designs:
        studies = []
        for scenario in plan.scenarios:
            contrasts = {}
            for key, effect in zip(("C1", "C2", "C3"), scenario.effects, strict=True):
                contrasts[key] = {
                    "target": effect,
                    "supported": n,
                    "unsupported": {},
                    "conditional_coverage": rate(1900, n),
                    "support_and_precision": rate(1800, n),
                    "mean_half_width": 0.01,
                    "power" if effect else "false_positive": rate(1700 if effect else 40, n),
                    "passes_planning_targets": True,
                }
            studies.append(
                {
                    "scenario": scenario.name,
                    "contrasts": contrasts,
                    "familywise_false_positive": rate(40, n) if 0 in scenario.effects else None,
                }
            )
        rows.append(
            {"design": design.model_dump(), "submitted_texts": design.texts, "studies": studies}
        )
    return {
        "exploratory": True,
        "config": plan.model_dump(),
        "config_digest": digest(plan.model_dump()),
        "bootstrap_seed": BOOTSTRAP_SEED,
        "designs": rows,
    }


def test_selection_requires_every_scenario_and_joint_budget(capacity):
    result = passing_aggregate()
    report = assess(capacity, result)
    assert report["budgets"]["expanded"]["least_cost_index"] == 1
    assert report["budgets"]["minimum"]["least_cost_index"] is None
    stat = result["designs"][1]["studies"][-1]["contrasts"]["C2"]
    stat.update(support_and_precision=rate(1799, 2000), passes_planning_targets=False)
    report = assess(capacity, result)
    assert report["budgets"]["expanded"]["feasible_indices"] == [0]
    assert report["budgets"]["expanded"]["passing_indices_by_contrast"]["C1"] == [0, 1]
    assert report["designs"][1]["contrast_shortfalls"] == {"C2": ["stress"]}
    result["designs"][0]["studies"][0]["familywise_false_positive"] = rate(101, 2000)
    report = assess(capacity, result)
    assert report["budgets"]["expanded"]["least_cost_index"] is None
    assert report["designs"][0]["studies"]["null_case"]["contrasts"]["C1"]["failed_criteria"] == [
        "familywise_false_positive"
    ]


def test_heavy_workload_can_rule_out_otherwise_passing_designs(capacity):
    config = capacity.model_dump(mode="json")
    config["budgets"][2]["author"] = 2
    report = assess(Capacity.model_validate(config), passing_aggregate())
    effort = report["designs"][1]["workload"]
    assert effort["lighter"]["budgets"]["expanded"]["passes"]
    assert not effort["heavier"]["budgets"]["expanded"]["passes"]
    assert report["budgets"]["expanded"]["within_capacity_indices"] == []


def test_rejects_inconsistent_denominators_and_configuration(capacity):
    result = passing_aggregate()
    stat = result["designs"][0]["studies"][0]["contrasts"]["C1"]
    stat["support_and_precision"] = rate(1800, 1900)
    with pytest.raises(ValueError, match="denominator"):
        assess(capacity, result)
    result["config"]["power"] = 0.1
    with pytest.raises(ValueError, match="configuration"):
        assess(capacity, result)


def test_rejects_duplicate_names_and_invalid_durations(capacity):
    raw = capacity.model_dump(mode="json")
    raw["budgets"].append(raw["budgets"][0])
    with pytest.raises(ValidationError, match="distinct"):
        Capacity.model_validate(raw)
    raw["budgets"].pop()
    raw["efforts"][0]["reviewer_a"]["seconds_per_text"] = float("inf")
    with pytest.raises(ValidationError):
        Capacity.model_validate(raw)
