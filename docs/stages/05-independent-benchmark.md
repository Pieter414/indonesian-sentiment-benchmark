# Stage 5: Construct the independent benchmark

[Previous: public datasets](04-public-datasets.md) · [Roadmap](../roadmap.md) · [Next: released systems](06-released-systems.md)

Build three collections with distinct purposes. Natural comments estimate performance under a declared sampling design. Constructed examples and pairs test specific behaviours.

**Independent guide trial in progress.** [Annotation Protocol v0.1](#annotation-protocol-v01) is provisional. The [Indonesian reviewer guide](05-annotation-id.md) is the handout. Wait for both final submissions before [analyzing agreement and adjudicating](../../scripts/README.md#stage-5-guide-trial-analysis).

**Public datasets first.** Use the [public reference benchmark](04-public-datasets.md) before curating new natural comments. Public scores remain separate from the independent benchmark. SmSA is a supervision source, not an independent C1 test. Keep C1 pending until an eligible natural sample exists under the [evaluation protocol](../research/protocol.md#planned-analysis).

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

| Collection | Proposed size | Sampling unit |
| --- | ---: | --- |
| Natural comments | 1,000 | Comment, with thread and source links |
| Single diagnostics | 280 | Human-validated case |
| Paired diagnostics | 150 pairs | Original and validated transformation |

The proposed natural pilot allocates 200 comments each to product reviews, buyer interactions, delivery and customer service, app and service reviews, and general social media. Assign each sampled comment one primary stratum and separate multi-label tags. This allocation estimates performance on a balanced domain mixture, not platform prevalence.

For [C2 and C3](../research/hypotheses.md), plan in complete scenario families rather than isolated pairs. Every family has two registers and three conditions. Reconcile the illustrative item counts with trial-based precision before freezing the inventory. Keep related versions in the same split and bootstrap group.

Sample before seeing any model predictions. Record the collection period, platform, domain, product category, language mixture, permission basis, and redistribution limits. Remove unnecessary identifiers. Keep sensitive text and test labels in private storage.

Plan final sample size from independent groups, class support, and the precision needed for the primary contrasts. The pilot targets alone offer no power guarantee.

## Annotation workflow

1. Use the [provisional guide](05-annotation-id.md) for the [independent trial](#independent-guide-trial).
2. Review disagreements, revise the guide, then freeze it before the benchmark round.
3. Assign each item independently to two annotators who understand its languages. Hide model predictions and the other annotator's label.
4. Measure raw agreement and Cohen's kappa or a justified alternative before adjudication. Report disagreements by label, language, and domain.
5. Adjudicate disagreements. Record the final label, eligibility, flags, exclusion reasons, and adjudication rate.
6. Audit related examples using the [source-group procedure](04-public-datasets.md). Freeze the inputs, gold annotations, and fingerprint privately.

Keep `mixed`, `ambiguous`, `context_required`, and `target_required` flags. Only clearly adjudicated sentence-level examples enter the primary task. Report excluded counts by reason. A mixed opinion is not automatically neutral. Multiple-target examples and aspect-based tasks such as CASA and HoASA require a separate protocol.

## Diagnostic case inventory

Examples below illustrate test construction. They are neither gold labels nor observations of model failures.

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

- [ ] Sampling, permissions, and de-identification documented.
- [ ] Trial items excluded from the test suite. Annotation guide frozen.
- [ ] Two independent annotations, agreement report, adjudication, and exclusion counts available.
- [ ] Paired relationships and source groups validated.
- [ ] Private pilot frozen before model comparisons.
- [ ] Reserve a fresh holdout for any hypotheses prompted by pilot results.
