# Decision log

## 2026-12-15 · Stage 1 · v0.1

Evidence available: [P01](experiment_log.md), the [scoped prior-work review](../docs/research/literature/survey.md), and public release metadata. No project test scores. This is the first design record, not a registered final protocol.

| ID | Decision | Reason and consequence |
| --- | --- | --- |
| D01 | Centralize existing benchmarks first. Keep independent comments as a separate validation study. | The researcher prioritizes reuse. Public-only work can proceed without making deployment claims. |
| D02 | Keep Track A and Track B separate. Compare the nominated encoder group against a social-media specialist in Track B. | The released systems have unequal supervised histories. The group contrast cannot prove an exact top three. |
| D03 | Use matched scenarios to test register effects separately for sarcasm and implicit dissatisfaction. | A social-media versus review split would confound register with platform. Combined cues remain exploratory. |
| D04 | Separate historical reproduction, documented usage, and raw input. Average Nuansa probabilities after alignment. | The original baseline script uses raw inputs. Individual cards document preprocessing. Mixing protocols would change the comparison. |
| D05 | Defer fieldwork and compute commitments. | [Access checks](../docs/research/feasibility.md) establish metadata availability only. The [protocol](../docs/research/protocol.md) lists deadlines for unresolved decisions. |

Record amendments as new entries. A change after viewing test outcomes makes the affected comparison exploratory until independently confirmed.

## 2026-12-15 · Stage 1 closeout · v0.2

Previous design: v0.1, commit `16325ea`. Evidence: the researcher's staffing and server update. No project model outputs were available. C1–C3, the planned populations, and the analysis rules are unchanged.

