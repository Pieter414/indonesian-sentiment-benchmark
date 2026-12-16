# Evaluation protocol v0.2

[Documentation index](../README.md) · [Research questions](questions.md) · [Statistical analysis](../stages/09-publication.md)

**Stage 1 design complete · 2026-12-15.** The [resource assessment](feasibility.md) supports starting Stage 2 with synthetic examples. The [decision history](../../research/decisions.md) records the scope of this revision. Freeze the experimental protocol after the pilots and before inspecting either track's test results.

## Primary task

Classify the author's sentence-level sentiment as `negative`, `neutral`, or `positive`. Use the highest aligned class score (argmax). The primary endpoint is macro-F1 on eligible, independently collected natural comments.

Keep public evaluation, natural comments, and constructed diagnostics in separate tables. Keep binary, three-class, and target-specific sentiment separate. Do not average unrelated tasks into a single ranking.

| Track | Eligible models | Controlled comparison |
| --- | --- | --- |
| [A](../stages/06-released-systems.md) | Released classifiers with verified sentiment heads | No additional training. Use each system's documented pipeline. |
| [B](../stages/07-controlled-adaptation.md) | Pretrained encoders adapted to the same task, plus classical references | Same eligible training examples, development split, and comparable tuning budgets |
| [C](../stages/08-extensions.md) | Frozen encoders and embedding models | Same classifier family, fixed extraction rules, and shared supervised splits |

Nuansa can appear beside Track B as a practical reference. Its supervised history rules out an equal-training-data claim. Track B compares entire model packages, including tokenizers, pretraining corpora, architecture, and size.

## Evaluation populations

- Use [public datasets](../stages/04-public-datasets.md) for continuity. Distinguish exposure to a source from verified overlap with specific test items.
- Use [independently sampled and reannotated natural comments](../stages/05-natural-acquisition.md) for the primary comparison. Report the sampling design, label counts, exclusions, and number of independent groups.
- Use [matched constructed families](../stages/05-diagnostic-construction.md) for C2 and C3. Report genuine praise controls separately. Diagnostic failure rates do not estimate how common a phenomenon is in production.
- Group source texts, translations, and derived variants across split boundaries. Preserve thread IDs for resampling. Keep held-out examples out of training, development, and preprocessing design.

## Metrics and denominators

| Population | Measures |
| --- | --- |
| Full three-class set | Macro-F1 across the three fixed classes, accuracy, confusion matrix, and per-class precision, recall, F1, and support |
| Negative examples | Negative recall: gold negative examples predicted negative divided by all gold negative examples |
| Non-negative examples | Negative false-positive rate: gold neutral or positive examples predicted negative divided by all gold neutral or positive examples |
| Regional languages | Per-language scores and a declared equal-weight mean over a fixed language list |
| Single-class slices | Class recall or accuracy with counts |
| Validated pairs | Both predictions correct divided by all eligible pairs, plus transformation-specific failures |
| Domain transfer | Absolute performance and change relative to a named reference condition |
| System reliability | Requested, successful, failed, and missing counts by system and slice |

Report undefined denominators as unavailable. A negative prediction is not necessarily a complaint. Do not call the negative false-positive rate a complaint rate without intent labels.

### Binary protocols

Keep unrestricted three-way output and polarity-restricted output in separate columns. In unrestricted evaluation, a neutral prediction misses the binary gold label. Report the neutral prediction rate. In restricted evaluation, choose the higher of the aligned positive and negative scores. Specify which protocol each comparison uses.

### Coverage and context

Every requested example needs an execution status. Investigate missing rows and duplicate keys before scoring. Withhold a complete-coverage ranking when a run is incomplete. Label any common-success subset analysis explicitly and show lost support.

Report the whole eligible population and the shared subset that fits all participating tokenizers without truncation. Report long-input results separately with each model's available context and truncation rate. A shared token limit does not imply equal retained text.

## Planned analysis

