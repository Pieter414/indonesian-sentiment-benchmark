# Stage 5: Review annotation quality and plan sample size

[Stage 5 overview](05-independent-benchmark.md) · [Guide trial analysis](../../scripts/README.md#stage-5-guide-trial-analysis) · [Evaluation protocol](../research/protocol.md#planned-analysis)

The 60-comment trial tests the guide. It can inform reviewer time, disagreement patterns and adjudication workload on these constructed examples. It cannot estimate natural class frequencies, benchmark attrition, model disagreement or the variance of C1–C3. No benchmark size follows from the trial alone.

## Review independent annotations

Wait for both final submissions. For the trial, use the [F2 coordinator checklist](05-f2-review.md) and [offline workflow](../../scripts/README.md#stage-5-guide-trial-analysis). Check packet identities, complete one-to-one ID coverage and required evidence before comparing responses. Preserve the originals. Missing answers require completion, never imputation.

Report the following separately for the trial and each benchmark collection. Use all paired decisions before adjudication or eligibility filtering, including both reviewers' `indeterminate` decisions. For the trial the denominator is 60 items, not 120 responses.

| Measure | Numerator and denominator or calculation |
| --- | --- |
| Agreement | Show the four-by-four table with A in rows and B in columns. Raw agreement is the diagonal count divided by all pairs. For unweighted Cohen's kappa use `(observed − expected) / (1 − expected)`, with expected agreement from the reviewer marginals. Report undefined if expected is one. |
| Neutral and negative | Show A neutral with B negative, and the reverse, each over all pairs. Within each direction, report how often the negative reviewer marked `implicit` over that direction's count. |
| Explicitness | Count equal explicitness decisions over pairs where both chose a polarity. Inspect explicitness disagreements even when sentiment agrees. |
| Indeterminacy | Report each reviewer's `indeterminate` count over their responses. Separately report final unresolved items over reviewed items, including agreed indeterminates. |
| Review burden | Report unique items sent for sentiment adjudication over paired items. Count separate evidence and construction reviews independently. Record active time per reviewer and adjudicator. |
| Exclusions | Report unique exclusions at each step over the population entering that step. Show primary reasons and overlapping flags separately. Report whole-family losses alongside item losses. |

Show counts with rates. Mark empty denominators unavailable. Break down disagreements by private construction category for the trial, and by domain, language or diagnostic condition as applicable for the benchmark. Categories describe the sampling design, not correct answers. Agreement is not accuracy.

### Examine the evidence

Inspect implicit judgments even when both labels agree. For each, record whether the quoted spans occur verbatim, whether they support the author's stance and whether the rationale explains the connection. Flag reliance on invented facts, a missing target, a keyword alone or an adverse event alone. Check whether a neutral reading is equally plausible. Report each issue over inspected implicit judgments, with the number inspected out of all implicit judgments.

Distinguish a missing required field from a weak interpretation. Resolve incomplete forms before comparison. Preserve substantive disagreements for review. The trial worksheet covers label disagreements only. Record evidence and explicitness findings separately without rewriting submissions. Adjudicate against the supplied text, retain unresolved cases and report the final dispositions separately from agreement.

### Decide whether the guide is ready

| Finding | Action |
| --- | --- |
| Isolated defensible difference | Document the competing readings and adjudicate. Preserve unresolved cases. |
| The same misunderstanding recurs across scenarios, or reviewers agree using unsupported assumptions | Identify the rule and affected categories. Clarify the instruction and record the evidence for the change. |
| Reviewers systematically infer dissatisfaction from an event, or require an explicit sentiment word | Revisit the neutral versus implicit boundary. Check both missed complaints and unsupported negative readings. |
| A change alters which label or eligibility decision a reasonable reviewer would choose | Test the revised guide on fresh targeted material before freezing it. Exclude all such families from the benchmark. |
| Review burden exceeds confirmed availability | Reduce optional work or obtain support. Preserve two independent reviews and adjudication. |

The annotation lead records the decision, recurring issues, unresolved limitations, guide revision and any retest in the [decision log](../../research/decisions.md). Freeze only once material issues are resolved or the affected use is withheld. No kappa cutoff substitutes for this review.

## Plan sample size

Before final annotation, specify precision and support for each [primary contrast](../research/hypotheses.md). Use a separate, versioned simulation configuration with fixed seeds. Base ranges on authorized, disjoint feasibility evidence or explicit assumptions. Record their provenance and vary uncertain inputs. Keep feasibility examples and all related groups out of the final inventory. Never use held-out predictions to choose a design.

### Specify the decision before simulating

Record the candidate allocations, plausible scenarios, number of simulation replicates and the following criteria for each contrast:

- The largest useful 95% interval half-width, defined as `(upper − lower) / 2`, and the required probability of meeting it.
- The smallest effect worth detecting, desired power after multiplicity correction and acceptable risk of inadequate support or invalid inference.
- Candidate minima for distinct groups and gold-class counts, including groups contributing each class and required domain coverage for C1. For C2 and C3 vary the minimum number of independent complete families. Set separate support rules for any reported slices.

The current candidate practical margins are 0.02 macro-F1 for C1 and 0.05 recall difference for C2 and C3. Justify or revise them before use. A practical margin is neither a precision target nor measured noise.

### Simulate the planned comparisons

| Design | Vary across scenarios | Recompute in each replicate |
| --- | --- | --- |
| [Natural comments](05-natural-acquisition.md) | Domain budgets, class mix by domain, cluster sizes, within-thread dependence, exclusions by class and domain, paired model errors and seed variation | Draw the planned sample and apply losses. Pool equal-domain weighted confusion counts. Compute macro-F1 per seed, average within encoder and subtract B03 from the equal mean of B04, B07 and B08. |
| [Matched diagnostics](05-diagnostic-construction.md) | Submitted scenarios, family rejection, six-cell recall patterns, shared scenario difficulty and correlations across cells, models and seeds | Generate joint outcomes for all six cells. Apply whole-family exclusions. Compute both interactions using the same explicit baselines and accepted families. Average within encoder across seeds, then equally across the seven encoders. |

1. Simulate paired outcomes on shared items for all required models and seeds. Include null, practically relevant and adverse scenarios. Preserve dependence between C2 and C3. Verify the simulated contrasts against the intended effects.
2. Apply the [planned analysis](../research/protocol.md#planned-analysis) to each candidate design. Draw connected groups within strata for C1, keeping cross-domain groups intact and reapplying weights. Draw whole scenarios for C2 and C3. Share draws across systems and seeds. Use the registered 10,000 draws and seed `20261215` for the analysis, distinct from the simulation generator seeds.
3. Record missing classes, missing domains, effective group counts, invalid draws and unsupported contrasts. Report two-sided 95% percentile interval widths and coverage. Estimate false rejections under the null and power at the specified effects using the centered bootstrap tests and Holm correction across all three contrasts at 0.05. Assign unavailable tests `p = 1` for adjustment only.
4. Report the fraction of **all** simulated studies meeting both support and precision requirements. Unsupported studies cannot count as successes. Report power on the same basis, conditional widths among valid studies, and Monte Carlo uncertainty for the estimated rates. Keep training-seed variation separate from test-sampling uncertainty.

Compare candidate support floors against interval coverage, invalid-draw frequency and precision under the declared scenarios. Record the smallest defensible floors and the evidence for them. A single large thread or many rewrites of one scenario cannot substitute for independent support.

## Choose a feasible design

Budget submitted work, including rejected attempts. Let `N` be natural comments submitted, `F` six-cell family attempts submitted, `P` control texts submitted and `t` mean active minutes per individual judgment. Initial double-annotation hours are `2 × (N + 6 × F + P) × t / 60`. If reviewer speeds or tasks differ, calculate each workload separately and sum. Accepted counts determine statistical support.

Add authoring, second-pass validation, evidence review, adjudication, administration and breaks. Count repeat reviews once per attempt. Use trial timing as a starting range and check available hours with each participant. Trial participation does not establish main-round capacity.

| Capacity scenario | Decision to record |
| --- | --- |
| Minimum viable | Which contrasts meet their requirements within confirmed hours? Which are descriptive only or unavailable? |
| Preferred | What is the least costly allocation meeting all agreed criteria across the prespecified planning scenarios? |
| Expanded | How much precision would additional independent groups buy if more support became available? |

At [F3](05-independent-benchmark.md#freeze-sequence), record the selected allocation, accepted-support minima, reserve and revision limits, assumptions, script and configuration revisions, seeds, expected hours and stopping rule. If no feasible design meets the criteria, report the shortfall. Do not lower the requirements after inspecting answers or predictions. At F5 compare achieved support with the frozen minima and withhold unsupported inference.
