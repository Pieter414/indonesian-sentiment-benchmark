"""Independently enumerate every ordered bootstrap sample in the four-family null check."""

from itertools import product

import numpy as np

from sentbench.planning import Plan, diagnostic_probabilities, paired_uniform
from sentbench.registry import load_config


def main():
    plan = load_config("simulations", "stage5-v0", Plan)
    design, scenario = plan.designs[0], plan.scenarios[0]
    if design.families != 4 or scenario.rejection or any(scenario.effects):
        raise ValueError("Requires the intact four-family null case")
    rng = np.random.default_rng([plan.generator_seed, 0, 0])
    p = diagnostic_probabilities(scenario)
    indices = np.array(list(product(range(4), repeat=4)))
    rejected = 0
    for _ in range(plan.replicates):
        n = rng.binomial(4, 1 - scenario.rejection)
        hits = paired_uniform(rng, n, p.shape, scenario.shared) < p
        counts = hits.sum(axis=(1, 2))
        penalties = counts[:, :1] - counts[:, 1:]
        contrasts = penalties[:, :, 1] - penalties[:, :, 0]
        observed = contrasts.sum(axis=0)
        centered = contrasts[indices].sum(axis=1) - observed
        tails = (abs(centered) >= abs(observed)).mean(axis=0)
        # With both null and C1 absent, Holm rejects any iff the first test passes.
        rejected += int(tails.min() <= 0.05 / 3)
    print(f"{len(indices)} resamples per study, {rejected}/{plan.replicates} null studies rejected")


if __name__ == "__main__":
    main()
