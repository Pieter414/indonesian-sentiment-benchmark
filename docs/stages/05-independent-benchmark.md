# Stage 5: Construct the independent benchmark

[Previous: public datasets](04-public-datasets.md) · [Roadmap](../roadmap.md) · [Next: released systems](06-released-systems.md)

**Methodology recorded · 2026-12-16 · [D15](../../research/decisions.md#2026-12-16--d15--stage-5-methodology).** [F1](#freeze-sequence) covers the design. The final guide, source approvals, sample sizes and benchmark inventory remain open.

**Independent guide trial in progress.** [Annotation Protocol v0.1](#annotation-protocol-v01) is provisional. The [Indonesian reviewer guide](05-annotation-id.md) is the handout. Keep the [F2 checklist and ambiguity review](05-f2-review.md) with the coordinator. Wait for both final submissions before [analyzing agreement and adjudicating](../../scripts/README.md#stage-5-guide-trial-analysis).

## Priorities after the public comparisons

**Coordinator guidance, 2026-12-20.** The [joint review](09-publication.md#what-the-public-results-support) informs work order and quality checks. [C1–C3](../research/hypotheses.md) remain the sole proposed confirmatory family. Keep public findings and construction notes out of reviewer packets.

1. **Finish the guide trial (F2).** The [last recorded status](../../research/experiment_log.md#p05a--annotation-guide-trial--planned-2026-12-16) has B's final export and awaits A's. Keep the provisional AI-assisted snapshot sealed through human adjudication. Once both human exports pass validation, report the four-by-four table and agreement on all 60 pairs before adjudication. Inspect evidence for neutral requests, factual reports, implicit complaints and missing context, including agreement based on unsupported assumptions. Record the guide decision and retest material changes on fresh items. Exclude every trial family.
2. **Resolve C1 eligibility in parallel.** No independent natural source has cleared the [source screen](05-source-eligibility.md). Start with the [buyer-interaction documentation request](05-source-eligibility.md#documentation-request-for-the-depositor). Verify that verbatim buyer messages, roles and conversation keys survive. Require authorization before access and check independence against all four frozen public sources. Preserve random sampling within all five domains, including factual statements and questions. Never enrich the primary sample by punctuation, polarity or prediction. Withhold C1 if any domain, class or required support is missing.
3. **Protect complete C2 and C3 families.** Budget both validation passes and genuine praise controls before optional reviews. The [writing rehearsal](../../research/experiment_log.md#p05d--matched-diagnostic-rehearsal--2026-12-19) used `?` only for implicit complaints. Informal challenge texts also shortened more consistently than explicit complaints. Before prediction, check whether punctuation or length gives away the condition across registers. Record residual differences without imposing a punctuation quota. Require the same six validated cells for both interactions. Independently authorized diagnostics may proceed while C1 is pending.

At F3, confirm main-round reviewer and adjudicator hours. Use [precision simulations](05-quality-statistics.md#plan-sample-size) and expected losses to choose feasible counts. Keep the [analysis rules](../research/protocol.md#planned-analysis): equal domain weights for C1, whole scenarios for C2 and C3, and Holm adjustment across all three contrasts. Complete F5 and F6 before either track predicts on the independent benchmark.

The primary endpoint remains three-class macro-F1 on adjudicated natural comments. C1 compares the equal mean of NusaBERT, mmBERT and SEA-LION against IndoBERTweet. C2 and C3 each measure how much more negative recall drops in informal than in formal wording, relative to literal explicit complaints. C2 tests sarcasm and C3 tests implicit dissatisfaction. Keep all seven encoders and all three seeds in both interactions.

If capacity remains, prioritize the separate [question review](04-two-stage.md#optional-independent-review) over new variants or regional expansion. It requires source-specific clearance and independent readers. Preserve the existing trial, sampling rules and matched conditions even if the review cannot proceed.

## Coordinator protocols

| Coordinator protocol | Decision it supports |
| --- | --- |
| [Natural acquisition](05-natural-acquisition.md) | Can we draw an independent sample covering all five C1 domains? |
| [Diagnostic construction](05-diagnostic-construction.md) | Which complete families support C2 and C3, and which controls test genuine praise? |
| [Annotation quality and sample size](05-quality-statistics.md) | Is the guide ready, and which comparisons can the available reviewers support at the required precision? |
| [Offline fieldwork](05-fieldwork.md) | How do we screen, draw, prepare blinded packets and reproduce adjudication and support checks? |

## Annotation Protocol v0.1

Use **evidence-constrained pragmatic interpretation**. Judge the author's overall evaluative attitude from the supplied comment alone. Reviewers and models receive the same text, without parent messages, ratings, source metadata or an inferred target. Preserve wording, punctuation and emoji. A reading may be plausible without being equally well supported.

| Question | Decision |
| --- | --- |
| Does the text clearly favor an approving or disapproving interpretation? | Choose `positive` or `negative`. For an implicit judgment, require verbatim evidence and a short explanation connecting it to the author's stance. |
| Does the text primarily report, describe or request information without evaluation? | Choose `neutral`, even if the situation could be undesirable. |
| Are competing readings comparably plausible, or does the decision require missing context or a target? | Choose `indeterminate` and record the reason. Never infer a default target or use neutral for unresolved mixed sentiment. |

Keep the original response, explicitness, quoted spans, rationale and flags together under an opaque item ID and reviewer code. Explicitness applies only to positive or negative decisions. Record multiple flags when relevant. A missing response is incomplete, not `indeterminate`. Only adjudicated determinate labels may enter the three-class task. Preserve unresolved cases with their exclusion reasons, without mapping them to neutral. Explicitness is a separate judgment from sarcasm, register and the intended diagnostic condition.

### Independent guide trial

This trial tests whether reviewers can apply the guide consistently. It is separate from the [benchmark pilot](#pilot-sampling-plan). Use 60 newly written Indonesian comments. Keep the following design information with the coordinator:

| Primary construction category | Planned comments |
| --- | ---: |
| Explicit evaluations | 8 |
| Factual reports | 6 |
| Information requests | 6 |
| Implicit dissatisfaction | 8 |
| Sarcasm | 8 |
| Negation | 6 |
| Mixed evaluations | 6 |
| Reported opinions | 6 |
| Context-dependent expressions | 6 |

Count each comment once by construction category. These are sampling targets, not required answers. Include fresh examples of surprise without complaint and complaints without a conventional marker. Keep conceptually related variants in one scenario family. Exclude discussion examples, guide illustrations and close rewrites from the trial. Exclude all trial families from the final benchmark.

1. Confirm two independent Indonesian-speaking reviewers and a separate adjudicator. Check laboratory requirements before recruitment. Record the guide revision, private inventory fingerprint, scenario IDs and presentation orders before annotation.
2. Give each reviewer only the [handout](05-annotation-id.md) and the same 60 comments in independently shuffled orders. Use opaque IDs, separate related items and record the shuffle seeds. Hide construction categories, hypotheses, author notes, model outputs and peer responses. Record active time per reviewer.
3. Preserve both original submissions. Check that each reviewer answered every ID exactly once, implicit quotes occur in the text, and required reasons are present. Resolve incomplete submissions before comparing answers. Never fill gaps by inference.
4. Before adjudication, report a four-by-four response table, raw agreement and unweighted Cohen's kappa across **all 60 paired decisions**, including `indeterminate`. Report kappa as undefined if expected agreement is one. Separately count indeterminate decisions by reviewer, neutral–negative disagreements, and agreements on explicitness where both chose a polarity. Show denominators. Inspect quoted cues even when labels agree.
5. Have the adjudicator review disagreements against the supplied text and record a separate decision, evidence and reason. Preserve unresolved cases. Summarize disagreements by construction category, time burden and guide revisions. Do not treat the constructed mix as a prevalence estimate or evidence of a C3 model effect.

Review systematic disagreements before freezing the guide. If the rule changes materially, test the revision on fresh items. [Researcher predictions](../../research/experiment_log.md#p05a--annotation-guide-trial--planned-2026-12-16) stay out of the reviewer packet.

## Pilot sampling plan

| Collection | Selection unit | Analysis unit |
| --- | --- | --- |
| Natural comments for C1 | Random comment within a declared domain | Connected source group or thread, with equal domain weights |
| Matched negatives for C2 and C3 | One scenario in two registers and three conditions | Complete independent six-text family |
| Genuine praise controls | Validated positive text in either register | Separate control results by register, preserving source groups |

The earlier 1,580-text illustration is not a quota. Choose submitted counts from [precision and capacity](05-quality-statistics.md#choose-a-feasible-design). Count retained texts and independent groups separately. Keep other single cases and pairs exploratory.

## Annotation workflow

1. Use the [provisional guide](05-annotation-id.md) for the [independent trial](#independent-guide-trial).
2. Apply the [guide review criteria](05-quality-statistics.md#decide-whether-the-guide-is-ready). Freeze the reviewed guide and complete F3 and F4 before benchmark annotation.
3. Assign each item independently to two annotators who understand its languages. Hide model predictions and the other annotator's label.
4. Record [agreement and evidence quality](05-quality-statistics.md#review-independent-annotations) before adjudication. Preserve all initial decisions, including agreed indeterminate responses.
5. Adjudicate disagreements. Record the final label, eligibility, flags, exclusion reasons, and adjudication rate.
6. Complete [independent construction checks](05-diagnostic-construction.md#validate-in-two-passes) for diagnostics. Recheck related groups and reconcile exclusions before the private gold freeze.

Keep `mixed`, `ambiguous`, `context_required`, and `target_required` flags. Only clearly adjudicated sentence-level examples enter the primary task. Report excluded counts by reason. A mixed opinion is not automatically neutral. Multiple-target examples and aspect-based tasks such as CASA and HoASA require a separate protocol.

## Exclusion record

Record the stage, opaque ID, connected group, disposition, primary reason, additional flags, reviewer code and revision privately. Use the first decisive reason in processing order. If several apply at the same step, use the first applicable code below. Preserve flags without counting an exclusion twice.

| Code | When to exclude |
| --- | --- |
| `permission` | Authorization is absent, withdrawn or does not cover the intended use. Stop at source level if access is unauthorized. |
| `provenance` | Origin or sampling eligibility cannot be verified. |
| `privacy` | The comment cannot be safely de-identified while preserving its meaning. |
| `trial_related` | A guide, discussion, trial or feasibility example or its relative would enter the test. |
| `overlap` | A prohibited or unresolved source link affects the connected group. |
| `task_mismatch` | The material falls outside the declared sampling frame or sentence-level task. |
| `language_support` | Qualified independent review and adjudication are unavailable for the language used. |
| `context_required` | The final decision requires missing context. |
| `target_required` | The final decision depends on specifying a target. |
| `indeterminate` | Other competing readings remain unresolved after review. |
| `invalid_manipulation` | A diagnostic fails its intended construction or control check. |
| `incomplete_family` | A required cell is missing or excluded. Record the failed item's reason separately. |

Keep source decisions, item losses and family losses in separate totals. Reconcile each reviewed ID to one retained or excluded disposition before F5. Incomplete responses block review. They are not labels. Never exclude an item on the basis of a prediction.

## Freeze sequence

| Freeze | Required record | Status |
| --- | --- | --- |
| F1 · Methodology | [D15](../../research/decisions.md#2026-12-16--d15--stage-5-methodology), acquisition, construction, review, sizing and exclusion rules | Specified before trial analysis |
| F2 · Annotation protocol | Both trial submissions, pre-adjudication report, adjudication, guide decision, necessary retest, frozen guide and qualified reviewers by language | Await trial review and staffing |
| F3 · Sampling design | Authorized frames, support and precision requirements, allocation, capacity, seeds, reserve order rule, stopping limits and simulation record | Await feasibility |
| F4 · Inventory | Selected texts, controls, opaque IDs, source and family links, reserve use, packet orders and private fingerprints | Before benchmark annotation |
| F5 · Gold benchmark | Original judgments, adjudications, validation, exclusions, support report, overlap checks and verified private fingerprints | Before any benchmark prediction |
| F6 · Confirmatory evaluation | [Experimental protocol](../research/protocol.md#freeze-checklist), model revisions, training settings, seeds, comparisons and scoring rules for both tracks | Stages 6–7, before test results |

Record the date, responsible role, exact revision and predecessor for each freeze. Track readiness by collection. If a natural source is missing, C1 stays pending. Independently authorized diagnostics can proceed through their own checks without supplying evidence for C1. The four-source Stage 4 requirement still applies to controlled training.

Keep private inputs, gold, identifying links and responses out of Git. Keep gold separate from model inputs. Share only permitted documentation and aggregates. On the authorized server, reproduce the selected IDs, group membership and fingerprints from the frozen inputs and decisions. Stop on any discrepancy.

For an amendment, record the reason, evidence already seen and affected comparisons in the [decision log](../../research/decisions.md). Respect withdrawals and retention limits. Version the changed record and recheck dependent freezes. A change informed by test outcomes requires fresh independent confirmation.

## Diagnostic case inventory

These illustrations and the pairs below are outside the test inventory. Use the [matched design](05-diagnostic-construction.md) for C2 and C3. Defer other transformations until primary coverage is feasible.

| Phenomenon | Example or construction | What to inspect |
| --- | --- | --- |
| Neutral buyer question | Kak, ukuran 42 masih tersedia? | False negative-sentiment predictions on neutral questions |
| Polite complaint | Mohon maaf, sudah seminggu pesanan saya belum diproses. | Negative recall despite polite wording |
| Implicit dissatisfaction | Baru dipakai sekali, sekarang sudah tidak menyala. | Negative outcomes without sentiment adjectives |
| Sarcasm versus literal praise | Awet banget, sehari sudah rusak. | Ironic praise compared with genuine praise |
| Negation and scope | Mengecewakan. / Tidak mengecewakan. | Whether the validated change has the intended direction |
| Contrast and mixed sentiment | Bahannya nyaman, tetapi jahitannya mudah lepas. | Conflicting evaluations and eligibility |
| Slang and abbreviations | gk nyesel, bgs bgt | Stability under informal spelling |
| Typos and elongation | Human-validated spelling variants | Meaning-preserving changes |
| Emoji-dependent meaning | Add informative or conflicting emoji | Reliance on non-word cues |
| Indonesian and English | Packaging-nya nice, tapi produknya disappointing. | Mixed-language cues and contrast |
| Indonesian and regional languages | Speaker-validated Javanese and Sundanese mixtures | Natural code mixing versus parallel translation |
| Reported opinions | Katanya gampang rusak, ternyata punya saya awet. | Author stance versus quotation |
| Context-dependent replies | Cepat banget, with different parent messages | Whether the permitted input supports a label |
| Long comments | Move sentiment evidence near the end | Truncation and discourse effects |

## Pair construction

| Original | Candidate transformation | Intended relation |
| --- | --- | --- |
| Produknya bagus sekali. | Produknya bgs bgt. | Preserve positive |
| Saya suka produknya. | I really like produk ini. | Preserve positive across languages |
| Barangnya mengecewakan. | Barangnya tidak mengecewakan. | Change sentiment if adjudicators agree |
| Barangnya sudah sampai. | Barangnya belum sampai setelah dua minggu. | Move toward negative |

Validate both labels, naturalness, and the intended relation independently. Keep both members in one source group. Report both-correct accuracy alongside consistency or direction of change. A stable wrong answer fails the both-correct measure.

## Completion checklist

- [x] F1 methodology specified independently of annotation answers.
- [ ] F2 trial reviewed, guide frozen and benchmark reviewers confirmed.
- [ ] F3 permissions, de-identification, precision, staffing and sampling decisions recorded.
- [ ] F4 inventory verified, with trial families excluded and connected groups isolated.
- [ ] F5 independent annotations, agreement, adjudication, exclusions and validated families reconciled. Private freeze verified against the Stage 4 reference and supervision IDs.
- [ ] Reserve a fresh holdout for any hypotheses prompted by pilot results.
