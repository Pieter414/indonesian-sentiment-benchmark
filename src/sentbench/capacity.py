"""Compare synthetic staffing budgets with complete aggregate Stage 5 simulations."""

from typing import Annotated, Literal, Self

import numpy as np
from pydantic import Field, model_validator

from .artifacts import digest
from .evaluation.contrasts import BOOTSTRAP_SEED, DRAWS
from .planning import Design, Plan, rate
from .schemas import Contract, Name, Text

Duration = Annotated[float, Field(strict=True, gt=0, allow_inf_nan=False)]
Hours = Annotated[float, Field(strict=True, ge=0, allow_inf_nan=False)]
Fraction = Annotated[float, Field(strict=True, ge=0, le=1)]
Contrast = Literal["C1", "C2", "C3"]


class Reviewer(Contract):
    seconds_per_text: Duration
    validation_minutes_per_family: Duration
    validation_minutes_per_control: Duration


class Effort(Contract):
    name: Name
    reviewer_a: Reviewer
    reviewer_b: Reviewer
    author_minutes_per_family: Duration
    author_minutes_per_control: Duration
    evidence_fraction_of_judgments: Fraction
    evidence_minutes_per_judgment: Duration
    adjudication_fraction_of_texts: Fraction
    adjudication_minutes_per_text: Duration
    administration_hours: Hours
    break_fraction_of_active_time: Fraction


class Budget(Contract):
    name: Name
    reviewer_a: Hours
    reviewer_b: Hours
    author: Hours
    evidence: Hours
    adjudicator: Hours
    administration: Hours
    total: Hours


