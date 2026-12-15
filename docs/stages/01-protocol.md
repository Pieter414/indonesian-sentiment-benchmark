# Stage 1: Define the research protocol

[Roadmap](../roadmap.md) · Release 0 · [Next: harness design](02-harness.md)

**Design review complete · v0.2 · 15 December 2026.** [Open the substep visualizer](01-progress.html) locally in a browser. Select **Later checks** to see the requirements for running each study.

## Stage record

| Step | Evidence | State |
| --- | --- | --- |
| 1.1 Record expectations | [Original predictions and uncertainty](../../research/experiment_log.md) | Recorded |
| 1.2 Review the closest studies | [Search and synthesis](../research/literature/survey.md), [comparison matrix](../research/literature/comparison.md) | Scoped review complete |
| 1.3 Define the contribution | [Questions and scope](../research/questions.md) | Recorded |
| 1.4 Specify falsifiable tests | [Hypotheses and contrasts](../research/hypotheses.md) | Specified |
| 1.5 Audit access | [Candidate revisions](../../manifests/public/stage1-candidates.toml), [access limits](../research/feasibility.md) | Metadata checked |
| 1.6 Assess annotation capacity | [Recruitment and language coverage](../research/feasibility.md#fieldwork) | Indonesian recruitment feasible. Regional coverage limited. |
| 1.7 Identify available compute | [Server and pilot limits](../research/feasibility.md#compute) | Two RTX 3060 GPUs, 12 GB each, reported by the researcher |
| 1.8 Record the initial protocol | [Protocol v0.2](../research/protocol.md), [decision log](../../research/decisions.md) | Design recorded. Test freeze due after pilots. |

## Handoff to Stage 2

Build the [evaluation harness](02-harness.md) locally with synthetic examples. The first end-to-end check should save predictions by stable ID, shuffle their order, and reproduce the same scores offline. Keep gold labels out of the prediction adapter.

Stage 1 establishes feasibility. The [execution checklist](../research/protocol.md#decisions-due-before-execution) keeps remote setup, dataset rights, fieldwork permission, and the final test freeze with the stages that need them.
