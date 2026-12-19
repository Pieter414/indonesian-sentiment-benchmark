"""Synthetic design studies only. No access to trial rows, checkpoints or test sets."""

import math
from collections import Counter
from typing import Annotated, Self

import numpy as np
from pydantic import Field, NonNegativeInt, PositiveInt, model_validator

from .artifacts import digest
from .evaluation.contrasts import (
    BOOTSTRAP_SEED,
    DRAWS,
    ENCODERS,
    NATURAL_MODELS,
    SEEDS,
    diagnostic_tests,
    holm,
    natural_scores,
    natural_test,
)
from .schemas import Contract, Name

Probability = Annotated[float, Field(ge=0, le=1)]
Rates = tuple[Probability, Probability, Probability]


class Design(Contract):
    families: NonNegativeInt = 0
    controls: NonNegativeInt = 0
    per_domain: NonNegativeInt = 0
    min_families: Annotated[int, Field(ge=2)] = 2
    min_groups_per_domain: Annotated[int, Field(ge=2)] = 2
    min_class_rows: PositiveInt = 1
    min_class_groups: PositiveInt = 1

    @property
    def texts(self) -> int:
        return self.per_domain * 5 + self.families * 6 + self.controls


class Scenario(Contract):
    name: Name
    effects: tuple[float, float, float]
    rejection: Probability
    shared: Probability
    seed_spread: Probability
    recall: Rates = (0.85, 0.73, 0.75)
    informal_drop: Probability = 0.04
    cluster_size: PositiveInt = 2
    class_mix: Rates = (0.45, 0.20, 0.35)
    losses: Rates = (0.05, 0.12, 0.05)
    accuracy: Probability = 0.75


class LinkedScenario(Scenario):
    cross_domain_fraction: Probability


class Plan(Contract):
    name: Name
    generator_seed: NonNegativeInt
    replicates: Annotated[int, Field(ge=2)]
    draws: Annotated[int, Field(ge=2, le=DRAWS)] = DRAWS
    designs: list[Design] = Field(min_length=1)
    scenarios: list[Scenario | LinkedScenario] = Field(min_length=1)
    half_width: Rates
    precision_probability: Probability
    power: Probability
    max_unsupported: Probability
    max_invalid_draws: Probability
    min_coverage: Probability = 0.90
    seconds_per_review: tuple[float, float]

    @model_validator(mode="after")
    def check(self) -> Self:
        if self.generator_seed == BOOTSTRAP_SEED:
            raise ValueError("Simulation and analysis seeds must differ")
        if not all(math.isfinite(x) and x > 0 for x in self.seconds_per_review):
            raise ValueError("Specify positive review durations")
        if any(
            not (d.families or d.per_domain) or (d.controls and not d.families)
            for d in self.designs
        ):
            raise ValueError("Empty study or controls without diagnostics")
        if len({s.name for s in self.scenarios}) != len(self.scenarios):
            raise ValueError("Use distinct scenario names")
        for s in self.scenarios:
            if not math.isclose(sum(s.class_mix), 1) or min(s.class_mix) <= 0:
                raise ValueError("Expected three positive class proportions summing to one")
            if not all(math.isfinite(x) for x in s.effects):
                raise ValueError("Non-finite effect")
        return self


def diagnostic_probabilities(s: Scenario) -> np.ndarray:
    # Balanced offsets keep the mean interaction at the requested value.
    formal = np.asarray(s.recall)
    informal = formal - s.informal_drop - np.array([0, *s.effects[1:]])
    p = np.stack((formal, informal), axis=-1)
    offsets = np.linspace(-0.03, 0.03, len(ENCODERS))[:, None, None, None]
    p = p + offsets + np.zeros((1, len(SEEDS), 1, 1))
    p[:, :, 1:, 1] += np.array([-1, 0, 1])[None, :, None] * s.seed_spread
    if p.min() < 0 or p.max() > 1:
        raise ValueError("Diagnostic rates imply impossible probabilities")
    return p


def paired_uniform(rng, n, shape, shared):
    """Share a difficulty draw across systems/cells, preserving uniform marginals."""
    common = rng.random((n,) + (1,) * len(shape))
    size = (n, *shape)
    return np.where(rng.random(size) < shared, common, rng.random(size))