The proposed confirmatory family is [C1–C3](hypotheses.md). All other contrasts are descriptive or exploratory unless registered in a separate study before its test outcomes are seen.

- Compute C1 on the eligible natural pilot with equal domain weights. Give each eligible row within a domain equal weight in the pooled confusion matrix. Report actual domain and class counts. If an entire planned domain or gold class is missing, withhold C1. Do not substitute SmSA.
- Use fixed argmax with ties broken by the first eligible label in canonical order. For a supported gold class with no predicted positives for that class, F1 is zero. If a gold class is absent, report supported class metrics, not the primary macro-F1. In binary tasks, unrestricted output is the reference and polarity-restricted output is secondary.
- For C2 and C3, require complete validated families and every planned model and seed. Missing components block the affected confirmatory contrast. Report descriptive coverage rather than shrinking the roster after seeing results.
- Use 10,000 paired group bootstrap draws with seed `20261215`. Sample source groups or threads within sampling strata for C1. Keep connected groups intact across domains if necessary and reapply domain weights. For C2 and C3 draw whole scenarios. Use the same draw for all systems and seeds. Report invalid draws and withhold inference if the estimand lacks support.
- Report two-sided 95% percentile intervals for each difference, conditional on the fitted models. For formal claims, use Holm correction at family level 0.05 on two-sided centered bootstrap p-values: `(1 + count(abs(draw − observed) >= abs(observed))) / (1 + valid_draws)`. Keep the family size at three, assigning unavailable tests p = 1 for adjustment only. Report training-seed variation separately.
- Candidate practical margins are 0.02 macro-F1 for C1 and 0.05 recall difference for C2 and C3 on a 0–1 scale. These are design proposals, not measured noise. Justify the margins and derive minimum class and group support using [pre-annotation precision simulations](../stages/05-quality-statistics.md#plan-sample-size) with explicit assumptions or disjoint feasibility evidence. The guide trial informs review burden, not natural prevalence or model errors. Treat effects below measured noise as indistinguishable. A non-significant result alone does not establish equivalence.

## Decisions due before execution

| Deadline | Owner | Evidence needed |
| --- | --- | --- |
| Before remote smoke inference (Stage 3) | Researcher | [Verify the two 12 GB devices](feasibility.md#compute), remote workflow, compute allowance, loading checks, and exact processor revisions |
| Before final split preparation (Stage 4) | Dataset maintainer | Source permissions, linkage policy, exposure matrix, authorized fingerprints, and any unresolved transfers |
| Before natural acquisition or independent review (Stage 5) | Annotation lead | Written permission for each source before access. [Independent reviewers and adjudication](feasibility.md#fieldwork) for each included language before annotation. |
| After the trial, before benchmark annotation | Annotation lead and researcher | [F2–F4](../stages/05-independent-benchmark.md#freeze-sequence): guide, languages, staffing, sampling weights, practical margins, minimum support, allocation, validation assignments and private inventory |
| Before benchmark predictions | Dataset maintainer and annotation lead | F5: verified membership, group isolation, final labels, exclusions, diagnostic validation and achieved support |
| After development pilots, before either track's test scores (Stages 6–7) | Researcher | Final training grid, resource cap, fixed checkpoints, comparison list, scripts, immutable protocol revision, and signed-off deviations |

## Freeze checklist

- [x] Name the primary model contrasts, slices, and outcome measures. Specify which analyses are exploratory.
- [ ] Choose meaningful effect sizes, confidence level, resampling count and seed, comparison families, and minimum slice support.
- [ ] Fix sampling weights, language list, eligibility, exclusions, tie rules, absent-class handling, and missing-prediction policy.
- [ ] Freeze split fingerprints, related-example links, deduplication rules, and the training-provenance matrix.
- [ ] Pin models, tokenizers, preprocessing, code, dependencies, training search, selection rules, and seeds.
- [ ] Record the revision and date before the corresponding experiments. Record amendments and the evidence already seen in the [decision log](../../research/decisions.md).
