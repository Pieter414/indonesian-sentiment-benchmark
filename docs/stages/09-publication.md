# Stage 9: Analyze results and prepare publication

[Previous: extensions](08-extensions.md) · [Roadmap](../roadmap.md) · [Documentation index](../README.md)

Use the [frozen protocol](../research/protocol.md) to decide which claims the evidence supports. Report uncertainty for model differences directly.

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
