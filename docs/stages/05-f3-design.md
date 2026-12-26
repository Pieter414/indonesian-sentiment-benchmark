# Stage 5 F3: how much annotation can the study support?

[Stage 5](05-independent-benchmark.md) · [Pre-run plan](../../research/f3_plan.md) · [Original screen](05-f3-precision.html) · [Lower-cost follow-up](05-f3-minimum.html) · [Reproduction](../../scripts/README.md#reproduce-the-f3-design-screen)

**26 December 2026. F3 is on hold.** [D23](../../research/decisions.md#2026-12-26--d23--phase-a-with-no-annotation-capacity) sets the current annotation request to zero hours. No candidate fits, including the rehearsal. The [IGAR authorization and archive check](05-source-eligibility.md#igar-v3-review) leave this constraint unchanged. The estimates below describe the earlier screen.

**22 December 2026.** The researcher approved two independent
human readers and a separate adjudicator. Both readers judge every text.
The [trial comparison](../../research/experiment_log.md#p05a--f3-staffing-evidence--2026-12-22)
gave no defensible basis for replacing either reader with model votes.
The trial and writing rehearsal contribute **zero benchmark items**.

**Original budgeting estimate: 5,600 submissions, conditional on source
quality and staff time.** This option is the smallest tested design that
met the reference targets and kept both diagnostic power estimates above
80% in the adverse scenario. Its natural-comment comparison was underpowered
in that scenario. Check the number of independent threads before committing.

| Option | When to consider it |
| --- | --- |
| Minimum candidate: 4,430 | Lowest-cost option tested that cleared the reference point targets. It needs about 201 person-hours at trial pace. The uncertainty in diagnostic power still includes values below 80%. |
| Reference target: 5,600 | About 252 person-hours if the authorized sources resemble the reference assumptions. |
| Expanded candidate: 15,500 | Consider only if the frame contains many linked comments and the team can cover about 531 person-hours. Check false-positive control first. |

**No tested option qualifies for a confirmatory freeze yet.** The smaller
600-text option is useful only for feasibility. No extra rehearsal is
required by this report.

## What each design buys

| Candidate | Natural comments per domain | Natural total | Scenarios attempted | Complaint texts | Praise controls | Texts submitted | Human sentiment judgments |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Rehearsal only | 50 | 250 | 50 | 300 | 50 | **600** | 1,200 |
| Lower-cost candidate | 550 | 2,750 | 240 | 1,440 | 240 | **4,430** | 8,860 |
| Reference target | 700 | 3,500 | 300 | 1,800 | 300 | **5,600** | 11,200 |
| Expanded | 2,400 | 12,000 | 500 | 3,000 | 500 | **15,500** | 31,000 |

These are alternative submission budgets. Each includes all attempts, even
those that fail review. They do not add together. The original screen
included a 600-text pilot. Its low power prompted a
[separate sizing calculation](../../research/experiment_log.md#p05g--lower-cost-reference-candidate--2026-12-22)
and a fresh synthetic run at 4,430. A statistical minimum would require
a wider search and evidence that the selected option meets every criterion.

**C1, natural comments.** Draw randomly within five domains: delivery and
customer service, buyer interactions, app and service reviews, product
reviews, and general social media. Each domain gets equal weight. Compare
the mean macro-F1 of NusaBERT, mmBERT and SEA-LION with IndoBERTweet.
Retain questions and factual reports. Keep linked comments together for
resampling. Missing a domain or class rules out the primary C1 estimate.

**C2 and C3, matched comments.** A writer expresses each new scenario in
formal and informal Indonesian using literal complaints, sarcasm and
implicit dissatisfaction. Each complete six-text scenario supports both
contrasts. Both measure the extra loss of negative recall in informal
wording relative to literal complaints. Never count a scenario twice.
Reject the whole family if a cell fails. Split separate genuine praise
controls evenly between registers and report their performance separately.

## Hours to confirm

The table gives **mean person-hours**, including breaks. A and B each
perform sentiment review and a separate construction check. The researcher
handles evidence, adjudication and coordination. The writing role must be
filled by someone outside those three roles under the
[existing construction rule](05-diagnostic-construction.md#validate-in-two-passes).

| Candidate | First readings only, A + B | A incl. checks | B incl. checks | Researcher | Separate writer | Total | Heavier total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Rehearsal only | 8.1 | 7.9 | 10.4 | 3.0 | 15.6 | **36.9** | 97.7 |
| Lower-cost candidate | 59.6 | 47.6 | 63.1 | 15.5 | 74.8 | **201.0** | 588.5 |
| Reference target | 75.4 | 59.9 | 79.4 | 19.3 | 93.5 | **252.1** | 740.2 |
| Expanded | 208.7 | 138.5 | 185.0 | 51.4 | 155.8 | **530.7** | 1,743.9 |

The first-read column is already included in the totals. Rounding can
affect sums. The heavier column changes several assumptions at once.
It illustrates sensitivity to workload, not a statistical upper bound.
The [detailed tables](05-f3-precision.html) give heavier hours by role and
the 90th percentile of total hours under each set of assumptions.
Elapsed weeks depend on each person's availability and task order.
Permission delays, source negotiation, de-identification, and manual
overlap investigation need separate provision.

For a four-week illustration, the 5,600-text option averages about
15 hours per week for A, 20 for B, 5 for the researcher and 24 for the
writer, rounding each up to a whole hour. Writing precedes validation,
and evidence review follows independent judgments. Averages alone cannot
guarantee a four-week schedule. Ask each person for a total commitment and
the weeks they are available.

### If only the two readers and adjudicator are available

The team can cost the natural component separately. With the same fixed
coordination allowance, the 2,750, 3,500 and 12,000 natural submissions cost
about **50.7, 64.3 and 217.7 person-hours** at trial pace. The heavier
assumptions give **230.7, 292.9 and 998.4 hours**. These costs are included
in the corresponding joint designs. To reproduce them, call
[`workload`](../../src/sentbench/capacity.py) on each design with
`families=0` and `controls=0`.

This is a staffing contingency only. C1 still needs all five authorized
domains. If C2 and C3 are unavailable, their Holm inputs are 1. Recheck
C1 power for that case before relying on a natural-only design.

### What was measured

The [guide trial](../../research/experiment_log.md#p05a--f2-closeout--2026-12-22)
covered 60 constructed comments. The two forms recorded 20.53 and
27.93 minutes, respectively. Adjudication took 7.95 minutes. Evidence
review took 2.67 minutes including explicitness notes. Together that is
59.08 person-minutes for the trial, or roughly 1.64 person-hours per 100
texts at the same pace, before writing, construction checks and overhead.
Form timers can include idle time or miss work outside the form. The short
evidence time is especially uncertain.

The [workload model](../../configs/simulations/capacity-f3.yaml) uses the
observed mean seconds per reading. It projects the trial's adjudication
burden per paired text and evidence burden per individual judgment.
It spreads the combined evidence and note time over implicit checks once.
It draws evidence and dispute counts independently. These are planning
assumptions. Trial disagreement does not estimate natural disagreement.

### What was assumed

| Input | Trial-paced projection | Heavier projection |
| --- | --- | --- |
| A and B, seconds per reading | 20.53 and 27.93 | 45 and 60 |
| A and B, validation minutes per six-text family | 4 and 5 | 6 and 8 |
| A and B, validation minutes per praise control | 0.5 and 0.75 | 1 and 1.5 |
| Writer, minutes per family and per control | 15 and 2 | 25 and 4 |
| Evidence checks per judgment, minutes per check | 32/120, 0.0833 | 35%, 2 |
| Disputes per pair, minutes per dispute | 6/60, 1.325 | 25%, 4 |
| Fixed coordination hours, breaks as share of active time | 1, 10% | 2, 20% |

For `T` submitted texts, each reader's initial hours are `T × seconds / 3600`.
Add their own validation hours. Charge the writer for every attempted
family and control. Add evidence, dispute and coordination hours to the
researcher, then apply breaks to each role. The estimates charge no AI
review. The example budgets in the YAML are inherited sensitivity checks.
They are not participant commitments.

## Statistical criteria

Use [P05f](../../research/f3_plan.md) and the
[joint configuration](../../configs/simulations/stage5-f3.yaml). The
proposed differences worth detecting are 0.02 macro-F1 for C1 and 0.05
recall interaction for C2 and C3. The proposed 95% interval half-width
limits are also 0.02 and 0.05. A narrow interval alone does not establish
power to detect the proposed effect after correcting for three comparisons.

- Require support **and** the target precision in at least 90% of simulated
  studies per contrast. Count unsupported studies as failures.
- Seek at least 80% power after the three-test Holm correction. Check
  family-wise false rejection against 5% in both null scenarios.
- Require at least 90% coverage among supported studies. Allow at most
  5% unsupported studies. Withhold a test for a degenerate interval or
  more than 5% invalid bootstrap draws.

The reference scenario assumes two comments per thread, 10% family loss
and a shared difficulty draw probability of 0.65. The adverse scenario
uses four comments per thread, links 10% of thread positions across
domains in expectation, increases class imbalance and losses, assumes 30%
family loss and lowers shared difficulty to 0.35. These assumptions are
synthetic. Neither public test outcomes nor trial labels set them.

| Candidate | Expected natural retained, reference / adverse | Expected complete families, reference / adverse | Minimum groups per domain | Minimum rows / groups per class, pooled | Minimum complete families |
| --- | ---: | ---: | ---: | ---: | ---: |
| Rehearsal only | 235 / 203 | 45 / 35 | 8 | 10 / 5 | 20 |
| Lower-cost candidate | 2,588 / 2,232 | 216 / 168 | 100 | 200 / 50 | 150 |
| Reference target | 3,294 / 2,841 | 270 / 210 | 100 | 200 / 50 | 150 |
| Expanded | 11,294 / 9,740 | 450 / 350 | 400 | 800 / 200 | 250 |

Natural retention is the per-domain budget times the sum of each
domain's class shares times its class-specific retention probabilities
from [`natural_rates`](../../src/sentbench/planning.py). Round only the
combined expectation. Expected complete families equal attempts times
one minus the rejection rate. No praise-control yield is assumed. The
support floors are provisional inputs to the screen. They have not been
validated as sufficient for inference.

## What the simulations found

For each design, the planner generated 100 studies in each of four
scenarios. It used 10,000 paired group resamples per supported study.
The two effect scenarios assume all three effects are present. The two
null scenarios set all three to zero. The figures below describe
hypothetical studies, not measured sentiment model performance.

| Texts | Scenario | Mean 95% half-widths, C1 / C2 / C3 | Power after Holm, C1 / C2 / C3 | Any false rejection under matching null |
| ---: | --- | --- | --- | ---: |
| 600 | Reference | .0389 / .0648 / .0644 | 10% / 20% / 17% | 6% |
| 600 | Adverse | .0824 / .0675 / .0678 | 10% / 19% / 22% | 7% |
| 4,430 | Reference | .0119 / .0304 / .0300 | 88% / 86% / 87% | 1% |
| 4,430 | Adverse | .0270 / .0314 / .0310 | 29% / 83% / 73% | 7% |
| 5,600 | Reference | .0105 / .0268 / .0267 | 97% / 94% / 94% | 3% |
| 5,600 | Adverse | .0243 / .0279 / .0277 | 32% / 91% / 90% | 4% |
| 15,500 | Reference | .0057 / .0210 / .0209 | 100% / 100% / 100% | 3% |
| 15,500 | Adverse | .0132 / .0216 / .0215 | 85% / 99% / 99% | 6% |

**What the smaller option gives up.** At 4,430 texts the reference
estimates for C2 and C3 have 95% Monte Carlo intervals of 77.9–91.5%
and 79.0–92.2%. At 5,600 they are 87.5–97.2% for each. The gain in
confidence matters more than the exact difference between the estimates.
At 4,430 no adverse effect study achieved the C1 precision target.
Dropping below 5,600 also exposes the implicit-complaint comparison to
losses under the adverse assumptions.

**Natural comments drive the decision.** With 3,500 natural submissions,
the simulation retained about 1,743 independent groups in the reference
effect scenario and 800 in the adverse one. C1 met the support and
precision target in 100 of 100 reference studies and 1 of 100 adverse
studies. Both diagnostic comparisons met it in every study at this size.
Estimate thread sizes, cross-domain links and losses from an authorized
sampling frame before paying for more diagnostic families.

**Expansion still needs a calibration check.** At 15,500 submissions,
the adverse C1 power estimate was 85% with a 95% Monte Carlo Wilson
interval of 76.7% to 90.7%. The adverse null produced six false rejections
in 100 studies across the three comparisons. Its interval of 2.8% to
12.5% straddles the 5% target. These runs cannot establish that the
expanded design controls false positives or clears the power target.

All studies had sufficient support for the tests. Two C1 bootstrap draws
were invalid in the 600-text adverse effect scenario. All remaining draws
were valid. Conditional coverage ranged from 91% to 99%.
See the detailed tables for uncertainty for each rate. A value of 100%
means 100 successes in this simulation. Selection
requires a full joint run with at least 2,000 studies per scenario, confirmed
hours and review of the uncertainty. No scenario here authorizes sampling.

## Before anyone starts annotating

1. **Confirm roles and time.** Collect hours over the same dates for A, B,
   the researcher and an independent Indonesian writer. Confirm that both
   readers can validate the required registers. If no writer is available,
   C2 and C3 stay pending. Record institutional approval separately.
2. **Verify eligible sources.** The [five-domain source matrix](05-source-eligibility.md)
   records IGAR authorization. No frame has passed all eligibility checks.
   Screen group sizes, class support assumptions and expected losses using
   permitted, disjoint evidence. Independently authorized diagnostics can
   proceed through their own checks while C1 is pending.
3. **Freeze only a supported allocation.** Approve the margins and thresholds,
   check a joint grid at full resolution against actual hours, and document
   the selected allocation or shortfall. Record frame fingerprints, seed,
   ordering, reserve limits, validation assignments and stopping rules.
   Apply the [replacement policy](05-natural-acquisition.md#draw-and-replace-comments).
   Never replace a case because of its judgment. Complete F4 before annotation.
