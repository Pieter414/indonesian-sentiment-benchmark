# Reference v0: remaining public runs · 2026-12-19

**Approved for remote execution. Results pending.** This descriptive analysis of
[RQ3](../docs/research/questions.md) follows the controlled SmSA result. It
keeps [C1–C3](../docs/research/hypotheses.md), the independent pilot and both
tracks' eventual primary comparisons unchanged.

## Questions before inference

Controlled SmSA showed a Nuansa Base lead and the lowest class F1 on neutral
for all three classifiers. Use those observations as exploratory predictions
for NusaX. For each language and protocol, check whether Nuansa leads both
competitors and whether neutral F1 is strictly below both polarity F1s. Show
ties and counterexamples. Differences in training exposure, translation and
label frequency could change either ordering. There is no directional prediction
for the binary tasks or for the effect of filtering.

## Approved budget and order

Use the existing `frozen01` test populations and [locked suite](../configs/benchmarks/reference-v0.yaml).
Run Nuansa Base, mdhugol and Cardiff sequentially once per remaining split on
one free GPU. Seed 42, batch size 8, length 128, float32, no shuffling, tuning,
individual retry or additional passes. The researcher approved all seven splits:
21 classifier passes, at most 55,209 example predictions. Count repeated examples
across protocols here only for compute. Reuse controlled SmSA for offline replay.

| Order | Source | Controlled rows / groups | Official rows / groups |
| --- | --- | ---: | ---: |
| 1–2 | NusaX | 396 / 33 | 4,800 / 399 |
| 3–4 | IndoLEM fold 0 | 963 / 955 | 1,011 / 1,001 |
| 5–6 | PRDECT-ID full corpus | 5,333 / 5,224 | 5,400 / 5,288 |
| 7 | SmSA | 492 / 492 (completed) | 500 / 500 |

Source: [public02 audit](experiment_log.md#p04e--public02-verified--2026-12-16).
Run controlled before official within each source. Stop on mismatched inputs,
models, incomplete coverage or an interrupted attempt. Preserve partial files
privately for review. A new pass needs separate approval.

## Reporting rules

- Report macro-F1 and paired model gaps for each source, protocol and scoring
  rule. For NusaX, also report each of `ind ace ban bjn bug eng jav mad min nij sun bbc`
  and the arithmetic mean of their 12 macro-F1s separately from pooled macro-F1.
  Show class F1, support, truncation and the common untruncated subset.
- Within each population, resample whole connected groups for all classifiers
  together (10,000 draws, seed `20261215`). Keep the same group order and draws
  across NusaX languages. Report valid draws and individual descriptive 95%
  percentile intervals for pooled and per-language gaps. Treat gaps compatible
  with zero as indistinguishable from sampling noise. No multiplicity-adjusted
  claims. The language mean is a point summary.
- Compare the signs of unrounded pairwise gaps. A reversal describes an observed
  ordering only. The protocols share examples. Selection changes the class mix:
  neutral is 240/396 (60.6%) controlled versus 1,152/4,800 (24%) official on
  NusaX. Only three controlled groups are positive. Treat controlled estimates
  as descriptive even when intervals exclude zero. Avoid causal claims about
  filtering or tests that assume independent protocols.
- For binary gold, retain unrestricted argmax as the reference, counting neutral
  as an error and reporting its rate. Replay polarity-only decisions from the
  same probabilities. Keep binary and three-class results separate.
- After all runs, decompose each three-class macro-F1 gap using the neutral F1
  difference divided by three. Count pairwise shared errors (including all-three
  errors), all-three errors by gold class and identical wrong decisions.
  These counts cannot explain linguistic causes.
- [Source exposure](../docs/stages/04-public-datasets.md#released-system-exposure):
  Nuansa reports training on all four sources, including NusaX `ind`, `jav`,
  `sun`, `eng`. Other languages may share translated content. PRDECT-ID uses
  the full corpus; neither protocol establishes unseen-domain generalization.

## Reproduction

Use the same server installation as controlled SmSA: `fe41a7c8a54092efda223d98a43b59d5914449bc`
plus `benchmark-v0.patch` (SHA-256 `01f0fb6111b3fd0c3a075dc6826bc6a0a24f703e71b074e99d986401b1d3061a`).
The [runner](../src/sentbench/reference_v0.py) Git blob is
`c0d5d5e2e4dec889b53eb74f0cb0eeaf32c2b04a`; configuration blob
`5489efd4025c0c8f57b57314da939e5ac8d519ef`. See the
[server commands](../scripts/README.md#complete-reference-v0). Return only the
aggregate summary and execution counts. Record actual results and deviations
in a separate revision.
