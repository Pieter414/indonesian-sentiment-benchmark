# Stage 5: Construct matched diagnostic families

[Stage 5 overview](05-independent-benchmark.md) · [C2 and C3](../research/hypotheses.md#matched-register-design-for-c2-and-c3) · [Precision and capacity](05-quality-statistics.md#plan-sample-size)

This coordinator protocol defines the construction and review process. Keep intended conditions, family links and hypotheses out of the sentiment packet. The illustrations in the guide, research notes and earlier trials are excluded from the test inventory, including close rewrites.

## Write one scenario in six forms

Before writing variants, record a private scenario ID, event, target, author stance, failure outcome, relevant facts and platform context. Use a fresh scenario that makes sense without a parent message. A speaker writes each cell in natural Indonesian.

| Condition | Formal | Informal | What must distinguish the condition |
| --- | --- | --- | --- |
| Literal explicit negative | One text | One text | The author states dissatisfaction directly and literally. |
| Sarcastic negative | One text | One text | Apparent praise conflicts with an explicit failure. The text supports an ironic reading without outside knowledge. |
| Implicit negative | One text | One text | The wording supports dissatisfaction without direct evaluation or ironic praise. An adverse event alone is insufficient. |

Keep the same target, facts, outcome and negative stance across all six. Change how the author expresses the judgment. Formal versions use ordinary standard Indonesian. Informal versions use plausible conversational phrasing. Avoid mechanical abbreviation, artificial formality or a single repeated marker that identifies a condition.

Match length and platform cues where feasible. Check that changes to negation, severity, timing, politeness, punctuation or emoji do not introduce a different failure or supply an unintended sentiment cue. Record residual differences by cell. A claim about register is weaker if only one register changes the facts or intensity.

Use opaque item IDs and a private map to the scenario, text revision, register, condition and connected source group. Identify shared templates and paraphrases before counting independent families. Keep every related version in one split and resampling group. Use at most one six-cell family per underlying scenario for the primary contrasts.

## Add genuine praise separately

Write literal positive controls in both registers on comparable topics. They should make approval credible without irony. Do not force a negative outcome into genuine praise. Mix controls into blinded review and validate their sentiment, naturalness, register and absence of sarcasm. Preserve any source links. Count accepted controls separately from negative families.

Report positive recall and the proportion predicted negative among accepted positive controls, overall and by register. Show denominators. An always-negative system can achieve perfect negative recall while failing every control. Controls do not enter the negative-recall interactions or estimates of natural prevalence.

## Validate in two passes

Use two independent speakers who understand the relevant language varieties and a separate adjudicator. The [construction check](../../src/sentbench/diagnostic.py#L236-L248) requires all three to be independent of authorship across the inventory. Confirm a separate writer and record assignments privately. The same qualified speakers may do both passes in order.

1. **Individual sentiment.** Shuffle each packet independently, separate related texts and hide construction notes, related items, peer answers and model outputs. Apply the frozen guide to each text alone. Preserve original decisions, explicitness, evidence and flags. Record [pre-adjudication agreement](05-quality-statistics.md#review-independent-annotations) before resolving sentiment disagreements.
2. **Construction checks.** Lock individual responses before revealing relationships. Each speaker independently records naturalness, perceived register, sarcasm and whether the author's evaluation is explicit or implicit for each item. Then show the related texts together. Check target, event, outcome, stance and factual equivalence. Record a reason for each failed or uncertain check. Compare the independent judgments with the intended cells only after both reviews are saved.

Keep the sentiment decision separate from construction validity. A sarcastic text may communicate an implicit negative stance even when the failure is explicit. Its surface praise does not establish positive sentiment. Do not relabel a factual report to meet an intended implicit condition.

## Accept or exclude a family

Require six distinct cells with determinate negative gold labels. Both validators must support the intended register and construction, naturalness and equivalence. Literal complaints require direct negative evaluation. Sarcastic complaints require irony and a stated failure. Implicit complaints require supported indirect dissatisfaction without sarcasm.

| Finding | Disposition before prediction |
| --- | --- |
| A cell is missing, repeated or lacks complete independent review | Hold incomplete work for completion. Exclude an incomplete family at closeout. |
| A judgment remains indeterminate, has another polarity or fails the intended construction | Record the item reason. Exclude the whole family from both matched analyses. |
| Reviewers cannot verify naturalness, register, shared facts or target | Record the failed check and exclude the family. An adjudicator cannot waive independent validation. |
| A control fails validation | Exclude that control and report the reason. Check any shared source restrictions separately. |

If a revision is needed, preserve the rejected version and its reviews. Register a new inventory revision before fresh blinded review of the family. Repeat both passes with independent reviewers who have not seen the intended answers. Never combine judgments across versions or revise after predictions. Stop at the prespecified revision and workload limits.

Report proposed, reviewed, revised, rejected and accepted families by reason, plus control counts by register. Count unique scenarios separately from attempts. With `F` accepted independent families and `P` accepted control texts, the scored inventory contains `6 × F + P` texts. Additional transformations are exploratory and outside this count.

## Score the matched contrasts

For each encoder and seed, let `R(condition, register)` be negative recall on the same accepted families. For challenge `c`, calculate:

```text
penalty(c, r) = R(explicit, r) − R(c, r)
interaction(c) = penalty(c, informal) − penalty(c, formal)
```

C2 uses sarcasm and C3 uses implicit dissatisfaction. A positive interaction means the challenge costs more recall in informal language. It does not follow from low informal recall alone. The six cells do not identify a joint sarcasm and implicitness effect.

Average the interactions over seeds within each encoder, then equally over the seven [Track B encoders](07-controlled-adaptation.md#candidate-roster). Report each encoder. Resample whole scenarios with all cells, systems and seeds together. Apply the [coverage and inference rules](../research/protocol.md#planned-analysis) if a prediction, model, seed or required family support is missing. Never drop difficult families after seeing predictions.
