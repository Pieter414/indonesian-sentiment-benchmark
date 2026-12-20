# Public Track A expansion · 2026-12-20

**Exploratory RQ3/RQ4.** The researcher chose the full four-source comparison
after [two-stage replay and GPU admission](experiment_log.md#two-stage-replay--2026-12-20).
This is a new authorization for the two missing classifiers only. Keep the
independent benchmark, C1–C3, and Track B unchanged.

## Expectations before inference

1. Given the observed Nuansa Base lead, expect a Nuansa system to have the
   highest pooled point estimate on most public populations. Check the
   ensemble against each component: correlated errors or a weaker Large
   component could remove any advantage. Report ties and counterexamples.
2. On official IndoLEM, expect positive changes in macro-F1 from forcing
   polarity on `?` rows for the new systems, larger than on the complement.
   A classifier with few neutral outputs or poorly ordered polar scores could
   show little change. Report the neutral decision counts and wrong forced
   choices. A change in score does not establish question intent.
3. Compare official and controlled point orderings and NusaX languages without
   a directional prediction. Populations overlap. Report observed reversals
   separately from uncertainty in the underlying model gaps.

## Locked comparison

Use [the reference suite](../configs/benchmarks/reference-v0.yaml), its exact
eight frozen populations, [marker definitions](../configs/benchmarks/public-layers.yaml)
and the verified `questions-v1` aggregates. Preserve model-specific processors.
Reuse A01, A04 and A05 probabilities. Run [A02](../configs/models/nuansa_large.yaml)
then [A06](../configs/models/indonesian_roberta.yaml) once per population.
Use the source order in the suite, controlled then official. Allow at most
37,790 new requests (18,895 per classifier), seed 42, one free RTX 3060,
float32, batch size 8, length 128, no shuffling, retry, tuning or replacement.
Derive A03 by averaging A01 and A02 canonical probabilities with equal
weights per ID. Verify complete coverage, common inputs, label order, matching
runtime and preprocessing, and retention of the original three pooled and
language-level scores.

Run [the comparison](../src/sentbench/track_a.py) on the isolated server
checkout with `HF_HUB_OFFLINE=1` using `uv run --offline --no-sync python -m
sentbench.track_a ACTION`. Run `prepare` with CUDA hidden, record the spec
digest, then `run` on the selected GPU. The execution record reserves the
allowance before inference. Stop on any discrepancy or interruption. Use
`score` with CUDA hidden for offline analysis and repeat to verify both files.
Keep `results/track-a-v1-*` and `private/evaluation/track-a-v1/` private.

Report per-source macro-F1, with unrestricted binary decisions first and
polarity-only sensitivity from identical probabilities. Use the existing
[paired group bootstrap](../docs/stages/04-public-layers.md#reading-paired-changes)
with 10,000 draws and seed `20261215`. Report individual descriptive 95%
intervals, valid draws, unsupported cells and class support. Treat gaps
compatible with zero as sampling noise. No correction for multiplicity.
NusaX controlled has only three positive groups. Nuansa reports exposure to
all four sources and A06 reports SmSA supervision. These comparisons cannot
establish independent generalization.