def natural_rates(s: Scenario):
    mix = np.stack([np.roll(s.class_mix, i % 3) for i in range(5)])
    keep = 1 - np.linspace(0.6, 1, 5)[:, None] * np.asarray(s.losses)
    retained = mix * keep
    if (retained.sum(axis=0) == 0).any():
        raise ValueError("Population lacks a retained gold class")
    # Symmetric wrong-label probabilities. Calibrate on population macro-F1, not accuracy.
    base = s.accuracy + np.array([-1, 0, 1]) * s.seed_spread
    offsets = np.array([0, -0.02, 0, 0.02])[:, None]
    base = base + offsets
    if base.min() < 0 or base.max() > 1:
        raise ValueError("Invalid natural accuracy")

    def rates(shift):
        p = base.copy()
        p[1:] += shift
        return p

    def effect(shift):
        p = rates(shift)[..., None, None]
        matrix = np.where(np.eye(3), p, (1 - p) / 2)
        return natural_scores(retained[:, None, None, :, None] * matrix).mean()

    lo, hi = -base[1:].min(), 1 - base[1:].max()
    if not effect(lo) <= s.effects[0] <= effect(hi):
        raise ValueError("C1 effect outside attainable range")
    for _ in range(40):
        mid = (lo + hi) / 2
        if effect(mid) < s.effects[0]:
            lo = mid
        else:
            hi = mid
    return mix, keep, rates((lo + hi) / 2)


