# Stage 5 · F3 sampling design

Reviewed: 2026-12-23
<!-- Evidence
docs/README.md f00e3f65face8647
docs/roadmap.md 540ff5e23e42c0ef
docs/research/protocol.md 78325ff159a3bbc0
docs/stages/05-independent-benchmark.md 4e86a073963271ae
docs/stages/05-f3-design.md f852b889124c5b2a
docs/stages/05-source-eligibility.md ca2d388874e42b64
research/decisions.md 877e0b9c242f2652
research/experiment_log.md ba60f127f7643d83
research/f3_plan.md 7905abc11e020362
-->

## Question

Would the model we choose on familiar datasets still lead on independent Indonesian comments?

## Progress

The [Stage 4 audit and freeze](experiment_log.md#p04e--stage-4-closeout--2026-12-16) passed. The [Indonesian guide](decisions.md#2026-12-22--d21--indonesian-guide-approval) is approved. F3 remains open.

## Evidence

[Simulations](../docs/stages/05-f3-design.md#hours-to-confirm) suggest budgeting 5,600 submissions at about 252 person-hours at trial pace. No design qualifies for a confirmatory freeze yet.

## Step back

The limiting factors are staff time and permission. [No independent natural source is cleared](../docs/stages/05-source-eligibility.md). More simulation alone cannot settle feasibility.

## Next step

Check which roles can cover the same annotation window before choosing a sample size.

## Agent

I can compare commitments with the [role estimates](../docs/stages/05-f3-design.md#hours-to-confirm) and flag staffing shortfalls for each design.

## Your review

Confirm hours for both readers, the adjudicator and a separate Indonesian writer. Unknowns can stay open.

## Reflection

The primary question depends on independent natural comments. Linked threads can leave that comparison underpowered even at the planning target. If permissions stall, separately authorized diagnostic work can test constructed cases, but cannot answer the natural-comment question.

Preserve [two independent readings](decisions.md#2026-12-22--d22--two-independent-human-readings-for-f3). Revisit allocation once eligible thread counts, likely losses and actual hours are known. If support falls short, report the gap instead of weakening the endpoint.

## Open decisions

- **Capacity:** Can the team cover review, independent writing and validation in the same period?
- **Authorization:** Which independent frames have documented institutional and source permission? Keep uncleared material out of the draw.
- **Scientific scope:** Approve meaningful effect sizes, precision limits and a feasible allocation only after checking support. [F3 and F4](../docs/stages/05-independent-benchmark.md#freeze-sequence) must close before annotation.

## Experiments

- **Completed:** [Public Track A](experiment_log.md#public-track-a-v1--2026-12-20) and [public Track B](experiment_log.md#track-b-public-evaluation--results-2026-12-20). The independent comparison remains pending.
- **Completed simulation:** [P05f](experiment_log.md#p05f--joint-sampling-design-screen--2026-12-22) screened allocations. The [exploratory P05g follow-up](experiment_log.md#p05g--lower-cost-reference-candidate--2026-12-22) met reference targets at 4,430 submissions but lost power for C1 and C3 under adverse assumptions.
- **Blocked:** Independent sampling awaits authorized sources and a supported allocation. No new run is implied. Running or failed jobs require recorded evidence; live server state is unknown.

## Milestones

- 2026-12-20 · [Public comparisons](experiment_log.md#track-b-public-evaluation--results-2026-12-20) completed. Independent generalization remains open.
- 2026-12-22 · [Guide approved](decisions.md#2026-12-22--d21--indonesian-guide-approval); two human readings retained.
- 2026-12-22 · [Sampling screens](../docs/stages/05-f3-design.md#what-the-simulations-found) narrowed the budgeting options. No sample size was frozen.
