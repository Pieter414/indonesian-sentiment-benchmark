# Indonesian Sentiment Benchmark documentation

**Working title:** A Unified Evaluation Framework for Indonesian Sentiment Analysis: Cross-Domain Generalization, Linguistic Robustness, and Pragmatic Challenges

The benchmark asks whether the model you would choose on a familiar dataset is still the model you would choose on independent Indonesian comments. Nuansa is one of the released systems under study.

**[Stage 4 in progress](stages/04-public-datasets.md).** [Three-source preparation passed](../research/experiment_log.md#p04f--prep01-verified--2026-12-16) for SmSA, NusaX and PRDECT-ID. IndoLEM fold 0 is staged. [Set up the private records](../scripts/README.md#set-up-the-private-records), verify the fold hashes and compare the four-source audit with `prep01` before freezing. Review any unresolved permissions on 2026-12-23. The [audit dashboard](stages/04-audit.html) opens with synthetic counts. [Release 0 closed on 2026-12-16](../research/experiment_log.md#release-0-closeout).

**[Stage 5 guide trial in progress](stages/05-independent-benchmark.md#independent-guide-trial).** The coordinator protocols cover [natural acquisition](stages/05-natural-acquisition.md), [matched diagnostics](stages/05-diagnostic-construction.md) and [quality and sample size](stages/05-quality-statistics.md). The final guide and allocation await trial review and feasibility evidence.

## Research design

| Read this page | To answer |
| --- | --- |
| [Research questions](research/questions.md) | What would the benchmark contribute? |
| [Hypotheses and predictions](research/hypotheses.md) | What evidence would challenge our expectations? |
| [Evaluation protocol](research/protocol.md) | What comparisons are valid, and which decisions remain open? |
| [Feasibility review](research/feasibility.md) | What could we verify, and what would block each study? |
| [Literature survey](research/literature/survey.md) | Which sources inform the design? |
| [Prior-work comparison](research/literature/comparison.md) | What still needs a novelty check? |

## Implementation plan

The [roadmap](roadmap.md) covers dependencies, timing, scope cuts, and release criteria. Each stage below has its own checklist.

| Release | Stage | Main output |
| --- | --- | --- |
| 0 | [1. Research protocol](stages/01-protocol.md) | Complete: research design, evidence review, and resource assessment |
| 0 | [2. Evaluation harness](stages/02-harness.md) | Complete: CLI, validated manifests, prediction cache, and offline replay |
| 0 | [3. Correctness checks](stages/03-correctness.md) | Complete: human review, three-classifier smoke runs and offline replay |
| 1 | [4. Public datasets](stages/04-public-datasets.md) | [Split dashboard](stages/04-audit.html), [blinded validation](../scripts/README.md#validate-automatic-nusax-links) and [NusaX source reviewer](stages/04-linkage.html) |
| 1 | [5. Independent benchmark](stages/05-independent-benchmark.md) | [Provisional annotation protocol](stages/05-independent-benchmark.md#annotation-protocol-v01) and [Indonesian reviewer guide](stages/05-annotation-id.md) |
| 1 | [6. Released systems](stages/06-released-systems.md) | Track A comparison |
| 1 | [7. Controlled adaptation](stages/07-controlled-adaptation.md) | Track B comparison |
| 2 | [8. Extended experiments](stages/08-extensions.md) | Transfer, robustness, and efficiency studies |
| 2 | [9. Analysis and publication](stages/09-publication.md) | Statistical analysis, reproducibility package, and paper |

## Research records

Use the [decision log](../research/decisions.md) for protocol changes and the [experiment log](../research/experiment_log.md) for predictions, evidence, and conclusions. The [project README](../README.md) links to the code and artifact directories.