def natural_sample(rng, design, scenario, rates):
    mix, keep, probabilities = rates
    n = design.per_domain
    size = scenario.cluster_size
    domain = np.repeat(np.arange(5), n)
    per_domain = math.ceil(n / size)
    group = domain * per_domain + np.tile(np.arange(n) // size, 5)
    group_count = 5 * per_domain
    if isinstance(scenario, LinkedScenario):
        shared = rng.random(per_domain) < scenario.cross_domain_fraction
        group = np.where(shared[group % per_domain], group % per_domain, group)
    # A shared quantile preserves each domain's class mix across linked threads.
    gold = (rng.random(group_count)[group, None] > mix[domain].cumsum(axis=1)[:, :2]).sum(1)
    mask = rng.random(len(gold)) < keep[domain, gold]
    domain, gold = domain[mask], gold[mask]
    _, first, keys = np.unique(group[mask], return_index=True, return_inverse=True)
    strata = domain[first]
    rows = np.bincount(gold, minlength=3)
    classes = np.array([len(np.unique(keys[gold == k])) for k in range(3)])
    domains = np.array([len(np.unique(keys[domain == k])) for k in range(5)])
    if domains.min() < design.min_groups_per_domain:
        return None, "missing_domain" if not domains.min() else "domain_groups", len(first)
    if rows.min() < design.min_class_rows or classes.min() < design.min_class_groups:
        return None, "missing_class" if not rows.min() else "class_support", len(first)
    shape = (len(NATURAL_MODELS), len(SEEDS))
    uniforms = paired_uniform(rng, len(first), shape, scenario.shared)
    outcomes = uniforms < probabilities
    wrong = rng.integers(1, 3, size=outcomes.shape)
    pred = (gold[:, None, None] + np.where(outcomes, 0, wrong)[keys]) % 3
    blocks = np.zeros((len(first), 5, *shape, 3, 3))
    m, k = np.indices(shape)
    np.add.at(
        blocks, (keys[:, None, None], domain[:, None, None], m, k, gold[:, None, None], pred), 1
    )
    return (blocks, strata), None, len(first)


def rate(count, n):
    p = count / n
    z = 1.96
    center = (count + z**2 / 2) / (n + z**2)
    radius = z * math.sqrt(n * p * (1 - p) + z**2 / 4) / (n + z**2)
    return {
        "count": count,
        "denominator": n,
        "rate": p,
        "mcse": math.sqrt(p * (1 - p) / n),
        "wilson95": [max(0.0, center - radius), min(1.0, center + radius)],
    }


def simulate(plan: Plan, design: Design, scenario: Scenario, seed) -> dict:
    rng = np.random.default_rng(seed)
    diag = diagnostic_probabilities(scenario) if design.families else None
    natural = natural_rates(scenario) if design.per_domain else None
    targets = {}
    if natural is not None:
        targets["C1"] = scenario.effects[0]
    if diag is not None:
        targets.update(C2=scenario.effects[1], C3=scenario.effects[2])
    results = {key: [] for key in targets}
    reasons = {key: Counter() for key in targets}
    invalid = Counter()
    rejected = Counter()
    groups = Counter()
    false_positives = 0
    n = plan.replicates
    for _ in range(n):
        tests = {}
        if diag is not None:
            accepted = rng.binomial(design.families, 1 - scenario.rejection)
            groups["diagnostics"] += accepted
            if accepted >= design.min_families:
                hits = paired_uniform(rng, accepted, diag.shape, scenario.shared) < diag
                tests.update(diagnostic_tests(hits, plan.draws))
            else:
                for key in ("C2", "C3"):
                    reasons[key]["family_support"] += 1
        if natural is not None:
            sample, issue, count = natural_sample(rng, design, scenario, natural)
            groups["natural"] += count
            if issue:
                reasons["C1"][issue] += 1
            else:
                stat = natural_test(*sample, draws=plan.draws)
                if stat is not None:
                    tests["C1"] = stat
                else:
                    reasons["C1"]["no_interval"] += 1
        for key, test in list(tests.items()):
            lost = plan.draws - test.valid_draws
            invalid[key] += lost
            if test.upper <= test.lower:
                reasons[key]["degenerate_interval"] += 1
                del tests[key]
            elif lost / plan.draws > plan.max_invalid_draws:
                reasons[key]["invalid_draws"] += 1
                del tests[key]
            else:
                results[key].append(test)
        significant = {k for k, p in holm(tests).items() if p <= 0.05}
        rejected.update(significant)
        false_positives += any(targets[k] == 0 for k in significant)

    summaries = {}
    for key, truth in targets.items():
        valid = results[key]
        widths = [(v.upper - v.lower) / 2 for v in valid]
        limit = plan.half_width[int(key[1]) - 1]
        precise = sum(w <= limit for w in widths)
        coverage = sum(v.lower <= truth <= v.upper for v in valid)
        summaries[key] = {
            "target": truth,
            "supported": len(valid),
            "unsupported": dict(reasons[key]),
            "invalid_draws": invalid[key],
            "support_and_precision": rate(precise, n),
            "conditional_coverage": rate(coverage, len(valid)) if valid else None,
            "mean_half_width": float(np.mean(widths)) if valid else None,
            "mean_estimate": float(np.mean([v.observed for v in valid])) if valid else None,
            "mean_seed_sd": float(np.mean([v.seed_sd for v in valid])) if valid else None,
            "power" if truth else "false_positive": rate(rejected[key], n),
            "passes_planning_targets": (
                (n - len(valid)) / n <= plan.max_unsupported
                and bool(valid)
                and coverage / len(valid) >= plan.min_coverage
                and precise / n >= plan.precision_probability
                and (rejected[key] / n >= plan.power if truth else rejected[key] / n <= 0.05)
            ),
        }
    return {
        "scenario": scenario.name,
        "mean_retained_groups": {k: v / n for k, v in groups.items()},
        "contrasts": summaries,
        "familywise_false_positive": rate(false_positives, n) if 0 in targets.values() else None,
    }


def run(plan: Plan) -> dict:
    rows = []
    for i, design in enumerate(plan.designs):
        studies = [
            simulate(plan, design, s, [plan.generator_seed, i, j])
            for j, s in enumerate(plan.scenarios)
        ]
        rows.append(
            {
                "design": design.model_dump(),
                "submitted_texts": design.texts,
                "first_pass_person_hours": round(
                    design.texts * sum(plan.seconds_per_review) / 3600, 2
                ),
                "studies": studies,
            }
        )
    covered = {key for row in rows for s in row["studies"] for key in s["contrasts"]}
    passing = [
        i
        for i, row in enumerate(rows)
        if all(
            set(study["contrasts"]) == covered
            and all(t["passes_planning_targets"] for t in study["contrasts"].values())
            and (
                not study["familywise_false_positive"]
                or study["familywise_false_positive"]["rate"] <= 0.05
            )
            for study in row["studies"]
        )
    ]
    return {
        "exploratory": True,
        "config": plan.model_dump(),
        "config_digest": digest(plan.model_dump()),
        "bootstrap_seed": BOOTSTRAP_SEED,
        "numpy": np.__version__,
        "smallest_passing_design": (
            min((rows[i] for i in passing), key=lambda r: r["submitted_texts"])["design"]
            if passing and plan.draws == DRAWS and plan.replicates >= 2000
            else None
        ),
        "designs": rows,
    }
