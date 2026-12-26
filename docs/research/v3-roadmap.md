# V3 roadmap: independent evaluation and annotation

**Deferred proposal · 2026-12-26.** Would models selected on the [V2 public suite](v2-roadmap.md) still lead on independently sampled Indonesian comments?
Fieldwork is paused. Preserve the [protocol](protocol.md), [decision history](../../research/decisions.md), and [original hypotheses](hypotheses.md).
V3 carries forward the independent requirements of the [nine-stage roadmap](../roadmap.md#release-criteria). It grants no permission and sets no new sample size.

## What carries forward

| Work | Question and comparison | Evidence needed |
| --- | --- | --- |
| Natural benchmark and C1 | Compare released systems separately. For Track B, subtract IndoBERTweet's macro-F1 from the equal mean of NusaBERT, mmBERT, and SEA-LION ModernBERT. | [Random natural comments](../stages/05-natural-acquisition.md) from all five domains. Give domains equal weight in the pooled confusion matrix and rows equal weight within domain. Average seeds within each encoder first. |
| Matched diagnostics and C2 | Does informal wording increase the negative-recall penalty for sarcasm relative to literal complaints? | [Complete six-text scenarios](../stages/05-diagnostic-construction.md) with formal and informal versions of literal, sarcastic, and implicit complaints. |
| Matched diagnostics and C3 | Does informal wording increase the negative-recall penalty for implicit dissatisfaction relative to literal complaints? | Use the same validated scenarios as C2. Report genuine praise controls separately by register. |
| Optional public annotation audit | Do readers judge a public example neutral, polar, or indeterminate? | [Separate blinded review](../stages/04-two-stage.md#optional-independent-review) after source clearance. Keep reviewed and original labels separate. These examples cannot enter C1. |

### Natural comments

Verify eligible frames for delivery and customer service, buyer interactions, app and service reviews, product reviews, and general social media.
The [source matrix](../stages/05-source-eligibility.md) lists candidates. Buyer interactions require original messages, author roles, and thread or session keys.
IGAR authorization and archive integrity leave sampling coverage, grouping, and independence unresolved. An app-only study needs separate approval.
Require independent human judgments of the original text. Ratings and translated VADER labels cannot replace them.

Preserve questions and factual statements. Never sample by model output, prior polarity, or punctuation.
Screen all connected groups against the four original public families, V2 additions, and excluded inventories. Keep unresolved links out of the draw.
Withhold C1 if any planned domain, gold class, required fit, or minimum support is missing.

### Matched diagnostics

Require a writer independent of both readers and the adjudicator. Keep the same facts, event, target, and stance across registers.
Lock individual sentiment judgments before both readers validate construction, naturalness, register, and equivalence. Check length and punctuation cues.
Exclude a failed family from both interactions. Report attrition, positive recall, and the share of genuine praise predicted negative.

For each challenge, compute `penalty = recall(literal) - recall(challenge)` on negatives.
Estimate `penalty(informal) - penalty(formal)` per encoder and seed. A general decline on informal text could leave this interaction near zero.
Average seeds within each of the seven encoders, then weight encoders equally. Require all planned fits.
Separately authorized diagnostics can proceed while C1 is pending.

### Optional public review

Only use spare capacity after protecting independent benchmark review. For IndoLEM, require reannotation permission for both source components.
Freeze the sample budget, seed, and marked and unmarked groups before drawing. Never select by prediction or error.
Use the [question guide](../stages/04-question-review-id.md) to judge context, sentiment, function, and form separately.
Lock judgments before scoring. Compare on matched determinate rows and report unresolved cases and sampling strata separately.
The existing workflow covers Nuansa Base, Cardiff, and mdhugol. Additional pairs require a separate plan.

## Conditions for resuming

Follow the [freeze sequence](../stages/05-independent-benchmark.md#freeze-sequence) separately for each collection.
The [F3 simulations](../stages/05-f3-design.md#what-the-simulations-found) are planning evidence. No candidate allocation qualifies for confirmation yet.

- [x] **F1:** Preserve the methodology and exclusion rules.
- [x] **F2:** Retain [Indonesian guide v0.1](../../research/decisions.md#2026-12-22--d21--indonesian-guide-approval). Exclude every guide, trial, and rehearsal family.
- [ ] **F3:** Confirm permissions, privacy, eligible groups, and hours for [two independent readers](../../research/decisions.md#2026-12-22--d22--two-independent-human-readings-for-f3), a separate adjudicator, and a separate diagnostic writer where needed. Justify margins, precision, power, support, allocation, reserves, and stopping limits.
- [ ] **F4:** Freeze private membership, links, seeds, packet order, and fingerprints before annotation.
- [ ] **F5:** Preserve original readings, pre-adjudication agreement including indeterminate cases, adjudications, validation, exclusions, and support. Verify private gold independently of model inputs.
- [ ] **F6:** Pin both tracks, scripts, configuration, and comparisons. Complete F5 and F6 before benchmark predictions. Obtain separate execution approval.

Retain the [planned analysis](protocol.md#planned-analysis): encoder seeds `13`, `37`, `71` for the existing fits, 10,000 paired draws with seed `20261215`, and 95% intervals.
Resample connected groups within strata for C1 and whole scenarios for C2 and C3. Report seed variation separately.
Keep Holm adjustment at 0.05 across C1, C2, and C3 only. Unavailable tests contribute `p = 1` for adjustment only.
Reserve fresh evidence for hypotheses formed after inspecting outcomes.

No annotation hours or compute are allocated. Future staff commitments, source eligibility, sample sizes, run budgets, and executable revisions remain unknown.
