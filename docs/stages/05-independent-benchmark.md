# Stage 5: Construct the independent benchmark

[Previous: public datasets](04-public-datasets.md) · [Roadmap](../roadmap.md) · [Next: released systems](06-released-systems.md)

Build three collections with distinct purposes. Natural comments estimate performance under a declared sampling design. Constructed examples and pairs test specific behaviours.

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

1. Draft a guide for author sentiment. Specify what text annotators and models may see. Define the difference between neutral and indeterminate cases.
2. Run a separate annotation trial. Review disagreements, revise the guide, then freeze it before the benchmark round.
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
