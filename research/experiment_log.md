# Experiment log

## P01 · Initial expectations · 2026-12-15

Source: the researcher's answers to the first four Stage 1 questions, before this project's model runs. Published Nuansa materials were already known. No benchmark inference, annotation, or training results are recorded here.

| Prompt | Researcher's expectation | What remains uncertain |
| --- | --- | --- |
| Leading pretrained encoders | NusaBERT, mmBERT, and SEA-LION ModernBERT form the expected leading group. | No strict ordering, margins, or reasons supplied. Regional coverage is a proposed explanation, not an attributed belief. |
| Released versus controlled | Tentatively expect Nuansa to outperform, probably by little. The answer qualified this with “unless fine tune”. | Which variant, which fine-tuning condition, and how large a difference count as small are unresolved. Keep this descriptive. |
| Hard cases | Sarcasm, implicit dissatisfaction, and possibly their combination hurt more in informal social conversation than in formal writing. | The combined effect is a separate question. Informal language and social platform can be confounded. |
| Priority | Centralize existing benchmarks first, understand generalization second, then use findings to improve or build a model. | New data collection is supporting evidence, not the main deliverable. |

See the [operational hypotheses](../docs/research/hypotheses.md) for proposed tests. Future clarifications belong in new dated entries. Preserve these initial statements.

## R0 · Harness correctness plan · 2026-12-15

**Status:** proposed remote run, pending human review and server confirmation. This is an engineering check under protocol v0.2. No research ranking is proposed.

- **Question:** Does each pinned classifier produce ID-aligned decisions independent of batching, and can saved artifacts reproduce every report table?
- **Prediction:** Each system returns 98 successful predictions and exactly the two declared errors on the [100 synthetic IDs](../configs/datasets/release0.yaml). Repeated text and shuffled batches should preserve decisions under evaluation mode. Padding-dependent roundoff may perturb probabilities; a mapping or ID join error can change decisions. Synthetic vectors check polarity independently of model accuracy.
- **Rejection criteria:** unexpected or missing statuses, load or head errors, wrong native mapping, decision or tokenization changes, absolute probability difference above `1e-5`, or any changed replay table. Investigate deviations before advancing.
- **Configuration:** [baseline](../configs/experiments/release0.yaml), [shuffled](../configs/experiments/release0_shuffled.yaml), fixture v1, models A01/A05/A04 with checkpoint and tokenizer commits in the manifests. Inference seed 42, shuffle and descriptive bootstrap seed `20261215`, 500 draws to exercise replay.
- **Budget:** one GPU at a time, one baseline pass per model proposed. Confirm additional allowance for the shuffled pass. Follow the [server commands](../scripts/README.md#stage-3-release-0).
- **Before execution:** record reviewer sign-off, approved Git SHA, server checks and GPU allowance. Record returned aggregates and deviations in a later revision.

## Before the run

```text
Date, run ID, stage, and owner:
Research question and hypothesis:
Confirmatory or exploratory:
Prediction, reasoning, and competing explanation:
Evidence that would contradict the prediction:
Metric, comparison unit, and practical effect size:
Protocol, code, configuration, and manifest revisions:
Seeds, command, environment, and compute budget:
```

## After the run

```text
Completion status, coverage, failures, and deviations:
Artifact references and reproduction command:
Metrics, uncertainty, and measured noise:
Comparison with the prediction:
Interpretation and remaining confounders:
Decision and next discriminating experiment:
```
