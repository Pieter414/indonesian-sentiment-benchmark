# Track B public evaluation v1 · protocol · 2026-12-20

**Prepared for budget review.** The [validation study](track_b_final_v1.md)
and [Track A results](track_a_v1_tables.md) were available before this
protocol. All comparisons here are descriptive. The independent natural
pilot and matched diagnostic families remain necessary for C1–C3.

## Questions and expectations

1. **RQ2/RQ3:** Does the ordering on SmSA persist across public sources,
   protocols and seeds? Expect some reversals: the leading development
   models changed with the seed. Consistent advantages in lexical coverage
   could instead preserve the ordering. Show each encoder's rank per seed
   and by mean. Use unrounded scores, equal ranks for exact ties, and include
   all ties at the top-three boundary. Do not pool unrelated tasks.
2. **RQ3:** In NusaX, describe B04−B02, B07−B05 and B08−B03. Broader
   pretraining may help some languages; shared translated content or
   tokenization could explain apparent differences. Show all 12 languages,
   the equal-language mean and pooled macro-F1 separately. Controlled
   NusaX contains only 33 groups, three positive. Selection favors resolved
   links. These results cannot establish performance on natural code mixing.
3. **RQ4:** Does question form coincide with neutral predictions and changes
   in binary performance under forced polarity? The Track A pattern might
   recur after three-class supervision, or class mix might explain it.
   Freeze the `questions-v1` markers before predictions. Retain question
   marks per language and Indonesian question words. These are surface
   cues; independent judgments are required for intent. Explore Indonesian
   contrast markers and short versus long inputs using the existing
   [marker rules](../configs/benchmarks/public-layers.yaml). Show length
   contrasts again on the common untruncated subset.

## Admission and inference

Use the [public configuration](../configs/benchmarks/track-b-public.toml),
the [verified final settings](../docs/stages/07-controlled-adaptation.md#final-seeds--2026-12-20)
and the [classical protocol](experiment_log.md#track-b-public-readiness--protocol-2026-12-20).
Admit all B02–B08 checkpoints from seeds 13, 37 and 71, B00 and B01.
Keep the 10,520 supervised examples and the 1,252 validation examples
unchanged. No further selection, refitting, calibration or ensembling.

Require matching fingerprints from the original automatic question
specification for both protocols of SmSA, NusaX, IndoLEM fold 0 and
PRDECT-ID full corpus. Keep the original `frozen01` labels, annotation
eligibility and connected groups for each protocol. Match every controlled
input to its official source, ID and text. Within a model and source,
predict once on official inputs in sorted ID order, then select the
controlled predictions by ID. Any mismatch blocks preparation. Never
deduplicate between sources. The [reference sizes](../configs/benchmarks/reference-v0.yaml)
give 11,711 official and 7,184 controlled rows. Across 23 fits this requires
269,353 predictions and 434,585 scored entries before sensitivity analyses.

The CPU baselines consume the full text. For them token counts describe
whitespace-delimited words. Use pinned tokenizers for transformers,
maximum 256 tokens, FP32, eval mode, batch eight, offline. Preserve
original token counts and truncation flags. Hide gold from adapters.
Reserve the execution once, use one worker per GPU and enforce a common
wall-clock deadline of half the approved aggregate seconds less ten seconds.
Count worker startup and output writing within the deadline. On failure,
preserve all private records and stop. No retries without a separate decision.

## Replay and statistical rules

- Require all 184 classifier–population combinations. Reject duplicate,
  missing, failed or misaligned predictions. Keep private coverage records
  and withhold incomplete rankings. Report whole, common untruncated and
  any-truncated subsets. Suppress cells pending disclosure review.
- Use three-class argmax, ties to the first eligible canonical label.
  For IndoLEM and PRDECT-ID, unrestricted output is primary: neutral
  misses binary gold. Report neutral output rates. Replay polarity-only
  from the same scores and count correct and wrong forced decisions.
- Retain per-fit confusion matrices, class measures, support, accuracy,
  negative recall and negative false-positive rate. Withhold macro-F1
  when a gold class is absent. Use arithmetic means and sample SD across
  the three fitted seeds. The classical references have one fit each.
- Compute pairwise gaps within each task and protocol. Draw 10,000 paired
  connected-group bootstrap samples with seed `20261215`, using the same
  draws for all models and seeds and preserving group order across NusaX
  languages. In each draw compute each fit's metric before averaging within
  encoder. For subset comparisons draw intact contributing groups and take
  the selected-side gap minus the reference-side gap. Require at least two
  groups per required denominator on each side for intervals. Report valid
  draws; require at least two valid draws for a descriptive percentile 95%
  interval. Show SD of paired seed differences separately.
- Treat differences smaller than observed seed variation or compatible with
  zero under group resampling as noise. Observed reversals do not establish
  a change in generalization. The protocols overlap, and the intervals are
  conditional on fitted models and unadjusted for multiple comparisons.

See [operator instructions](../scripts/README.md#track-b-public-evaluation).
Record readiness results and any subsequent inference decision separately.