class Capacity(Contract):
    name: Name
    status: Literal["synthetic_unapproved"]
    assumptions: Text
    workload_seed: Annotated[int, Field(strict=True, ge=0)]
    workload_replicates: Annotated[int, Field(strict=True, ge=2)]
    min_joint_budget_probability: Annotated[float, Field(strict=True, gt=0, le=1)]
    required_contrasts: tuple[Contrast, ...] = Field(min_length=1)
    efforts: tuple[Effort, ...] = Field(min_length=1)
    budgets: tuple[Budget, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def unique(self) -> Self:
        for names in (
            self.required_contrasts,
            [e.name for e in self.efforts],
            [b.name for b in self.budgets],
        ):
            if len(names) != len(set(names)):
                raise ValueError("Use distinct contrasts, effort names and budget names")
        return self


def workload(capacity: Capacity, design: Design) -> dict:
    """Charge all submitted attempts. The two reviewers also do construction validation."""
    n, f, p = design.texts, design.families, design.controls
    draws = capacity.workload_replicates
    probability = capacity.min_joint_budget_probability
    results = {}
    for index, effort in enumerate(capacity.efforts):
        rng = np.random.default_rng([capacity.workload_seed, index, n, f, p])
        tasks = {}
        for name, reviewer in (
            ("reviewer_a", effort.reviewer_a),
            ("reviewer_b", effort.reviewer_b),
        ):
            tasks[name] = {
                "first_pass": n * reviewer.seconds_per_text / 3600,
                "validation": (
                    f * reviewer.validation_minutes_per_family
                    + p * reviewer.validation_minutes_per_control
                )
                / 60,
            }
        tasks["author"] = {
            "writing": (
                f * effort.author_minutes_per_family + p * effort.author_minutes_per_control
            )
            / 60
        }
        tasks["administration"] = {"coordination": effort.administration_hours}
        evidence = rng.binomial(2 * n, effort.evidence_fraction_of_judgments, draws)
        disputes = rng.binomial(n, effort.adjudication_fraction_of_texts, draws)
        tasks["evidence"] = {"inspection": evidence * effort.evidence_minutes_per_judgment / 60}
        tasks["adjudicator"] = {
            "adjudication": disputes * effort.adjudication_minutes_per_text / 60
        }
        hours = {}
        for role, parts in tasks.items():
            parts["breaks"] = sum(parts.values()) * effort.break_fraction_of_active_time
            hours[role] = sum(parts.values())
        hours["total"] = sum(hours.values())
        required = {
            role: float(np.quantile(values, probability, method="inverted_cdf"))
            for role, values in hours.items()
        }
        budgets = {}
        for budget in capacity.budgets:
            limits = budget.model_dump(exclude={"name"})
            fits = np.ones(draws, dtype=bool)
            for role, limit in limits.items():
                fits &= hours[role] <= limit
            joint = rate(int(fits.sum()), draws)
            budgets[budget.name] = {
                "joint_budget_probability": joint,
                "passes": joint["rate"] >= probability,
                "marginal_shortfall_hours": {
                    role: required[role] - limit
                    for role, limit in limits.items()
                    if required[role] > limit
                },
            }
        results[effort.name] = {
            "mean_task_hours": {
                role: {key: float(np.mean(x)) for key, x in parts.items()}
                for role, parts in tasks.items()
            },
            "mean_person_hours": float(np.mean(hours["total"])),
            "marginal_budget_quantile_hours": required,
            "budgets": budgets,
        }
    return results


def _frequency(item: dict, denominator: int, maximum: int) -> float:
    count = item["count"]
    if (
        type(count) is not int
        or not 0 <= count <= maximum
        or item["denominator"] != denominator
        or item["rate"] != count / denominator
    ):
        raise ValueError("Inconsistent simulation rate or denominator")
    return count / denominator


def _precision(plan: Plan, design: Design, studies: list) -> dict:
    n = plan.replicates
    keys = (["C1"] if design.per_domain else []) + (["C2", "C3"] if design.families else [])
    results = {}
    for scenario, study in zip(plan.scenarios, studies, strict=True):
        if study["scenario"] != scenario.name or set(study["contrasts"]) != set(keys):
            raise ValueError("Incomplete or inconsistent simulation scenarios or contrasts")
        targets = dict(zip(("C1", "C2", "C3"), scenario.effects, strict=True))
        fwer = study["familywise_false_positive"]
        has_null = any(targets[key] == 0 for key in keys)
        if has_null != (fwer is not None):
            raise ValueError("Missing or unexpected familywise error estimate")
        familywise = _frequency(fwer, n, n) if has_null else None
        contrasts = {}
        null_counts = []
        for key in keys:
            stat = study["contrasts"][key]
            supported = stat["supported"]
            if (
                stat["target"] != targets[key]
                or type(supported) is not int
                or not 0 <= supported <= n
                or sum(stat["unsupported"].values()) != n - supported
                or (stat["conditional_coverage"] is None) != (supported == 0)
            ):
                raise ValueError("Inconsistent simulation target or support")
            unsupported = (n - supported) / n
            precision = _frequency(stat["support_and_precision"], n, supported)
            coverage = (
                _frequency(stat["conditional_coverage"], supported, supported)
                if supported
                else None
            )
            metric = "power" if targets[key] else "false_positive"
            rejection = _frequency(stat[metric], n, supported)
            if not targets[key]:
                null_counts.append(stat[metric]["count"])
            checks = {
                "unsupported": unsupported <= plan.max_unsupported,
                "coverage": coverage is not None and coverage >= plan.min_coverage,
                "support_and_precision": precision >= plan.precision_probability,
                metric: rejection >= plan.power if targets[key] else rejection <= 0.05,
            }
            if stat["passes_planning_targets"] is not all(checks.values()):
                raise ValueError("Inconsistent simulation planning decision")
            if familywise is not None:
                checks["familywise_false_positive"] = familywise <= 0.05
            contrasts[key] = {
                "mean_half_width": stat["mean_half_width"],
                "unsupported": unsupported,
                "support_and_precision": precision,
                "conditional_coverage": coverage,
                metric: rejection,
                "failed_criteria": [name for name, passed in checks.items() if not passed],
            }
        if null_counts and not max(null_counts) <= fwer["count"] <= sum(null_counts):
            raise ValueError("Inconsistent familywise false rejection count")
        results[scenario.name] = {"familywise_false_positive": familywise, "contrasts": contrasts}
    return results


def assess(capacity: Capacity, result: dict) -> dict:
    """Assess one planning.run report without rerunning or pooling simulations."""
    try:
        plan = Plan.model_validate(result["config"])
        if (
            result["exploratory"] is not True
            or digest(plan.model_dump()) != result["config_digest"]
            or result["bootstrap_seed"] != BOOTSTRAP_SEED
        ):
            raise ValueError("Inconsistent simulation configuration")
        rows = []
        for design, row in zip(plan.designs, result["designs"], strict=True):
            if row["design"] != design.model_dump() or row["submitted_texts"] != design.texts:
                raise ValueError("Inconsistent submitted design")
            studies = _precision(plan, design, row["studies"])
            efforts = workload(capacity, design)
            failures = {}
            for key in capacity.required_contrasts:
                if key not in studies[plan.scenarios[0].name]["contrasts"]:
                    failures[key] = ["not_simulated"]
                    continue
                targets = {s.effects[int(key[1]) - 1] for s in plan.scenarios}
                issues = []
                if 0 not in targets:
                    issues.append("no_null_scenario")
                if not targets - {0}:
                    issues.append("no_effect_scenario")
                issues.extend(
                    name for name, s in studies.items() if s["contrasts"][key]["failed_criteria"]
                )
                if issues:
                    failures[key] = issues
            rows.append(
                {
                    "design": design.model_dump(),
                    "submitted_texts": design.texts,
                    "studies": studies,
                    "contrast_shortfalls": failures,
                    "workload": efforts,
                    "worst_mean_person_hours": max(
                        e["mean_person_hours"] for e in efforts.values()
                    ),
                }
            )
    except (KeyError, TypeError, AttributeError) as error:
        raise ValueError("Expected a complete simulate-stage5 aggregate") from error

    full_grid = plan.draws == DRAWS and plan.replicates >= 2000
    budgets = {}
    for budget in capacity.budgets:
        within = [
            i
            for i, row in enumerate(rows)
            if all(e["budgets"][budget.name]["passes"] for e in row["workload"].values())
        ]
        feasible = [i for i in within if full_grid and not rows[i]["contrast_shortfalls"]]
        budgets[budget.name] = {
            "within_capacity_indices": within,
            "passing_indices_by_contrast": {
                key: [i for i in within if full_grid and key not in rows[i]["contrast_shortfalls"]]
                for key in capacity.required_contrasts
            },
            "feasible_indices": feasible,
            "least_cost_index": min(
                feasible, key=lambda i: rows[i]["worst_mean_person_hours"], default=None
            ),
        }
    return {
        "exploratory": True,
        "capacity": capacity.model_dump(mode="json"),
        "capacity_digest": digest(capacity.model_dump()),
        "simulation": plan.model_dump(mode="json"),
        "simulation_digest": result["config_digest"],
        "aggregate_digest": digest(result),
        "bootstrap_seed": BOOTSTRAP_SEED,
        "workload_numpy": np.__version__,
        "full_simulation_resolution": full_grid,
        "designs": rows,
        "budgets": budgets,
    }
