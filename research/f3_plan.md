# P05f: joint sampling design screen

**2026-12-22, before simulation.** The researcher retained two independent
human annotators under [D21](decisions.md#2026-12-22--d21--indonesian-guide-approval).
The researcher adjudicates separately. No AI vote selects a comment, supplies
a label or reduces the second reader's workload.

## Question and prediction

Which of three submission budgets merits a full precision study? Expect the
smallest to support fieldwork rehearsal only. Expect the middle option to
approach the candidate targets in the reference scenario and struggle on C1
with longer, linked threads. Expect the largest to improve C1 most. Strongly
paired errors could make a smaller design adequate. Higher losses or weaker
pairing could leave even the largest short. No eligible source frame, approved
participant hours or measured construction costs are assumed.

## Candidate submissions

| Candidate | Natural per domain | Six-text attempts | Praise controls | Total submitted |
| --- | ---: | ---: | ---: | ---: |
| Minimum pilot | 50 | 50 | 50 | 600 |
| Reference target | 700 | 300 | 300 | 5,600 |
| Expanded | 2,400 | 500 | 500 | 15,500 |

The pilot combines the upper ends of the existing small natural and diagnostic
grids. The other two options test whether thousands of natural comments and
hundreds of independent scenarios can resolve the effects that the
[available-size study](experiment_log.md#p05e--available-size-precision-check--2026-12-19)
could not. These are planning points, not estimated minimum sample sizes.
Use five equal domain budgets. Each scenario supplies all six cells for both
diagnostic contrasts. Split praise controls evenly by register. Charge every
submission, including failures. Keep all trial and rehearsal families out.

## Precision and effort

Use the [existing protocol](../docs/research/protocol.md#planned-analysis).
The proposed planning effects are 0.02 macro-F1 for C1 and 0.05 recall
interaction for C2 and C3. Separately use these as maximum 95% interval
half-widths to screen out intervals wider than the differences of interest
on either side. The researcher still needs to approve their practical meaning.

Run joint null and effect simulations under both reference and adverse
assumptions. Before advancing a candidate, inspect each contrast for at
least 90% support with the desired precision, at least 80% Holm-adjusted
power, at least 90% conditional interval coverage and at most 5% unsupported
studies. Withhold tests with more than 5% invalid draws or degenerate
intervals. Check null family-wise error against 5%. Inspect Wilson intervals.
The proposed group, class and family floors in the grid are sensitivity
inputs. Revisit them using authorized frame information before F3.

Use 100 synthetic studies per cell for a preliminary screen, 10,000 paired
bootstrap draws per supported study, and 10,000 independent workload
replicates. Seeds: generator `20261225` plus design and scenario indices,
bootstrap `20261215`, workload `20261226`. Limit the synthetic CPU screen
to eight single-threaded workers, one grid, 30 minutes. No model runs.
The selection rule requires at least 2,000 studies per cell and confirmed
capacity. This screen cannot freeze F3.

## Input revisions

Base `71c41b42f3bba50563faac8229e71dce536fdc2e`. File identities use `git hash-object`.

| Input | Git blob |
| --- | --- |
| [Joint plan](../configs/simulations/stage5-f3.yaml) | `cca0d5cb08be9f817c61a403e1663299ab244d25` |
| [Workload plan](../configs/simulations/capacity-f3.yaml) | `78d846c8bd7e5a723bf2f8296d04ecf5c5839ab5` |
| [Generator](../src/sentbench/planning.py) | `6448070625d3d106f2772a278e8b54e08475ab9e` |
| [Paired tests](../src/sentbench/evaluation/contrasts.py) | `a9e946f48f3cf9d8d5adfd4aabcdfa97b02d8102` |
| [Workload calculator](../src/sentbench/capacity.py) | `30cd88966e57d0204d3ccb3ecd45baccf22054cb` |
