# V2 research roadmap

Would we choose the same sentiment model on independent Indonesian comments as on familiar public benchmarks?

**Proposal · 2026-12-26.** V2 names the next experiments after the public V1 comparisons.
The [nine-stage roadmap](../roadmap.md#release-criteria) still defines Releases 1 and 2.
The [decision log](../../research/decisions.md) and [evaluation protocol](protocol.md) govern the study.
This proposal grants no permission to access sources, annotate, run experiments, or publish.

## Where to resume

The [public comparisons](../stages/09-publication.md#what-the-public-results-support) found that the scoring rule changed the order of IndoBERTweet and NusaBERT on IndoLEM fold 0.
Both gaps on PRDECT-ID fell within training noise. The comparison was exploratory because the ranks informed the choice of models.
These observations motivate two separate questions: how much did the scoring rule change the gap, and what would readers call neutral?

| Work | Evidence in hand | What remains open |
| --- | --- | --- |
| Public evaluation | [Four-source audit and supervision freeze](../../research/experiment_log.md#p04e--stage-4-closeout--2026-12-16), [Track A](../../research/track_a_v1_tables.md), and [Track B](../../research/track_b_public_v1_tables.md) | Estimate the change in the gap directly. The proposed independent review of public examples remains pending. |
| Independent evaluation | [Indonesian guide v0.1 approved](../../research/decisions.md#2026-12-22--d21--indonesian-guide-approval) after the 60-comment trial | F3 remains open. No source has passed all sampling checks. No allocation is frozen. |
| Additional datasets | [Candidate review](benchmark-expansion.md#candidate-datasets) and [synthetic adapters](../stages/04-extensions.md) | Each real import needs rights, task, and overlap checks. |

**Planning baseline, 26 December 2026.** The earlier guide trial established no commitment of hours for V2.
With no annotators currently available, prioritize review of the early findings for the blog. Defer IGAR feasibility work, acquisition, human review, and diagnostic writing.
When capacity changes, check the [independent benchmark requirements](#independent-benchmark) before assigning readers to the optional public audit.
If fieldwork stays paused, limit conclusions to the public comparisons.

## Experiment matrix

The IDs identify proposals. P0 covers the central questions, P1 covers targeted follow-ups, and P2 and P3 can wait.
Priority does not confer approval. Only [C1, C2, and C3](hypotheses.md) belong to the proposed confirmatory family.

| ID | Priority | Question and evidence required | Report |
| --- | --- | --- | --- |
| V2-E01 | P0 | How much does forced polarity change the model gap? Use verified V1 probabilities on identical binary examples. | Both gaps, their paired difference, and neutral rates. Exploratory. |
| V2-E02 | P0 | How do readers interpret public examples? Requires the separate [blinded audit](#public-annotation-audit). | Original and reviewed judgments on matched rows, disagreement, and unresolved cases. Exploratory and optional. |
| V2-E03 | P0 | Which systems transfer to [natural comments](#natural-comments)? Requires all five domains for C1. | Track A comparisons and Track B three-class macro-F1, including C1. |
| V2-E04 | P0 | Which rankings change across compatible domains? Use the frozen natural sample. | Within-track scores, changes in paired gaps, and ranking uncertainty by domain. |
| V2-E05 | P0 | Does informal wording amplify the sarcasm penalty? Requires [validated scenarios](#matched-diagnostics). | C2: change in the negative-recall penalty by register. |
| V2-E06 | P0 | Does informal wording amplify the implicit complaint penalty? Use the same scenarios as E05. | C3: change in the negative-recall penalty by register. |
| V2-E07 | P1 | Do rankings transfer to [additional public datasets](#additional-public-datasets)? | Separate results for each eligible source and task. |
| V2-E08 | P1 | Does preprocessing explain a gap? Compare raw and documented inputs on matched rows. | Paired changes and an isolated emoji comparison where supported. |
| V2-E09 | P1 | Does truncation explain a gap? Use each tokenizer's retained context. | Token counts, truncation rates, and scores on the shared untruncated subset. |
| V2-E10 | P1 | Do gaps change on speaker-verified code-switching? | Separate Indonesian-English mixing, regional mixing, and translated NusaX results. |
| V2-E11 | P2 | How much supervision does each encoder need? Requires shared nested training subsets and a new budget. | Learning curves with subset and training-seed variation. |
| V2-E12 | P2 | What resources does each system use? Requires matched hardware and repeated measurements. | Latency, throughput, peak memory, and training cost. |
| V2-E13 | P3 | How useful are frozen representations? Requires a separate Track C protocol. | Shared classifier results with fixed extraction and pooling rules. |

Review [Stage 8](../stages/08-extensions.md) after Release 1. Drop extensions before cutting independent readings or overlap checks.

## Public annotation audit

**E01: scoring rules.** Keep official and controlled results separate. For IndoLEM fold 0 and PRDECT-ID, count neutral as a miss under the primary rule.
For the sensitivity analysis, choose the higher positive or negative score from the same probabilities.
Define the gap as the first model's macro-F1 minus the second's. Use the same model order throughout.

- [ ] Freeze the pairs, populations, seeds, and scoring specification before replay. Verify saved probabilities, input identities, and coverage.
- [ ] Compute `gap(forced polarity) - gap(unrestricted)` inside each shared group bootstrap draw. Keep seeds paired. Separate intervals for each gap cannot answer this question.
- [ ] Report both gaps and the interval for their change. Call a reversal only when the order changes. A fresh compatible holdout is required for confirmation.

**E02: human judgments.** Start with [IndoLEM](../stages/04-two-stage.md#optional-independent-review) only if both source components permit reviewer access and reannotation.
The current review workflow covers Nuansa Base, Cardiff, and mdhugol. Reviewing the highlighted V1 pairs requires a separate comparison plan.

- [ ] Document privacy clearance, two independent Indonesian readers, and a separate adjudicator. Freeze the group budget, sampling rule, seed, and marker definitions.
- [ ] Draw one representative per sampled group. Include comments with and without `?`. Analyze question words separately. Never select by model output, disagreement, or error.
- [ ] Hide original labels and predictions. Use the [question guide](../stages/04-question-review-id.md) to judge sentiment, communicative function, question form, and context separately.
- [ ] Preserve both submissions. Report agreement by field and unweighted Cohen's kappa for sentiment before adjudication, including `indeterminate`. Report undefined statistics explicitly.
- [ ] Lock reviewed judgments before replay. Cross-tabulate original labels against reviewed sentiment. Score each task on the same determinate rows and report unresolved cases separately.
- [ ] Report marked and unmarked groups separately. A quota sample cannot establish population prevalence. Keep the original labels and the four-source freeze intact.

A neutral request can expose a mismatch with binary labels. A negative complaint can expose missed sentiment. Missing context can leave the reading unresolved.
Disagreement alone establishes neither an annotation error nor independent generalization.
Later audits could examine mixed opinions in SmSA, contrast in PRDECT-ID, and sentiment preservation across linked NusaX translations.

## Independent benchmark

### Natural comments

Use the [source eligibility matrix](../stages/05-source-eligibility.md) to assess these leads. Assign each comment to one domain by subject before sampling.

| C1 domain | Candidate | Evidence still needed |
| --- | --- | --- |
| Delivery and customer service | Berrybenka or Compass | Original customer wording, authority to reuse it, and conversation grouping. |
| Buyer interactions | Marketplace Comment, then KASKUS | Verbatim buyer turns, roles, channel, and thread or session keys. Seller replies alone are insufficient. |
| App and service reviews | IGAR v3 | Coverage by app and date, preserved wording, links between edits or exports, privacy, and independence. |
| Product reviews | Bittersweet by Najla v1 | Platform rights and the original filtering rules. |
| General social media | Indonesia Lawyers Club v1 | Collection method, reply links, and permission to retain a private snapshot. |

The researcher confirmed IGAR authorization and the archive passed integrity checks. Sampling eligibility remains open.
Keep ratings and translated VADER labels out of sampling, reviewer packets, and model inputs.
An app-only study requires separate approval and cannot establish C1.

Before the draw, [check independence](../stages/05-natural-acquisition.md) against all four public sources, including rows outside the controlled splits.
Exclude connected groups with prohibited or unresolved links. Draw randomly within each eligible domain.
Retain factual statements and questions. Never enrich the sample by punctuation, polarity, rating, or model output.
For C1, give each domain equal weight in the pooled confusion matrix and each row within a domain equal weight.
Compute macro-F1 per seed, then average within each encoder. Subtract IndoBERTweet's mean from the equal mean of NusaBERT, mmBERT, and SEA-LION ModernBERT.
Withhold C1 if a planned domain, gold class, required fit, or minimum support is missing.

### Matched diagnostics

An independent writer creates [six texts per scenario](../stages/05-diagnostic-construction.md): literal explicit complaints, sarcastic complaints, and implicit complaints in formal and informal Indonesian.
Hold the event, target, facts, and stance fixed. Add genuine praise in both registers as separate controls.

- [ ] Lock blinded individual sentiment judgments first. Then have both readers independently validate naturalness, register, sarcasm, explicitness, and factual equivalence.
- [ ] Check whether length or punctuation reveals the intended condition. Record residual differences and exclusions before prediction.
- [ ] Require all six validated negative texts for both E05 and E06. Exclude the whole family if a cell fails. Report praise recall and negative predictions on praise separately.

For each challenge, calculate `penalty = recall(literal) - recall(challenge)` on negative examples.
Compare `penalty(informal) - penalty(formal)` per seed and encoder. Average seeds first, then weight all seven Track B encoders equally.
Withhold the affected contrast if any required model or seed is missing.
Separately authorized diagnostics can proceed while C1 is pending. They cannot estimate how often these phenomena occur in natural comments.

### Freeze checklist

Track each collection separately in the [freeze sequence](../stages/05-independent-benchmark.md#freeze-sequence). Record the owner, date, revision, and predecessor at each step.

- [x] **F1: methodology.** Define acquisition, construction, exclusion, and review rules.
- [x] **F2: Indonesian guide.** Retain the approved guide. Exclude all guide, trial, and rehearsal families from evaluation.
- [ ] **F3: capacity.** Confirm actual hours for [two independent human readers](../../research/decisions.md#2026-12-22--d22--two-independent-human-readings-for-f3) and a separate adjudicator. Diagnostics also need a writer outside those roles.
- [ ] **F3: sampling design.** Verify eligible frames, institutional requirements, de-identification, group sizes, and expected losses. Justify margins and support floors. Check precision, power, and false positives before fixing counts, seeds, reserve order, and stopping limits.
- [ ] **F4: inventory.** Verify private membership, group isolation, controls, fingerprints, and shuffled packets. Finish F3 and F4 before annotation. Never replace an item because of its judgment.
- [ ] **F5: private gold.** Both readers independently judge each text without ratings, model outputs, or peer answers. Preserve original readings and [measure agreement](../stages/05-quality-statistics.md) before adjudicating disputes. Reconcile validation, exclusions, class counts, groups, and overlap. Keep unresolved cases outside the three-class score.
- [ ] **F6: evaluation.** Freeze both tracks' comparisons, checkpoints, preprocessing, seeds, and analysis rules. Complete F5 and F6 before either track predicts on the independent collection.

The [F3 screens](../stages/05-f3-design.md#what-the-simulations-found) tested provisional budgets. Even the 5,600-submission reference design lost C1 power under adverse assumptions.
No design qualifies yet. If only the readers and adjudicator return, [reassess natural-only power](../stages/05-f3-design.md#if-only-the-two-readers-and-adjudicator-are-available) and leave C2 and C3 pending.

## Additional public datasets

Keep additions evaluation-only. Preserve `public02`, `frozen01`, the `public-v2` overlap policy, and controlled SmSA supervision.

| Candidate | Intended use | Admission condition |
| --- | --- | --- |
| Indonglish | Indonesian-English code-switching | Verify corpus and platform rights, original posts, actual mixing, and reviewer fluency. Link processed variants. |
| ID-SMSA v3 | Separate finance comparison | Verify tweet reuse and the financial target. Score each original tweet once, link translations, and disclose removal of disagreements. |
| Mobile app reviews | Supplementary app comparison | Check noncommercial terms, text processing, and emotion-based label definitions. Exclude the processed release from C1. |
| `ecomm_sarcasm` | Negative recall if all retained examples are negative | Verify rights and membership. A count match supports reconstruction only. |
| Nuansa historical sets and deadpan pairs | Published comparison or replication | Keep results author-reported until authorized inventories, labels, checkpoints, and scorers match. Require both pair members correct. |
| Javanese-Indonesian mixed text and Karonese sentiment | Deferred regional extensions | Verify provenance, translation direction, labels, rights, and qualified speakers. |

Apply the [source admission checks](benchmark-expansion.md#duplicate-and-task-audit-against-the-four-frozen-sources) to each revision:

- [ ] Record permitted uses, privacy controls, retention, task, label mapping, sampling unit, and version before import. Validate the adapter with invented fixtures.
- [ ] Check exact and near duplicates against all four official families, other candidates, and excluded inventories. Link threads, translations, and derivatives. Quarantine unresolved groups.
- [ ] Document supervision, prior evaluation, verified overlap, and unknown exposure separately. Freeze a private manifest and report retained classes, groups, and losses.
- [ ] Verify complete predictions and reproduce the authorized aggregate report offline. Keep binary, three-class, target-specific, and single-class results separate.

## Evaluation and release checklist

- [ ] Before each proposed run, record the prediction, competing explanation, configuration, seeds, and limits in the [experiment log](../../research/experiment_log.md). Obtain approval for that plan. Record results in a later revision.
- [ ] Verify the six [Track A systems](../stages/06-released-systems.md) and the seven [Track B encoders and two baselines](../stages/07-controlled-adaptation.md). Reuse compatible frozen fits with final seeds `13`, `37`, and `71`. Keep the tracks separate.
- [ ] Report class support, confusion matrices, per-class measures, failures, and truncation. Withhold complete rankings for incomplete coverage. Preserve unsupported contrasts as evidence gaps.
- [ ] Follow the [analysis protocol](protocol.md#planned-analysis): 10,000 paired group bootstrap draws with seed `20261215`, whole scenarios for diagnostics, and 95% intervals. Report training-seed variation separately. Treat gaps below measured noise as indistinguishable.
- [ ] Apply Holm correction at 0.05 across C1, C2, and C3 only. Use `p = 1` for unavailable tests solely for adjustment. Report each missing test and its reason.
- [ ] For Release 1, verify the independent pilot, diagnostics, and both track reports. Keep public audit results separate from the primary endpoint.
- [ ] For Release 2, address inadequate precision and reserve a fresh holdout for claims developed after seeing results. Complete the [publication checklist](../stages/09-publication.md#release-2-checklist), including prior work, limitations, and offline replay.
- [ ] Review attribution and disclosure before sharing code, permitted manifests, the guide, aggregate tables, or private evaluation instructions. Keep raw text, identifiers, test splits, judgments, row-level predictions, and checkpoints private.
