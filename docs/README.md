# Indonesian Sentiment Benchmark documentation

**Working title:** A Unified Evaluation Framework for Indonesian Sentiment Analysis: Cross-Domain Generalization, Linguistic Robustness, and Pragmatic Challenges

The benchmark asks whether the model you would choose on a familiar dataset is still the model you would choose on independent Indonesian comments. Nuansa is one of the released systems under study.

**Stage 1 complete · v0.2.** [Open the visualizer](stages/01-progress.html) locally or [read the stage record](stages/01-protocol.md). The next milestone is [Stage 2: offline scoring with synthetic examples](stages/02-harness.md). The [execution checklist](research/protocol.md#decisions-due-before-execution) lists what each later stage needs.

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
| 0 | [2. Evaluation harness](stages/02-harness.md) | Input contracts, adapters, and offline scoring |
| 0 | [3. Correctness checks](stages/03-correctness.md) | Reproducible smoke report |
| 1 | [4. Public datasets](stages/04-public-datasets.md) | Overlap audit and split manifests |
| 1 | [5. Independent benchmark](stages/05-independent-benchmark.md) | Adjudicated comments and diagnostic pairs |
| 1 | [6. Released systems](stages/06-released-systems.md) | Track A comparison |
| 1 | [7. Controlled adaptation](stages/07-controlled-adaptation.md) | Track B comparison |
| 2 | [8. Extended experiments](stages/08-extensions.md) | Transfer, robustness, and efficiency studies |
| 2 | [9. Analysis and publication](stages/09-publication.md) | Statistical analysis, reproducibility package, and paper |

## Research records

Use the [decision log](../research/decisions.md) for protocol changes and the [experiment log](../research/experiment_log.md) for predictions, evidence, and conclusions. The [project README](../README.md) links to the code and artifact directories.
