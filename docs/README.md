# Indonesian Sentiment Benchmark documentation

**Working title:** A Unified Evaluation Framework for Indonesian Sentiment Analysis: Cross-Domain Generalization, Linguistic Robustness, and Pragmatic Challenges

The benchmark asks whether the model you would choose on a familiar dataset is still the model you would choose on independent Indonesian comments. Nuansa is one of the released systems under study.

For a short briefing, use `/status` in OpenCode or read the [current research checkpoint](../research/current.md). The [handoff guide](harness.md) explains the views and how to check the evidence.

**[Stage 4 complete](stages/04-public-datasets.md).** The [four-source audit](../research/experiment_log.md#p04e--public02-verified--2026-12-16) and [private Track B supervision freeze](../research/experiment_log.md#p04e--stage-4-closeout--2026-12-16) passed. The [audit dashboard](stages/04-audit.html) opens with synthetic counts. [Release 0 closed on 2026-12-16](../research/experiment_log.md#release-0-closeout).

**[Stage 5 · F3 sampling design in progress](stages/05-f3-design.md).** The [guide trial closed on 2026-12-22](../research/experiment_log.md#p05a--f2-closeout--2026-12-22). The researcher approved Indonesian guide v0.1 and confirmed both annotators and adjudication. The [design comparison](stages/05-f3-design.md#what-the-simulations-found) identifies 5,600 submissions as a conditional planning target. Confirm available hours, a separate diagnostic writer, permissions and [precision requirements](stages/05-quality-statistics.md#choose-a-feasible-design) before setting sample sizes.

**[Phase 5B source eligibility matrix](stages/05-source-eligibility.md).** No independent source is approved yet. The [ranked acquisition plan](stages/05-buyer-acquisition.md) covers buyer interactions and customer-service chats. The [Indonesian documentation request](stages/05-source-eligibility.md#documentation-request-for-the-depositor) covers both Zenodo deposits.

**[C2 and C3 writing rehearsal](../research/experiment_log.md#p05d--matched-diagnostic-rehearsal--2026-12-19).** Use the [Indonesian author worksheet](stages/05-diagnostic-author-id.md) for fresh scenarios. Keep it separate from reviewer packets. The rehearsal texts are excluded from evaluation.

**[Reference benchmark v0 complete](../research/experiment_log.md#reference-v0--public-results--2026-12-19).** [Aggregate tables](../research/reference_v0_tables.md) cover the three classifiers, four public sources and both protocols. Pooled rankings were stable across protocols, but the highest macro-F1 changed hands in six NusaX languages. See the [analysis plan](../research/reference_v0.md) and [offline replay](../scripts/README.md#complete-reference-v0).

[Layers A and B](stages/04-public-layers.md) replay reference v0 alongside exploratory text subsets. The automatic analysis needs no new predictions. Optional [Indonesian review](stages/04-layer-review-id.md) requires separate permission and independent judgments.

[Two-stage evaluation](stages/04-two-stage.md) freezes question markers and optional independent readings before comparing scoring rules on saved probabilities. The [automatic replay](../research/experiment_log.md#two-stage-replay--2026-12-20) matched the previous analysis. Independent review still requires permission and reviewers.

**[Public Track A comparison complete](../research/experiment_log.md#public-track-a-v1--2026-12-20).**
The [six-system tables](../research/track_a_v1_tables.md) cover both protocols,
NusaX languages and the IndoLEM question-mark analysis.

**[Track B development pilots complete](../research/experiment_log.md#track-b-development-pilots--results-2026-12-20).**
IndoBERT and ModernBERT passed the one-epoch training, checkpoint and replay
checks on controlled SmSA. [All seven encoders passed synthetic checks](../research/experiment_log.md#track-b-search-readiness--results-2026-12-20).
The [21-trial development search](../research/track_b_search_v1.md) is complete.
All [21 final-seed runs](../research/track_b_final_v1.md) passed validation
replay. Both classical baselines are fitted.

**[Public Track B evaluation complete](../research/experiment_log.md#track-b-public-evaluation--results-2026-12-20).**
The [verified tables](../research/track_b_public_v1_tables.md) cover seven encoders
and two baselines. On IndoLEM, the ordering of NusaBERT and IndoBERTweet
reversed under forced polarity in every seed. The [protocol](../research/track_b_public_v1.md)
keeps unrestricted scoring primary. The independent comparison remains pending.

The [joint interpretation](stages/09-publication.md#what-the-public-results-support)
distinguishes a loss of a clear lead in Track A from a reversal in Track B.
See the [independent benchmark priorities](stages/05-independent-benchmark.md#priorities-after-the-public-comparisons)
for the guide trial, source eligibility and matched scenarios.

The [Stage 5E report](stages/05-precision.html) shows the precision limits of hypothetical independent studies. It contains no model results.

**Developer workflows:** [Stage 4 synthetic adapters](stages/04-extensions.md) · [Stage 5 coordinator instructions](stages/05-fieldwork.md) · [Offline Indonesian sentiment form](stages/05-review-id.html). Use invented inputs until the relevant permissions and freezes are in place.

## Research design

| Read this page | To answer |
| --- | --- |
| [Research questions](research/questions.md) | What would the benchmark contribute? |
| [Hypotheses and predictions](research/hypotheses.md) | What evidence would challenge our expectations? |
| [Evaluation protocol](research/protocol.md) | What comparisons are valid, and which decisions remain open? |
| [Feasibility review](research/feasibility.md) | What could we verify, and what would block each study? |
| [Benchmark expansion plan](research/benchmark-expansion.md) | Which Nuansa results can we reproduce, and which datasets and models should we consider after v0? |
| [Literature survey](research/literature/survey.md) | Which sources inform the design? |
| [Prior-work comparison](research/literature/comparison.md) | What still needs a novelty check? |

## Implementation plan

The [roadmap](roadmap.md) covers dependencies, timing, scope cuts, and release criteria. Each stage below has its own checklist.

| Release | Stage | Main output |
| --- | --- | --- |
| 0 | [1. Research protocol](stages/01-protocol.md) | Complete: research design, evidence review, and resource assessment |
| 0 | [2. Evaluation harness](stages/02-harness.md) | Complete: CLI, validated manifests, prediction cache, and offline replay |
| 0 | [3. Correctness checks](stages/03-correctness.md) | Complete: human review, three-classifier smoke runs and offline replay |
| 1 | [4. Public datasets](stages/04-public-datasets.md) | Complete: verified official and controlled splits, frozen SmSA training and validation IDs |
| 1 | [5. Independent benchmark](stages/05-independent-benchmark.md) | F2 complete: [Indonesian guide v0.1](stages/05-annotation-id.md) approved. F3 sampling design in progress. |
| 1 | [6. Released systems](stages/06-released-systems.md) | Track A comparison |
| 1 | [7. Controlled adaptation](stages/07-controlled-adaptation.md) | Track B comparison |
| 2 | [8. Extended experiments](stages/08-extensions.md) | Transfer, robustness, and efficiency studies |
| 2 | [9. Analysis and publication](stages/09-publication.md) | Statistical analysis, reproducibility package, and paper |

## Research records

Use the [decision log](../research/decisions.md) for protocol changes and the [experiment log](../research/experiment_log.md) for predictions, evidence, and conclusions. The [project README](../README.md) links to the code and artifact directories.
