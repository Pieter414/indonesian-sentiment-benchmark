"""Paired C1–C3 statistics. All systems and seeds share each group draw."""

from dataclasses import dataclass

import numpy as np

ENCODERS = ("B02", "B03", "B04", "B05", "B06", "B07", "B08")
NATURAL_MODELS = ("B03", "B04", "B07", "B08")
SEEDS = (13, 37, 71)
BOOTSTRAP_SEED = 20261215
DRAWS = 10_000


@dataclass(frozen=True)
class Estimate:
    observed: float
    lower: float
    upper: float
    p: float
    valid_draws: int
    seed_sd: float


def estimate(
    observed: float, draws: np.ndarray, seed_scores: np.ndarray, *, scale: int = 1
) -> Estimate | None:
    valid = draws[np.isfinite(draws)]
    if len(valid) < 2 or not np.isfinite(observed):
        return None
    lo, hi = np.quantile(valid, [0.025, 0.975])
    extreme = np.count_nonzero(np.abs(valid - observed) >= abs(observed))
    return Estimate(
        float(observed / scale),
        float(lo / scale),
        float(hi / scale),
        (1 + extreme) / (1 + len(valid)),
        len(valid),
        float(np.std(seed_scores, ddof=1)),
    )


def holm(tests: dict[str, Estimate]) -> dict[str, float]:
    """Absent hypotheses count as p=1, but never get a reported test result."""
    if not tests.keys() <= {"C1", "C2", "C3"}:
        raise ValueError("Expected only primary contrasts")
    adjusted = {}
    previous = 0.0
    for rank, key in enumerate(sorted(tests, key=lambda k: tests[k].p)):
        previous = max(previous, min(1.0, (3 - rank) * tests[key].p))
        adjusted[key] = previous
    return adjusted


def interactions(correct: np.ndarray) -> np.ndarray:
    """Family × encoder × seed × (literal, sarcastic, implicit) × (formal, informal)."""
    if correct.ndim != 5 or correct.shape[1:] != (len(ENCODERS), len(SEEDS), 3, 2):
        raise ValueError("Require every encoder, seed and diagnostic cell")
    if not np.isin(correct, (0, 1)).all():
        raise ValueError("Missing or invalid diagnostic decision")
    shift = np.diff(correct.astype(float), axis=-1)[..., 0]
    return shift[..., :1] - shift[..., 1:]


def diagnostic_tests(correct: np.ndarray, draws: int = DRAWS) -> dict[str, Estimate]:
    """One complete family per independent scenario, after whole-family exclusions."""
    effects = interactions(correct)
    n = len(effects)
    if n < 2:
        return {}
    # Integer totals preserve ties in the centered tail for discrete family scores.
    families = effects.sum(axis=(1, 2), dtype=np.int64)
    scale = n * len(ENCODERS) * len(SEEDS)
    seeds = effects.mean(axis=(0, 1))
    observed = families.sum(axis=0)
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    samples = np.empty((draws, 2), dtype=np.int64)
    for start in range(0, draws, 512):
        block = samples[start : start + 512]
        indices = rng.integers(n, size=(len(block), n))
        block[:] = families[indices].sum(axis=1)
    results = {}
    for j, key in enumerate(("C2", "C3")):
        test = estimate(observed[j], samples[:, j], seeds[:, j], scale=scale)
        if test:
            results[key] = test
    return results


def natural_scores(counts: np.ndarray) -> np.ndarray:
    """Domain × model × seed × gold × prediction, optionally preceded by a draw axis."""
    if counts.shape[-5:] != (5, len(NATURAL_MODELS), len(SEEDS), 3, 3):
        raise ValueError("Require five domains, four C1 encoders, three seeds and three classes")
    with np.errstate(invalid="ignore", divide="ignore"):
        pooled = (counts / counts.sum(axis=(-1, -2), keepdims=True)).mean(axis=-5)
        support = pooled.sum(axis=-1)
        f1 = 2 * pooled.diagonal(axis1=-2, axis2=-1) / (support + pooled.sum(axis=-2))
        scores = np.where(support > 0, f1, np.nan).mean(axis=-1)
        return scores[..., 1:, :].mean(axis=-2) - scores[..., 0, :]


def natural_test(blocks: np.ndarray, strata: np.ndarray, draws: int = DRAWS) -> Estimate | None:
    """One block per connected group, with all its domains kept in one sampling stratum."""
    if len(blocks) < 2:
        return None
    if strata.shape != (len(blocks),) or (blocks < 0).any() or not np.isfinite(blocks).all():
        raise ValueError("Invalid group counts or strata")
    support = blocks.sum(axis=-1)
    if not (support == support[:, :, :1, :1, :]).all():
        raise ValueError("Unpaired predictions across systems or seeds")
    scores = natural_scores(blocks.sum(axis=0))
    if not np.isfinite(scores).all():
        return None
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    groups = [np.flatnonzero(strata == s) for s in np.unique(strata)]
    samples = np.empty(draws)
    flat = blocks.reshape(len(blocks), -1).astype(float)
    for start in range(0, draws, 512):
        chunk = samples[start : start + 512]
        weights = np.empty((len(chunk), len(blocks)))
        for ids in groups:
            n = len(ids)
            weights[:, ids] = rng.multinomial(n, np.full(n, 1 / n), size=len(chunk))
        counts = (weights @ flat).reshape(len(chunk), *blocks.shape[1:])
        chunk[:] = natural_scores(counts).mean(axis=-1)
    return estimate(scores.mean(), samples, scores)
