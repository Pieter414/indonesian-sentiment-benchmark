# Stage 9: Analyze results and prepare publication

[Previous: extensions](08-extensions.md) · [Roadmap](../roadmap.md) · [Documentation index](../README.md)

Use the [frozen protocol](../research/protocol.md) to decide which claims the evidence supports. Report uncertainty for model differences directly.

## Early findings blog

**Ready for author review · 26 December 2026.** [D25](../../research/decisions.md#2026-12-26--d25--early-findings-for-the-blog)
prioritizes [What happens when a sentiment model can’t say “neutral”?](../../research/public_blog.md).
Open the [standalone HTML](../../research/public_blog.html) locally for the chart and expandable methods.
The [PNG](../../research/figures/neutral-choice.png) and [PDF](../../research/figures/neutral-choice.pdf)
show the same mean scores. The example sentence and its scores are invented.

| Claim | Evidence and limits |
| --- | --- |
| The two models changed order in every run on IndoLEM fold 0. | [Official seed gaps](../../research/track_b_public_v1_tables.md#exploratory-binary-gaps-indobertweet-minus-nusabert). The pair was selected after viewing ranks. Each interval covers one rule. |
| IndoBERTweet said neutral more often, and more of its second choices matched binary labels. | [Neutral decisions](../../research/track_b_public_v1_tables.md#binary-label-space) pool three fits. Each model selected its own subset. No claim about human intent follows. |
| The product reviews give no clear winner. | On full-corpus PRDECT-ID both gaps were smaller than the paired seed SD, even where the group interval excluded zero. |
| An apparent reversal can be noise. | [Nuansa ensemble minus Large](../../research/track_a_v1_tables.md#ensemble-gaps) includes zero under forced choice. This earlier comparison informed Track B and used the same IndoLEM sentences. |

The [offline build](../../scripts/README.md#early-findings-blog) checks the post against both aggregate reports.
The [technical account](../../research/public_sensitivity.md#reproducibility-and-disclosure) records the original scripts, configurations, seeds and revisions.
[Restricting answers has precedent](../research/literature/comparison.md). The contribution is the observed effect on model choice and a practical way to report both scores alongside the neutral rate.

**Before posting:** Review the claims, credits and [permitted aggregate disclosures](04-public-datasets.md#research-use-evidence).
If targeting a venue, check its prepublication policy. Only the post and approved chart are intended for the blog.
No publication or broader repository release has been approved.

## Public paper readiness

**26 December 2026.** The [working manuscript](../../research/public_sensitivity.md) can stand alone as an exploratory analysis of scoring sensitivity. The paper and post use the existing public aggregates. Neither depends on IGAR or new annotation.

| Review question | Decision |
| --- | --- |
| What can we report now? | Show the observed IndoLEM ordering under both rules, the PRDECT-ID counterexample and the inconclusive forced Track A gap. Include each paired interval and distinguish seed variation. |
| What claim would exceed the evidence? | The selected pair cannot support a general winner or a formal test of the change across rules. Keep the original unrestricted result first. Omit claims about human intent, unseen comments and confirmation of C1–C3. |
| What remains before submission? | Verify the full text of the [neutral-class precedent](https://doi.org/10.1109/ICIC60109.2023.10381911) and complete the [literature comparison](../research/literature/comparison.md). The abstract discusses handling neutral examples. Our question concerns decoding fixed predictions. A priority claim remains unsupported. |
| What remains before public release of the manuscript? | Review claims, attribution and permitted aggregates. Replace repository-relative manuscript links with public links to the reviewed revision. The blog already uses public references. |

The broader manuscript outline and Release 2 checklist below still depend on independent evidence. No new inference or human review is part of this draft.

## What the public results support

**Proposed paper question, 2026-12-20:** When does the treatment of neutral predictions change which Indonesian sentiment model a benchmark favors?

On IndoLEM fold 0, the gold labels allow only positive or negative. The primary rule counts neutral predictions as errors. The sensitivity analysis chooses the higher polarity score. Replaying the same probabilities on the same comments isolates the effect of the decision rule on model choice.

The table shows **first model minus second model** in macro-F1 on the official split. Brackets give descriptive 95% paired group intervals. Each row compares systems within one track.

| Evidence | Unrestricted | Polarity only | Interpretation |
| --- | ---: | ---: | --- |
| [Track A: Nuansa ensemble minus Nuansa Large](../../research/track_a_v1_tables.md#ensemble-gaps) | −0.0245 [−0.0424, −0.0066] | +0.0020 [−0.0108, +0.0153] | Large led under the primary rule. The apparent ensemble lead under forced polarity is noise. |
| [Track B: IndoBERTweet minus NusaBERT](../../research/track_b_public_v1_tables.md#exploratory-binary-gaps-indobertweet-minus-nusabert) | −0.0231 [−0.0440, −0.0027] | +0.0501 [+0.0316, +0.0693] | The order reversed for every seed in both overlapping protocols. The paired seed SD was 0.0026 and 0.0389, respectively. |

The most informative difference is **what happens to neutral decisions**. On official IndoLEM, [IndoBERTweet returned neutral](../../research/track_b_public_v1_tables.md#binary-label-space) more often than NusaBERT (36.56% versus 31.06%). When forced, it matched binary gold more often among those decisions (75.47% versus 67.83%). Each model chose its own subset. These rates explain the score changes without telling us which neutral readings a human would endorse.

### What questions can tell us

On IndoLEM, the model gap differed between comments with and without `?`. For [Nuansa Large minus Indonesian RoBERTa](../../research/experiment_log.md#public-track-a-v1--2026-12-20), the marked-minus-unmarked gap was −0.1118 under unrestricted scoring and −0.0360 under forced polarity. For [IndoBERTweet minus NusaBERT](../../research/track_b_public_v1_tables.md#exploratory-binary-gaps-indobertweet-minus-nusabert), it was −0.0719 and −0.0039. In both comparisons the forced contrast was within sampling noise. These are different pairs on shared comments.

The [Track B counterexamples](../../research/track_b_public_v1_tables.md#indonesian-surface-cues) narrow the claim. Neutral predictions were more common with `?` on IndoLEM and less common with `?` on PRDECT-ID. Indonesian question words also showed the opposite pattern to punctuation on IndoLEM. The gold class mix differed across subsets. PRDECT-ID showed no comparable reversal for the same encoder pair.

An [authorized, blinded review](04-two-stage.md#optional-independent-review) could distinguish three explanations. When a model predicts neutral, a reader who finds a neutral request supports a mismatch with the binary task. A reader who identifies a negative complaint points to missed sentiment. A reader who needs more context leaves the case unresolved. Judge sentiment and communicative function independently: a genuine question can also express dissatisfaction.

Sample marked and unmarked groups without using predictions. Keep original and reviewed labels separate. Compare on identical eligible rows and report unresolved cases. The existing review covers Nuansa Base, Cardiff and mdhugol. Examining the highlighted pairs would require a separate plan. Reviewing public examples cannot supply independent C1 evidence.

### Limits on the paper claim

- Track A describes released systems with different exposure histories. Nuansa reports exposure to all four source families. Track B holds SmSA supervision fixed across encoder packages. Keep the score tables separate. The two tracks share evaluation items, and Track A results informed the Track B plan.
- The encoder pair was selected after inspecting ranks. The intervals above estimate each gap separately. To quantify the change directly, calculate `gap(polarity only) − gap(unrestricted)` within each shared group draw, then summarize the distribution. Keep all seeds paired. Any such public analysis remains exploratory. Confirmation requires a fresh, compatible holdout and a separate prespecified comparison.
- [Other Track B leads](../../research/track_b_public_v1_tables.md#observed-first-and-second-encoders) were within sampling or seed noise. Keep RQ3's [language comparisons](../../research/track_b_public_v1_tables.md#nusax-macro-f1) descriptive. Controlled NusaX has only 33 groups, including three positive groups. Translated examples cannot establish natural code-mixing performance.

The [prior-work review](../research/literature/comparison.md) documents precedents for benchmark aggregation and domain transfer. The strongest potential contribution combines a reproducible account of **when model choice changes** with [independent evidence](05-independent-benchmark.md#priorities-after-the-public-comparisons) about the sentiment judgments models miss. A priority claim would require a targeted literature check. If independent evidence remains unavailable, limit the paper to public evaluation sensitivity.

## Statistical analysis

| Question | Analysis |
| --- | --- |
| Does one model outperform another? | Paired bootstrap of metric differences on identical examples, resampling independent groups |
| Does a model advantage change across domains? | Bootstrap the difference between the two domain-specific model gaps |
| Are rankings stable? | Within-track rank correlation and bootstrap ranking uncertainty for a fixed roster |
| Are paired transformations handled correctly? | Both-correct accuracy and error transitions, resampling complete pairs or larger source groups |
| How sensitive is training to initialization? | Individual seed scores, mean, and standard deviation |
| How many contrasts support formal claims? | Predefined hypothesis families with Holm correction for formal multiple tests |

For each resample, draw entire threads, translation families, or diagnostic groups as appropriate. Use the same draws for both models. Recompute the metric on each draw. For independent domains, resample within each domain. Preserve shared source links across aligned languages.

For models A and B, calculate their gap in each domain as `score(A) - score(B)`. Compare the gaps with `gap(domain 2) - gap(domain 1)`. A change in gap does not itself establish a rank reversal. Check whether the ordering changes and quantify uncertainty in both gaps.

Separate test-sampling uncertainty from training-seed variation. Report effects below measured noise as indistinguishable. Wide intervals leave a question unresolved. Repeated deterministic inference does not estimate training variability.

## Tables and figures

The primary table is a model-by-slice matrix with separate panels for natural comments, public tests, and diagnostics. Include class counts, failures, and exclusions. Link each number to a script, configuration, seed, and artifact version.

| Figure | Evidence to display |
| --- | --- |
| 1 | Benchmark construction, split isolation, and evaluation workflow |
| 2 | Model-by-domain scores, with sample sizes |
| 3 | Changes in rankings and pairwise gaps with uncertainty |
| 4 | Linguistic failure rates by phenomenon and model |
| 5 | Data-efficiency curves with variation across runs |
| 6 | Quality versus latency, with hardware and timing protocol |
| 7 | Paired robustness by transformation |

Generate all figures from saved artifacts. Keep evidence of missing or unsupported comparisons visible.

## Manuscript outline

1. Introduction and contribution.
2. Related work and scope of novelty.
3. Benchmark construction: public sources, independent annotation, diagnostic design, and overlap controls.
4. Methods: released systems, controlled adaptation, metrics, and statistical procedures.
5. Main results by track.
6. Domain and linguistic generalization.
7. Behavioural diagnoses and error analysis.
8. Computational and data efficiency.
9. Limitations, privacy, language coverage, and ethical considerations.
10. Conclusions and unresolved hypotheses.

Consider ACL Findings, EMNLP Findings, LREC, AACL, or SEALP according to the final evidence and venue scope.

## Release 2 checklist

- [ ] Review every primary claim against the preregistered contrasts, uncertainty, and known exposure.
- [ ] Include negative and inconclusive findings, deviations, and limitations.
- [ ] Rebuild the tables and figures from saved predictions in the authorized environment.
- [ ] Prepare versioned code, permitted manifests, annotation guide, overlap report, aggregate results, and private evaluation instructions.
- [ ] Keep test splits, row-level artifacts, identifying information, and checkpoints out of the public release.
- [ ] Verify citations and complete the paper draft.
