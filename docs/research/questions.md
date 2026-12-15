# Research questions

[Documentation index](../README.md) · [Hypotheses](hypotheses.md) · [Protocol](protocol.md)

The first deliverable is a common way to evaluate **existing** Indonesian sentiment benchmarks. The scientific question is whether their model rankings survive changes in domain, language, and register. Model improvement follows the evaluation.

## Primary questions

| ID | Question | Evidence |
| --- | --- | --- |
| RQ1 | Which released sentiment systems generalize best to independent Indonesian comments? | Track A macro-F1 on adjudicated natural comments, with paired differences |
| RQ2 | Which pretrained encoder package performs best under controlled adaptation? | Track B with shared training examples, comparable search budgets, and three final seeds |
| RQ3 | How do domain and linguistic shifts change rankings? | Changes in pairwise model gaps across domains, languages, and aligned source groups |
| RQ4 | Which phenomena expose systematic failures? | Per-case recall, accuracy, both-correct pair accuracy, and error analysis |

## Secondary questions

| ID | Question | Evidence |
| --- | --- | --- |
| RQ5 | How sensitive are models to preprocessing and tokenization? | Documented versus raw inputs, token counts, truncation, and emoji slices |
| RQ6 | Does the relative advantage of a model depend on labelled-data availability? | Learning curves on identical nested training subsets |
| RQ7 | What resources does each performance gain cost? | Latency, throughput, peak memory, and training cost on shared hardware |

## Contribution statement

We propose a reusable Indonesian sentiment evaluation framework that preserves each benchmark's task, documents training exposure, and scores saved predictions under explicit comparison rules. We will use it to test whether encoder rankings transfer across sources and whether informal wording magnifies errors on sarcasm and implicit dissatisfaction.

The [comparison matrix](literature/comparison.md) identifies existing work on each component. If independent comments are unavailable, report only source-specific comparisons. RQ1 and real-world generalization remain unanswered. A stable ranking is a valid outcome.