| ID | Decision | Reason and consequence |
| --- | --- | --- |
| D06 | Plan an Indonesian annotation trial first. | Native speakers are available for recruitment. One potential Javanese reviewer and online Sundanese references do not establish independent regional validation. Apply the [language-specific requirements](../docs/research/feasibility.md#fieldwork) before scoring new cases. |
| D07 | Plan remote runs for one 12 GB GPU per job. | The researcher reports two RTX 3060 devices. Verify memory and scheduling on the server before Stage 3. Measure training feasibility in development pilots. |
| D08 | Close the design review and proceed to synthetic harness work. | The resource review resolves planning questions. [Later deadlines](../docs/research/protocol.md#decisions-due-before-execution) still require source permissions, assignments, and an execution freeze. |

## 2026-12-16 · D09 · Stage 4 exploratory source retrieval

After observing the [public01 linkage breakdown](experiment_log.md#p04--public01-linkage-replay--2026-12-16), the researcher proposed that edits pushed some original texts just under the matching threshold. Compare an unrestricted lexical shortlist against the unchanged 0.85 audit rule before considering semantic retrieval or a model judge. [NusaX map v1](../docs/stages/04-public-datasets.md#unmatched-family-review--nusax-map-v1) records human proposals separately. Retrieval similarity alone cannot establish derivation. No change to controlled membership or confirmatory comparisons.

## 2026-12-16 · D10 · Stage 4 supporting linkage validation

The [40-family pilot](experiment_log.md#p04bc--retrieval-and-exploratory-pilot--2026-12-16) tested whether reviewers could find a plausible source anywhere in the shortlist. To limit further manual work, test the automatic first choice on a fresh simple random sample. Use [nusax-top1-v1](../docs/stages/04-public-datasets.md#supporting-method-automatic-linkage-validation) with seed `20261216`, one draw, one completed assessment and no fitted judge. No validation answers were available when choosing the protocol.

Working hypothesis: on the fixed 438-family population, the highest eligible lexical match disagrees with a blinded human choice in fewer than 5% of families. The competing explanation is that similar templates or entity substitutions make the first candidate misleading even when a better source is in the shortlist. Test at one-sided 5% significance using the predeclared zero-disagreement rule. This is supporting quality control, outside C1–C3. Retain `public-v1` as the reference. Incorporation of proposed links, unresolved transfers and any change to the freeze criteria require a separate recorded decision.

## 2026-12-16 · D11 · Conservative exclusion and IndoLEM

The researcher selected conservative exclusion over dataset-level isolation. Isolation would remove SmSA supervision from Track B. The [blinded review](experiment_log.md#p04d--blinded-top-1-validation--2026-12-16) failed the automatic acceptance rule. The later unblinded endorsement does not change that verdict.

[Public-v2](../docs/stages/04-public-datasets.md#conservative-exclusion-public-v2) preserves the official partitions and the `public01` reference. A pending pair or unresolved family may remain only if its entire affected group or groups are absent from controlled splits. Require exact replay of both protocols and the SmSA supervision IDs. This prioritizes overlap control over coverage. Report the loss and selection bias, especially for NusaX. No new links follow from the pilot or validation.

Include [IndoLEM fold 0](../docs/stages/04-public-datasets.md#indolem-fold-0) as a supplementary mixed-domain binary reference for Release 1. Keep the original five-fold benchmark distinct. Require upstream permission for both components. If unavailable, report the blocker. Neither decision changes C1–C3 or the model roster.

## 2026-12-16 · D12 · Evidence-constrained pragmatic interpretation

The researcher provisionally adopted [Annotation Protocol v0.1](../docs/stages/05-independent-benchmark.md#annotation-protocol-v01). A polarity judgment may rely on pragmatic meaning when identifiable language in the supplied comment clearly favors it. An unfavorable event alone does not imply dissatisfaction. Require a quote and explanation for implicit polarity. Use `neutral` for non-evaluative communication and `indeterminate` for unresolved readings. The latter is a review outcome, not a fourth prediction class.

Restricting sentiment to explicit language risks excluding the complaints studied in C3. Unconstrained inference risks importing an imagined situation. The [guide trial](experiment_log.md#p05a--annotation-guide-trial--planned-2026-12-16) will examine reproducibility before the guide is frozen. No discussion label is gold. The primary task and C1–C3 remain unchanged.

## 2026-12-16 · D13 · Public sources before new curation

The researcher prioritized available public datasets before curating new natural comments. Reuse the pinned [SmSA source](../docs/stages/04-public-datasets.md#integration-order) already audited in `public01`. The Hugging Face configuration references the same upstream file paths on a moving branch. A second extraction would not provide independent evidence. Preserve the four-source freeze requirements and review outstanding permissions on 2026-12-23.

Continue the existing guide trial. Defer new natural collection. Public results and synthetic trial responses cannot replace the independent sample for C1. No benchmark size or hypothesis changes.

## 2026-12-16 · D14 · Evidence for public dataset use

The [source review](../docs/stages/04-public-datasets.md#research-use-evidence) identifies CC BY-SA 4.0 for NusaX-Senti and CC BY 4.0 for PRDECT-ID v1. NusaCrowd names CC BY-SA 4.0 for SmSA, but the scope for controlled supervision still needs confirmation. IndoLEM requires evidence for Twitter and hotel reviews separately. Public hosting and academic purpose alone do not settle either question.

Bind the existing SmSA supervision requirement to the full `public-v2` audit alongside the IndoLEM record. Replacing either decision or its evidence requires a fresh review. Limit active permission research to the agreed window, 2026-12-17 through 2026-12-23. If IndoLEM remains unresolved, request an explicit decision on deferral before amending the four-source requirement. Keep `public01` and the overlap policy intact.

## 2026-12-16 · D15 · Stage 5 methodology

The researcher adopted [F1](../docs/stages/05-independent-benchmark.md#freeze-sequence) under protocol v0.2 and D12–D14 while the [guide trial](experiment_log.md#p05a--annotation-guide-trial--planned-2026-12-16) was underway. No reviewer responses or benchmark predictions informed this decision.

Screen existing natural corpora for permission, provenance, independent sampling and overlap before reannotation. Preserve the five-domain C1 weighting. Use complete six-text scenarios for C2 and C3, with genuine praise outside the contrasts. Count independent groups and budget rejected attempts. The illustrative text total and a fixed kappa cutoff cannot establish readiness.

The guide trial informs the evidence review and workload. Plan precision from declared assumptions or separate feasibility evidence. Record the final guide, sample sizes, support requirements and achieved coverage at the later freezes. C1–C3 and the four-source Stage 4 requirement still apply.

F1 file identities (`git hash-object <path>` from the repository root):

| Document | Git blob |
| --- | --- |
| [Stage 5 workflow and exclusions](../docs/stages/05-independent-benchmark.md) | `7ceeaadfaca77c52209eb809114a08386750ff34` |
| [Natural acquisition](../docs/stages/05-natural-acquisition.md) | `1f3bbd18e1636fc5046af434709682db75b40664` |
| [Diagnostic construction](../docs/stages/05-diagnostic-construction.md) | `ea7c32c79ef2f47bb965ce7fe025dabee27e49ea` |
| [Quality and sizing](../docs/stages/05-quality-statistics.md) | `432114a367e4c1b3ebec6a16b28cf6baa18210ff` |
| [Evaluation protocol](../docs/research/protocol.md) | `3940c32fb0282f6067979ac0e96440f7da6731ee` |

## 2026-12-16 · D16 · Three-source preparation

The researcher accepted the [documented SmSA evidence](../docs/stages/04-public-datasets.md#research-use-evidence) for internal research preparation and requested that work proceed while awaiting IndoLEM's reply. Use the cached three-class IndoNLU release, NusaX-Senti and PRDECT-ID v1. This is a study decision, not a new statement from the rights holder.

Check the [three-source run](../scripts/README.md#three-source-preparation) against `public01` under the original input identity, then apply `public-v2` with no imported decisions. Keep all three-source counts provisional. The four-source requirement, private supervision record, independent Stage 5 checks and 2026-12-23 review still apply.

## 2026-12-16 · D17 · IndoLEM fold 0 integration

The researcher confirmed that the licensing is acceptable for this study and requested integration. Proceed with the [original IndoLEM sentiment fold](../docs/stages/04-public-datasets.md#indolem-fold-0) for private overlap checks and supplementary binary test evaluation. Treat SEACrowd's license field as catalog metadata. This decision records the researcher's assessment; no new statement from the original authors was supplied.

Keep the [D14](#2026-12-16--d14--evidence-for-public-dataset-use) evidence requirements. Record the basis for Twitter and hotel reviews privately alongside the original file hashes and mapping. [Compare the four-source audit](../scripts/README.md#audit-all-four-sources) with the verified `prep01` run before reviewing a freeze. Use the same three cached inputs and leave all near matches pending for this comparison. Only SmSA supplies controlled supervision.

## 2026-12-19 · D18 · Provisional P05a labels with one human reviewer

The researcher requested a private working freeze while reviewer A is pending.
At rule selection, B's export had passed validation and the Astra and Sol exports
had been frozen. No agreement statistics or individual votes were used to choose
the rule. This exploratory snapshot is separate from [D15](#2026-12-16--d15--stage-5-methodology).

For each synthetic trial item, accept B's positive, neutral or negative response
only if at least one model agrees. The two related models may share errors, so
their votes alone cannot override B. Retain all three votes and every unresolved
item, including any `indeterminate` response by B. Freeze sentiment only.

Use this snapshot for private workflow development. Keep it hidden from the
reviewers and adjudicator until human adjudication is verified. Do not score
contributors against their own votes or use these labels to estimate human
reliability. F2 and F5 retain their original requirements. The trial and its
scenario families remain excluded from the benchmark.

## 2026-12-20 · D19 · Additional source review

The researcher confirmed that the permissions are acceptable for continuing
the study. Apply the existing scope: private university research, with public
code and permitted aggregates. Record this as the researcher's assessment.
No new third-party grant or institutional decision accompanied it.

Continue [Stage 4 extension preparation](../docs/stages/04-extensions.md)
and the [Stage 5 source review](../docs/stages/05-source-eligibility.md).
Use published terms as evidence where they cover the proposed use. Record
the applicable terms, restrictions and remaining gaps privately by revision.
Do not infer permission to redistribute comments. Keep the [F1 checks](../docs/stages/05-natural-acquisition.md#screen-a-corpus-revision)
for reviewer access, reannotation, privacy, sampling and independence.
The decision changes no source membership, benchmark freeze or compute budget.

## 2026-12-20 · D20 · Question forms and label-space compatibility

The [public replay](experiment_log.md#layers-a-and-b--automatic-replay--2026-12-20)
showed that forcing polarity changed scores substantially on IndoLEM comments
containing `?`. Preserve unrestricted binary scoring as the reference and
polarity-only scoring as a sensitivity analysis. Freeze marker membership
and any independent readings before [offline scoring](../docs/stages/04-two-stage.md).
Keep original labels and adjudicated judgments separate. Distinguish neutral
sentiment from insufficient context.

This exploratory RQ3/RQ4 follow-up uses the three v0 classifiers. Defer length
and contrast mechanisms. Record the expanded Track A and Track B candidates
separately. The roster grants no permission for inference, training or human
review. Preserve `frozen01`, the four-source requirement, independent Stage 5
annotation, C1–C3 and the primary endpoint in protocol v0.2.

## 2026-12-22 · D21 · Indonesian guide approval

The researcher approved the [Indonesian guide v0.1](../docs/stages/05-annotation-id.md)
unchanged at `54beac125c6e4636eb92d5fd84e6802f6421f9d0`. This closes F2 for
Indonesian under [D15](#2026-12-16--d15--stage-5-methodology). The researcher
confirmed that both independent trial annotators are available for the main
round. The researcher will continue as the separate adjudicator.

The researcher judged the differences occasional and most explanations
reasonable. The [verified trial](experiment_log.md#p05a--f2-closeout--2026-12-22)
identified no recurring evidence issue requiring a rule change. Retain v0.1
without a retest. Test any future change that could affect labeling or
eligibility on fresh items before adoption. Exclude all trial families.

F3 must establish hours, institutional and source permissions, independent
diagnostic validation capacity, precision and allocation. Complete F4 before
benchmark annotation. The decision leaves C1–C3 and their status unchanged.

## 2026-12-22 · D22 · Two independent human readings for F3

The researcher chose to budget two independent human judgments for every
submission. The researcher will adjudicate disagreements. The
[exploratory AI comparison](experiment_log.md#p05a--f3-staffing-evidence--2026-12-22)
did not justify waiving the second reading. [D18](#2026-12-19--d18--provisional-p05a-labels-with-one-human-reviewer)
remains confined to the trial. Keep model outputs out of sampling and
review. Do not send private benchmark comments to external judges.

The [P05f plan](f3_plan.md) compares candidate sizes under the existing
protocol. Sample sizes, support floors, time commitments and permissions
remain provisional. This decision preserves D21 and the C1–C3 family.

## 2026-12-26 · D23 · Phase A with no annotation capacity

The researcher reports that nobody is available to annotate now. Request
**zero annotation hours**. This supersedes the availability reported in
[D21](#2026-12-22--d21--indonesian-guide-approval). The approved guide
and [D22](#2026-12-22--d22--two-independent-human-readings-for-f3) still apply.

Phase A prioritizes the [IGAR v3 documentation review](../docs/stages/05-source-eligibility.md#igar-v3-review)
for natural app reviews. Defer other source acquisition, scraping, new collection,
diagnostic construction and optional human reviews. Keep writing from the
[completed public comparisons](../docs/stages/09-publication.md#what-the-public-results-support).
The public results and provisional sampling screens were known at this decision.

This changes the order of work. The [confirmatory family](../docs/research/protocol.md#planned-analysis)
still requires all five domains for C1 and validated scenarios for C2 and C3.
IGAR alone cannot answer C1. Any separate app-only analysis needs its own
proposal and approval. No source access, allocation, margins, freeze, new run
or publication was approved. Revisit [F3](../docs/stages/05-f3-design.md)
when staffing and permission evidence change.

## 2026-12-26 · D24 · IGAR authorization and archive verification

The researcher confirmed that dataset authorization is complete and supplied
the IGAR archive. This updates the access status in [D23](#2026-12-26--d23--phase-a-with-no-annotation-capacity).
The confirmation is researcher-reported. Keep the grant, institutional terms,
permitted uses and retention conditions in the private revision register.
No new permission request is planned.

The [integrity check](../docs/stages/05-source-eligibility.md#igar-v3-review)
matched all five files to the publisher's v3 manifest. No review text was
parsed. File identity does not establish sampling coverage or independence.
Keep IGAR out of the existing public results. C1 still requires five domains,
and the two-reader requirement remains in force. No annotation, transfer,
redistribution or experiment was requested.

## 2026-12-26 · D25 · Early findings for the blog

The researcher prioritized a personal blog post using the completed public
results. This changes the order of work in [D23](#2026-12-26--d23--phase-a-with-no-annotation-capacity).
Defer IGAR feasibility work and independent sampling. Preserve [D24](#2026-12-26--d24--igar-authorization-and-archive-verification)
and the requirements for the independent benchmark.

The [post](public_blog.md) describes the observed change in model order on
IndoLEM fold 0, the small gaps on PRDECT-ID and the inconclusive Nuansa
ensemble lead. Both tracks were known and the encoder pair was selected
after inspection. Keep these findings exploratory. The [protocol](../docs/research/protocol.md#planned-analysis),
C1–C3 and release criteria are unchanged. Preparing the post authorizes
neither new experiments nor publication.

## Entry template

```text
Date and decision ID:
Stage and research question:
Previous protocol revision:
Evidence available at decision time:
Decision and alternatives considered:
Reason:
Affected comparisons and artifacts:
Effect on confirmatory or exploratory status:
New revision and effective date:
```
