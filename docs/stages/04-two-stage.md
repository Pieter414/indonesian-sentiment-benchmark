# Two-stage evaluation: question forms and label spaces

[Public layers](04-public-layers.md) · [Indonesian reviewer guide](04-question-review-id.md) · [Evaluation protocol](../research/protocol.md)

**[Automatic replay verified](../../research/experiment_log.md#two-stage-replay--2026-12-20).**
Independent review has only been tested on synthetic fixtures.
On the [verified IndoLEM replay](../../research/experiment_log.md#layers-a-and-b--automatic-replay--2026-12-20),
Nuansa predicted neutral on 62.64% of the 182 official rows containing `?`.
Macro-F1 went from 0.4836 to 0.8503 when the scorer forced a polarity choice
from the same probabilities. How often would independent readers call those
texts neutral, polar or impossible to judge? Binary labels alone cannot answer.

The two steps below apply to the same four `frozen01` sources and three
reference classifiers. They are an exploratory analysis of RQ3 and RQ4,
developed after seeing v0 results. They leave the nine project stages, C1–C3,
and the independent Stage 5 benchmark unchanged.

## 1. Prepare the evaluation before reading predictions

Use the [remote workflow](../../scripts/README.md#remote-handoff) for authorized
work in a checkout with the frozen manifests and the eight saved runs. Check
the revision and environment first. Both steps run offline with GPUs hidden.
For a review, follow the instructions below **before** `prepare` and use a
separate run name. For automatic markers alone:

```bash
CUDA_VISIBLE_DEVICES='' HF_HUB_OFFLINE=1 uv run --offline --no-sync sentbench two-stage --run questions-v1 --step prepare
```

Inspect `private/evaluation/questions-v1/prepared/spec.json`. Record the
returned `spec_sha256` and Git revision. The specification fixes the models,
canonical label order, scoring rules, seeds, eligibility, connected groups,
marker definitions and subset membership through counts and fingerprints.
It also binds any independent judgments. Preparation needs no prediction files.

| Population | Reference decision | Sensitivity |
|---|---|---|
| SmSA and NusaX | Three-class argmax | None |
| IndoLEM fold 0 and PRDECT-ID full corpus | Three-class argmax against binary gold; neutral misses the gold label | Compare negative and positive scores only |
| Independently reviewed rows with determinate sentiment | Three-class argmax against the review judgment | Show original scores on exactly these rows separately |

Ties go to the first eligible label in negative, neutral, positive order.
Keep official and controlled protocols separate. `question_mark` means `?`
after Unicode NFKC normalization, evaluated per language. `question_marker`
means an [Indonesian question word](../../configs/benchmarks/public-layers.yaml)
on `ind` rows only. Each cue has its own unmarked comparison group. A text can
match both, either or neither. Neither cue establishes intent.

### Optional independent review

Require documented permission for reviewer access and reannotation, privacy
clearance, two independent Indonesian readers and a separate adjudicator.
Choose the source, group budget, seed and sampling rule before drawing.
Start with IndoLEM if both source components are cleared. Never select rows
by prediction, model disagreement or correctness.

Create a restricted `private/evaluation/questions-review-v1/` directory.
Use the [plan example](04-public-layers.md#optional-blinded-review) as
`plan.json`, replacing the expired placeholders, source and roles. Set
`assignment.guide_sha256` from `sha256sum docs/stages/04-question-review-id.md`.
Require `ind` for all three roles; add `eng` for code-switching review.
Leave `features` empty for the question study.

The optional `sources.indolem.question_mark_groups` specifies how many of
`groups` must have a marked representative. Each connected group supplies
one seeded Indonesian representative. The rest of the budget comes from
unmarked representatives. An impossible quota stops sampling. Omit the field
for an unstratified seeded draw. Quotas and privacy exclusions change the
sample mix. Report each stratum separately and avoid population prevalence
claims from the combined sample.

Use `sentbench two-stage --run questions-review-v1 --review --step STEP` in
the same offline environment. Keep all records private. Follow this order:

1. `sample`: the coordinator checks `sample/items.json`. Copy
   `sample/worksheet.json` to `clearance.json`, fill `coordinator` and mark
   each item `safe` or `exclude`. Exclude items needing edits. No replacements.
2. `packets`: give each reviewer only the [question guide](04-question-review-id.md),
   their `packets/packet-A.json` and `packets/worksheet-A.json` (or B).
   Preserve the independent replies as `answers-A.json` and `answers-B.json`.
3. `compare`: check per-field `agreement_counts` against `paired_counts`,
   including agreement on uncertainty. Send only `compare/disputed.json`,
   `compare/worksheet.json` and the guide to the adjudicator. Save the returned
   worksheet as `resolution.json` even if no decisions are needed. Preserve
   agreed definite answers. Uncertainty may remain after review.
4. `prepare`: verify the locked records and freeze the judgment fingerprints.
   A judgment applies only to an exact source, ID and text match. Controlled
   runs use the intersection with the official sample. Use `--review` again
   for `score`.

Reviewers assess sentiment, communicative function, question form and context
separately. Insufficient context requires `indeterminate`. Such cases remain
in the audit and leave only the reviewed sentiment denominator. A definite
sentiment with uncertain form still counts for sentiment; it enters neither
side of the genuine-or-rhetorical versus absent comparison.

## 2. Replay and interpret

```bash
CUDA_VISIBLE_DEVICES='' HF_HUB_OFFLINE=1 uv run --offline --no-sync sentbench two-stage --run questions-v1 --step score
```

The scorer reconstructs the specification before opening predictions. It
checks each saved manifest, model, input and gold fingerprint, ID coverage,
canonical probability order, argmax and truncation metadata. A mismatch or
failed prediction blocks the report. Preserve existing files and investigate.
Use a new run name for amendments. The v0 inference allowance is exhausted.

Read `scored/report.md` and `scored/scores.json` under the run directory.
Reruns verify both files byte for byte. Keep small cells private until disclosure
review. In each entry under `runs`:

- `original` reproduces the v0 analysis for each applicable rule. Compare it
  with `layer_a` in the prior replay. Check the marker confusion matrices
  and paired comparisons against the corresponding `layer_b` subsets.
- `markers` compares presence (`selected`) with absence (`reference`).
  Binary `sensitivity` splits unrestricted neutral predictions into correct
  and wrong forced choices. Their sum must equal the original neutral count.
  The macro-F1 change describes the scoring rule, with no change to the model.
- `review` is absent as evidence when its value is `null`. Otherwise inspect
  `native_by_review`, `original_on_matched_rows`, `slices` and `by_marker`.
  `neutral_audit` counts independent readings of neutral predictions, including
  indeterminate cases. Reviewed polar complaints suggest missed sentiment;
  reviewed neutral requests suggest a label-space mismatch. Neither establishes
  that the original annotation was wrong.

Withhold macro-F1 if a task class is missing. Neutral detection needs both
neutral and polar gold. Undefined denominators display as a dash. Use the
[paired group intervals](04-public-layers.md#reading-paired-changes) for
changes in model gaps. They are descriptive, unadjusted for multiplicity and
do not test individual subset leads. Treat changes compatible with zero as
sampling noise. Nuansa reports exposure to all four sources.

## Model expansion

Run `uv run --offline --no-sync sentbench model-roster` locally to inspect
the [pinned inventory](../../manifests/public/stage1-candidates.toml) without
loading weights. The replay admits only A01 Nuansa Base, A04 Cardiff and A05
mdhugol. The [Track A roster](06-released-systems.md) also lists A02 Nuansa
Large and A06 Indonesian RoBERTa, which [passed the GPU checks](../../research/experiment_log.md#track-a-admission-checks--2026-12-20). A03 averages aligned
A01 and A02 probabilities only. It requires both components.

The [Track B roster](07-controlled-adaptation.md) lists two train-only
baselines and seven encoders, including NusaBERT, ModernBERT, mmBERT and
SEA-LION ModernBERT. Each encoder needs supervised adaptation. Training
defaults remain proposals. Keep comparisons within track, task and condition.

Before expanding, verify the real offline replay against both prior layers,
check independent judgments before interpreting intent, and complete the
[admission checks](../research/benchmark-expansion.md#assemble-track-a-from-verified-components).
Freeze a separate comparison manifest and obtain a new compute budget.

## Future investigations

The [PRDECT-ID observations](../../research/experiment_log.md#layers-a-and-b--automatic-replay--2026-12-20)
motivate two separate follow-ups. Both remain exploratory.

- **Length.** The mdhugol–Cardiff gap changed by +0.0711 (short minus long,
  descriptive 95% interval [0.0498, 0.0935]). The cutoffs count words and
  numbers. Check each tokenizer's truncation flags, restrict to common
  untruncated rows and compare similar label mixes before investigating
  context limits or information density.
- **Contrast.** All three models scored lower on reviews with contrast cues.
  Negative labels were more prevalent there. Compare matched lengths and
  class composition, then have independent readers distinguish mixed targets,
  conflicting opinions and noncontrastive uses of the cue. Measure human
  disagreement before attributing the pattern to ambiguity.
