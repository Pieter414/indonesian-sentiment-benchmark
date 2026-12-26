# Stage 9 · Early findings for the blog

Reviewed: 2026-12-26
<!-- Evidence
docs/README.md 3ccb72a21157ad5b
docs/roadmap.md 9aed871edad083ae
docs/research/protocol.md 78325ff159a3bbc0
docs/stages/05-independent-benchmark.md f0f80600c7150458
docs/stages/05-f3-design.md dcabc63ec7622c9e
docs/stages/05-source-eligibility.md 72d2559d54048cfa
docs/stages/09-publication.md 0ca7b585f903f530
research/decisions.md ea29de72f29ac798
research/experiment_log.md ba60f127f7643d83
research/f3_plan.md 7905abc11e020362
research/public_blog.md cdea78e0e45f6a26
research/track_a_v1_tables.md 020b643cdabea8d8
research/track_b_public_v1_tables.md fe92fcb580e52d53
-->

## Question

When does the treatment of neutral predictions change which Indonesian sentiment model a public benchmark favors?

## Progress

The [blog post](public_blog.md) and [chart](../docs/stages/09-publication.md#early-findings-blog) are ready for review. [D25](decisions.md#2026-12-26--d25--early-findings-for-the-blog) defers IGAR work and independent sampling.

## Evidence

On [IndoLEM fold 0](track_b_public_v1_tables.md#exploratory-binary-gaps-indobertweet-minus-nusabert), NusaBERT led when neutral counted as a miss. IndoBERTweet led when forced to choose, in all three runs. Both PRDECT-ID gaps were within seed noise.

## Step back

The pair was chosen after inspecting ranks. The useful lesson is to report the allowed answers and neutral rate alongside the score. A winner on new comments remains unknown.

## Next step

Review the [post](public_blog.md) for your personal blog, especially the example of how to report both scores.

## Agent

I can adapt the post to your site and recheck the figures against the existing aggregate tables.

## Your review

Confirm the claims, attribution and permitted disclosures before posting. Check any target venue's prepublication rules. Nothing has been published.

## Reflection

The exploratory paper concerns scoring rules. The [Track A ensemble lead under forced polarity](track_a_v1_tables.md#ensemble-gaps) is sampling noise. The intervals describe individual gaps. They do not test the change across rules or establish generalization to independent comments.

Preserve [two independent readings](decisions.md#2026-12-22--d22--two-independent-human-readings-for-f3). Neither star ratings nor translated VADER labels satisfy that requirement. Revisit [workload estimates](../docs/stages/05-f3-design.md#hours-to-confirm) only when staffing and permissions change.

## Open decisions

- **Blog:** Author review and approval to post are pending. The [paper](../docs/stages/09-publication.md#public-paper-readiness) still needs a fuller prior-work check before submission.
- **IGAR eligibility:** Authorization is confirmed by the researcher. The [sampling frame](../docs/stages/05-source-eligibility.md#igar-v3-review), grouping and independence remain unverified.
- **Capacity:** No annotation now. Keep other acquisition and diagnostic construction deferred. The approved guide remains in force.
- **Scientific scope:** C1–C3 remain unchanged. No allocation is frozen. Any app-only study needs separate approval. [F3 and F4](../docs/stages/05-independent-benchmark.md#freeze-sequence) must close before annotation.

## Experiments

- **Completed:** [Public Track A](experiment_log.md#public-track-a-v1--2026-12-20) and [public Track B](experiment_log.md#track-b-public-evaluation--results-2026-12-20). The independent comparison remains pending.
- **Completed simulation:** [P05f](experiment_log.md#p05f--joint-sampling-design-screen--2026-12-22) screened allocations. The [exploratory P05g follow-up](experiment_log.md#p05g--lower-cost-reference-candidate--2026-12-22) met reference targets at 4,430 submissions but lost power for C1 and C3 under adverse assumptions.
- **Blocked:** Independent sampling awaits staffing, eligible sources across five domains and a supported allocation. The IGAR archive check covered file integrity only. No new run was launched. Live server state is unknown.

## Milestones

- 2026-12-20 · [Public comparisons](experiment_log.md#track-b-public-evaluation--results-2026-12-20) completed. Independent generalization remains open.
- 2026-12-22 · [Guide approved](decisions.md#2026-12-22--d21--indonesian-guide-approval); two human readings retained.
- 2026-12-22 · [Sampling screens](../docs/stages/05-f3-design.md#what-the-simulations-found) narrowed the budgeting options. No sample size was frozen.
- 2026-12-26 · [D23](decisions.md#2026-12-26--d23--phase-a-with-no-annotation-capacity) paused annotation. IGAR documentation reviewed. Public manuscript and blog drafted.
- 2026-12-26 · [D24](decisions.md#2026-12-26--d24--igar-authorization-and-archive-verification) recorded IGAR authorization and a complete match to the v3 file manifest.
- 2026-12-26 · [IGAR feasibility demo](../docs/stages/05-source-eligibility.md#synthetic-feasibility-check) verified on invented inputs only. No IGAR rows were parsed.
- 2026-12-26 · [D25](decisions.md#2026-12-26--d25--early-findings-for-the-blog) prioritized the personal blog. Prepared the post, offline preview and chart from the public aggregate tables.
