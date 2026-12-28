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

Would we pick a different Indonesian sentiment model if it had to answer positive or negative instead of neutral?

## Progress

The [blog post](public_blog.md) and [chart](../docs/stages/09-publication.md#early-findings-blog) are ready for your review. [D25](decisions.md#2026-12-26--d25--early-findings-for-the-blog) puts IGAR work and independent sampling on hold.

## Evidence

On [IndoLEM fold 0](track_b_public_v1_tables.md#exploratory-binary-gaps-indobertweet-minus-nusabert), NusaBERT led when neutral counted as a mistake. IndoBERTweet led when the models had to choose positive or negative. The order flipped in all three training runs. On PRDECT-ID, both gaps fell within normal training variation. That comparison is inconclusive.

## Step back

We chose this pair after seeing the rankings. The finding is exploratory. Report the allowed answers and how often each model chose neutral alongside its score. We still don't know which model would lead on new comments.

## Next step

Check the example in the [post](public_blog.md). Can a reader tell which answers each score allows?

## Agent

If you keep the example, I can adapt the post to your site and recheck the figures against the existing aggregate tables.

## Your review

Confirm the claims, attribution and permitted disclosures before posting. Check any target venue's prepublication rules. Nothing has been published.

## Reflection

**Could this result depend on the sample?** Each interval describes the gap under one scoring rule. Neither measures how much the gap changes between rules. We can describe the ranking change on these sentences. A claim about new comments would need independent evidence.

**Does the other comparison confirm the finding?** The [Track A ensemble lead under forced polarity](track_a_v1_tables.md#ensemble-gaps) falls within sampling noise. Both tracks used the same IndoLEM sentences. Counting them as two independent replications would overstate the evidence.

**What would change the plan?** Revisit [workload estimates](../docs/stages/05-f3-design.md#hours-to-confirm) when staffing and permissions change. Preserve [two independent human readings](decisions.md#2026-12-22--d22--two-independent-human-readings-for-f3). Neither star ratings nor translated VADER labels satisfy that requirement.

## Open decisions

**Waiting on evidence or capacity**

- **Paper:** The [prior-work check](../docs/stages/09-publication.md#public-paper-readiness) is incomplete. Submission remains on hold.
- **IGAR:** Access is authorised. The [sampling frame](../docs/stages/05-source-eligibility.md#igar-v3-review), grouping and independence remain unverified.
- **Annotation:** Staffing and [F3 and F4](../docs/stages/05-independent-benchmark.md#freeze-sequence) are pending. Acquisition and diagnostic construction remain deferred. The approved guide and C1–C3 stand. No allocation is frozen. An app-only study would need separate approval.

### P1 · Do first · Review the blog's explanation of the ranking change

**Does the [draft](public_blog.md) explain why the models changed places?** The [chart](../docs/stages/09-publication.md#early-findings-blog) shows two different scoring rules. Readers could mistake a lead under one rule for an overall win.

- **A. Keep the example.** It shows how to report both scores in a short paragraph.
- **B. Revise it.** A longer explanation could make the limits clearer.

I recommend A if the example names both rules and explains why the result is exploratory. Otherwise, choose B. Publication still requires separate approval.

## Experiments

| Work | Last recorded state | What we learned |
| --- | --- | --- |
| [Track A: released models](experiment_log.md#public-track-a-v1--2026-12-20) | Completed, 20 Dec | The [ensemble lead](track_a_v1_tables.md#ensemble-gaps) under forced choice was within sampling noise. |
| [Track B: adapted models](experiment_log.md#track-b-public-evaluation--results-2026-12-20) | Completed, 20 Dec | The scoring rule changed which model led on IndoLEM. |
| [P05f](experiment_log.md#p05f--joint-sampling-design-screen--2026-12-22) | Simulated, 22 Dec | The screen narrowed the allocation options. No sample size was frozen. |
| [P05g](experiment_log.md#p05g--lower-cost-reference-candidate--2026-12-22) | Simulated, 22 Dec | The exploratory design with 4,430 submissions met the reference targets. Under less favourable assumptions it was less likely to detect effects for C1 and C3. |
| Independent sampling | Blocked | We need staff, eligible sources across five domains and a supported sample allocation. The IGAR check covered file integrity only. |

No new run was launched. Live server state is unknown.

## Milestones

- 2026-12-20 · [Public comparisons](experiment_log.md#track-b-public-evaluation--results-2026-12-20) completed. Independent generalization remains open.
- 2026-12-22 · [Guide approved](decisions.md#2026-12-22--d21--indonesian-guide-approval); two human readings retained.
- 2026-12-22 · [Sampling screens](../docs/stages/05-f3-design.md#what-the-simulations-found) narrowed the budgeting options. No sample size was frozen.
- 2026-12-26 · [D23](decisions.md#2026-12-26--d23--phase-a-with-no-annotation-capacity) paused annotation. IGAR documentation reviewed. Public manuscript and blog drafted.
- 2026-12-26 · [D24](decisions.md#2026-12-26--d24--igar-authorization-and-archive-verification) recorded IGAR authorization and a complete match to the v3 file manifest.
- 2026-12-26 · [IGAR feasibility demo](../docs/stages/05-source-eligibility.md#synthetic-feasibility-check) verified on invented inputs only. No IGAR rows were parsed.
- 2026-12-26 · [D25](decisions.md#2026-12-26--d25--early-findings-for-the-blog) prioritized the personal blog. Prepared the post, offline preview and chart from the public aggregate tables.
