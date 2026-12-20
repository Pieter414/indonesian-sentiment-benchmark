# Layers A and B: replay and exploratory subsets

[Stage 4](04-public-datasets.md) · [Reference v0](../../research/reference_v0.md) · [Remote commands](../../scripts/README.md#public-layers-a-and-b)

**[Automatic replay verified · 2026-12-20](../../research/experiment_log.md#layers-a-and-b--automatic-replay--2026-12-20).**
The optional review workflow has only been tested on synthetic fixtures. These analyses address
[RQ3 and RQ4](../research/questions.md) after we saw the public results. They
cannot establish independent generalization, recover Nuansa's private splits,
or substitute for the Stage 5 study of C1–C3. Layers describe analyses.
Both use Track A classifiers. Track B adaptation stays separate.

For the question-mark follow-up, use the [two-stage evaluation](04-two-stage.md)
and its separate reviewer guide. The [length and contrast follow-ups](04-two-stage.md#future-investigations)
remain exploratory.

## Automatic replay

On the authorized server, `sentbench public-layers --run layers-v1` defaults
to `--step auto`. It checks the locked suite and the eight saved runs against
`frozen01`, including text, labels, grouping, models, prediction coverage and
fingerprints. Missing or changed inputs stop scoring. No model loads or new
predictions are needed.

Look under `private/layers/layers-v1/auto/`. Start with `report.md`, then
inspect `scores.json` → `runs` → run name → `rules` → scoring rule. Replaying
the same command checks the existing files byte for byte. Use a new run name
for amendments. Record the Git revision, policy, environment and returned
digest in the experiment log before sharing approved results. Keep small
cells private until disclosure review.

- `layer_a` reproduces the original reference analysis for that run and rule.
  Keep official and controlled populations separate. For binary tasks, report
  unrestricted decisions first and polarity-only decisions as a sensitivity
  check. Neutral predictions count as errors under unrestricted binary scoring.
- `layer_b` → language → `contrasts` compares two subsets of the same rows.
  Inspect `selected` and `reference` support, group counts, confusion matrices,
  class metrics and truncation before interpreting `comparisons`. Never pool
  across sources or count translated versions as independent observations.
  Nuansa reports exposure to all four source families.

### What counts as a marker

The [versioned rules](../../configs/benchmarks/public-layers.yaml) describe
surface cues. Each `marker:` compares presence with absence. Features can
overlap. A marker can miss genuine cases and match unrelated uses.

| Feature | Rule |
|---|---|
| `emoji` | Unicode emoji presentation, pictograph with emoji variation selector, or keycap sequence in the original text. Plain digits do not count. |
| `question_mark` | Literal `?` after Unicode NFKC normalization. |
| `short`, `long` | At most 4 or at least 12 alphanumeric tokens after NFKC and case folding. Punctuation-only text has zero tokens. These exploratory cutoffs are independent of each model's tokenizer. |
| `length:short_vs_long` | Short versus long directly, omitting intermediate lengths. |
| `negation_marker`, `contrast_marker`, `slang_marker`, `question_marker` | At least one whole token from the corresponding Indonesian list. Applied only to `ind` rows. |
| `mixed_lexicon` | At least one Indonesian and one English anchor on an `ind` row. Actual code-switching requires review. |

Report negative recall on negative gold. Negative false-positive rate (FPR)
uses neutral plus positive gold on SmSA and NusaX, and positive gold on
IndoLEM and PRDECT-ID. FPR measures a polarity error. It cannot identify
complaint intent. Withhold macro-F1 when any task class is absent.

### Reading paired changes

For each pair, compute **left minus right** within each subset, then subtract
the reference gap from the selected gap. For example, gaps of +0.02 with a
marker and −0.03 without it give a change of +0.05. Lower FPR is preferable.
An observed ordering change alone does not establish a reliable difference.

The [paired bootstrap](../../src/sentbench/evaluation/slice_gaps.py) resamples
connected groups in the union of both subsets, applying each group's weight
to both sides and all classifiers. It draws multiplicities for identical group
contributions together. The [reference settings](../../src/sentbench/benchmark.py)
specify 10,000 draws and seed `20261215`. Each comparison stands alone.
The JSON includes changes for macro-F1, negative recall and negative FPR.

Each side needs at least two groups per required denominator for an interval:
every gold class for macro-F1, negatives for recall, nonnegatives for FPR.
Report valid draws and the descriptive 95% percentile interval when at least
two draws retain all required denominators. This minimum cannot guarantee
precision. Treat changes compatible with zero as sampling noise. Sparse
support, overlapping markers and multiple comparisons limit interpretation.

## Optional blinded review

Only proceed with documented source-specific permission for private human
review, suitable handling arrangements and available reviewers. A plan records
the coordinator's decision; the software cannot establish rights. Use the
approved environment and secure transfer channels. Never send text to an
external service. This workflow is separate from the guide trial and Stage 5
forms. It never changes sentiment labels.

Create a restricted `private/layers/<run>/` directory. Put `plan.json` there.
Use pseudonymous roles, an approved group budget per source, an exclusive
expiry date and the output of `sha256sum docs/stages/04-layer-review-id.md`.
The following example uses placeholders and an expired date intentionally.

```json
{
  "assignment": {
    "guide_sha256": "<replace with the guide SHA-256>",
    "revision": "review-v1",
    "seed": 20261220,
    "reviewers": ["r1", "r2"],
    "adjudicator": "r3",
    "languages": {"r1": ["ind", "eng"], "r2": ["ind", "eng"], "r3": ["ind", "eng"]}
  },
  "sources": {
    "smsa": {"authorization": "<private decision reference>", "expires": "2000-01-01", "groups": 2}
  }
}
```

Run `sentbench public-layers --run <run> --step <step>` in the approved
environment for each step below. Make working copies of worksheets at the run
root. Leave generated subdirectories unchanged.

1. **`sample`** draws one Indonesian comment per selected connected group
   within each named official source (`smsa`, `nusax`, `indolem`, `prdect_id`).
   The seeded draw ignores model outputs and class labels. Only the coordinator
   sees `sample/items.json`. Copy `sample/worksheet.json` to `clearance.json`,
   fill `coordinator`, and mark each item `safe` or `exclude`. Exclude anything
   requiring masking or edits. No automatic replacements.
2. **`packets`** creates reviewer-specific IDs and ordering. Give each reviewer
   only the [guide](04-layer-review-id.md), their `packets/packet-A.json` and
   `packets/worksheet-A.json` (or B). Collect the two independently completed
   worksheets as `answers-A.json` and `answers-B.json`. Preserve both originals.
3. **`compare`** validates complete responses and records raw per-field agreement
   counts out of `reviewable`, including agreement on uncertainty. Give the
   third reviewer `compare/disputed.json` and `compare/worksheet.json`. Save the
   completed worksheet as `resolution.json`, even if `decisions` is empty.
   Resolve disagreements and uncertain responses. Preserve agreed definite tags.
4. **`reviewed`** verifies all prior records and writes the private decisions
   under `resolved/` and combined reports under `reviewed/`. A tag applies only
   where source, example ID and exact text match. The controlled analysis uses
   the intersection with the official sample. For each reviewed feature, compare
   `yes` with `no`, or informal with formal for register. Unreviewed and still
   uncertain cases enter neither side. Use `reviewed_rows` and the two subset
   sizes to account for missing judgments.
