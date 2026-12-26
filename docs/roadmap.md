# Nine-stage implementation roadmap

[Documentation index](README.md) · [Evaluation protocol](research/protocol.md)

The project has three deliverables: a reusable evaluation harness, an independently annotated benchmark, and an empirical study of changes in model rankings.

## Schedule and dependencies

Allow roughly 10–15 weeks for one primary researcher with annotator support and a remote GPU server. These estimates depend on permission to collect comments, annotator availability, and measured GPU costs.

| Stage | Estimate | Start condition | Evidence of completion |
| --- | --- | --- | --- |
| [1. Protocol](stages/01-protocol.md) | 3–5 days | Project setup | Dated protocol, hypotheses, and feasibility review |
| [2. Harness](stages/02-harness.md) | 4–7 days | Task boundaries agreed | Prediction and scoring run independently |
| [3. Correctness](stages/03-correctness.md) | 3–5 days | Core contracts available | Three-system smoke report reproduces offline |
| [4. Public datasets](stages/04-public-datasets.md) | 5–7 days | Release 0 | [Verified four-source audit and frozen supervision IDs](../research/experiment_log.md#p04e--stage-4-closeout--2026-12-16) |
| [5. Independent benchmark](stages/05-independent-benchmark.md) | 2–4 weeks, provisional | Guide trial and methodology in parallel with Stage 4. Benchmark annotation requires F2–F4. | Verified [F5 private freeze](stages/05-independent-benchmark.md#freeze-sequence) with agreement and support reports |
| [6. Released systems](stages/06-released-systems.md) | 3–5 days | Frozen evaluation sets and system specifications | Six-system Track A report |
| [7. Controlled adaptation](stages/07-controlled-adaptation.md) | 1–2 weeks | Audited training splits and frozen training protocol | Seven encoders, two classical baselines, and seed-level results |
| [8. Extensions](stages/08-extensions.md) | 2–4 weeks | Release 1 review | Targeted follow-ups and fresh confirmatory evidence where needed |
| [9. Publication](stages/09-publication.md) | 1–2 weeks | Primary analyses complete | Reproducible tables, figures, and manuscript |

Start annotator recruitment and permission requests in Stage 1. Run Stages 4 and 5 in parallel. Stage 7 development runs can start once Stage 4 closes. Freeze both tracks' primary comparisons before inspecting either track's test results.

**Current order of work · 2026-12-26.** [D25](../research/decisions.md#2026-12-26--d25--early-findings-for-the-blog) prioritizes the [early findings blog](stages/09-publication.md#early-findings-blog) using completed public comparisons. Defer IGAR work and keep fieldwork paused at [F3](stages/05-f3-design.md). The post leaves the requirements for Releases 1 and 2 open.

When staffing and permissions change, check independence against the four-source Stage 4 freeze. Reassess [precision and allocation](stages/05-quality-statistics.md#choose-a-feasible-design) under the [pre-result design](stages/05-independent-benchmark.md#pilot-sampling-plan) before drawing the inventory. Withhold unsupported contrasts.

## Release criteria

### Release 0: harness correctness

**[Completed 2026-12-16](../research/experiment_log.md#release-0-closeout).** Synthetic smoke cases verified label conversion, batching, caching, failure reporting and score replay. Publish no rankings from this release.

### Release 1: comparative benchmark

Freeze the public datasets, independent pilot, diagnostic cases, model roster, training budgets, and analysis rules. Compare released systems and adapted encoders in separate reports. Record every exception.

### Release 2: research benchmark

Expand independent coverage where the pilot shows inadequate precision. Use a fresh holdout for claims developed after seeing the pilot. Publish the analysis with reproducible scripts and a documented private-test evaluation process.

## Scope priorities

| Priority | Work |
| --- | --- |
| P0 | Correctness, annotation quality, overlap control, independent evaluation, Tracks A and B, uncertainty estimates |
| P1 | Domain transfer, paired diagnostics, preprocessing, tokenization |
| P2 | Data efficiency, computational cost, expanded regional-language coverage |
| P3 | Frozen representations, additional sizes, compression, alternative inference runtimes |
| Deferred | Calibration, threshold selection, and development of a new sentiment model |

If time runs short, reduce the number of extensions before reducing independent annotation or overlap checks.

## Research workflow

1. Write the question, predicted direction, reason, and strongest competing explanation in the [experiment log](../research/experiment_log.md).
2. Explain any unfamiliar method in two or three sentences. Identify what it estimates and when it could mislead.
3. Freeze the protocol, configuration, and seeds in a versioned revision before the run. Record later changes separately in the [decision log](../research/decisions.md).
4. Run the job remotely. Verify convergence, coverage, class mappings, and artifact identity before interpreting scores.
5. Compare the observation with the prediction. Record uncertainty, negative results, limitations, and the next discriminating experiment.
6. At each release, decide whether to deepen a finding, broaden coverage, revise a hypothesis, or conclude. Label post-hoc findings exploratory.

## Research support by stage

| Stage | Relevant skills and purpose |
| --- | --- |
| All | `autoresearch` for experiment records and synthesis, `remote-run` for remote handoffs |
| 1 | `deep-research`, `brainstorming-research-ideas`, and `creative-thinking-for-research` for prior work, hypotheses, and alternatives |
| 2–3 | `architect` for module boundaries and `transformers` for model interfaces |
| 4–7 | `transformers` and `ml-training-recipes` for controlled adaptation, `accelerate` if distributed execution is necessary |
| 8 | `benchmark-checklist` for timing and resource measurements |
| 9 | `academic-plotting` and `ml-paper-writing` for figures, citations, and the manuscript |
