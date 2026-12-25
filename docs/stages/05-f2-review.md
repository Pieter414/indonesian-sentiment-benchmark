# F2 coordinator checklist for the P05a guide trial

**[F2 closed for Indonesian on 2026-12-22](../../research/decisions.md#2026-12-22--d21--indonesian-guide-approval).** This checklist was prepared on 2026-12-20. Keep it out of reviewer packets. The
[distributed Indonesian guide v0.1](05-annotation-id.md) governs the entire
trial. The ambiguities below come from reading the guide. They are questions
for the coordinator to investigate after submission. They supply no expected
labels and make no predictions about either reviewer.

## Before opening responses

- Wait for both independent final exports from **Unduh jawaban**. Confirm
  provenance and finality with the coordinator. A filename alone cannot
  establish either. Preserve the original manifest and both files offline.
- Keep the assigned packets, wording and presentation orders unchanged.
  Do not send clarifications to one reviewer during the trial. Record any
  procedural concern privately.
- Keep provisional labels, AI exports, chat transcripts and model results
  hidden from reviewers and the adjudicator. The researcher adjudicates
  separately and knows the original trial expectations. Record that limitation.
- Use the [offline commands](../../scripts/README.md#stage-5-guide-trial-analysis)
  on the authorized coordinator device only after both submissions arrive.
  If validation fails, stop. Resolve missing work with the original reviewer
  without revealing the other response. Preserve the received files.

## Record agreement first

1. Check `paired = 60`. The four-by-four table has A in rows and B in
   columns. Reconcile its margins with both reviewers' label counts. Include
   every `indeterminate` response. Record raw agreement and unweighted
   Cohen's kappa before opening the adjudication worksheet.
2. Report A negative with B neutral and the reverse separately. For each,
   report the count over all pairs and the implicit negative count over
   that direction's cases. Report explicitness agreement only where both
   chose polarity. Keep undefined rates and kappa unavailable.
3. Record each reviewer's indeterminate count, flags and active time.
   Preserve category counts for guide review. A construction category
   describes how the author wrote an item. It is never an answer key.
   Keep category and scenario links away from case decisions.

## Review possible ambiguities in v0.1

Use these questions to audit how the current rules work. Apply them to
agreements as well as disagreements. Do not infer a reader's reasoning
where the form did not require an explanation.

| Passage in v0.1 | Possible ambiguity | What to inspect privately |
| --- | --- | --- |
| “Jika penulis jelas meminta informasi, pilih netral.” The neutral definition also says “tanpa penilaian”. | A writer can genuinely seek information and express dissatisfaction in the same comment. | Identify the request and any separate evidence of the author's evaluation. Check whether a clear request obscured a supported stance. A question mark alone establishes neither. |
| “Kejadian yang merugikan belum tentu menunjukkan bahwa penulis sedang mengeluh.” | One reader may infer dissatisfaction from an adverse event alone. Another may require a negative adjective even when the wording conveys an unmet expectation. | Identify the exact words that support the expectation and the author's response to it. Check whether the rationale adds a promise, deadline or feeling absent from the text. Examine surprise, emphasis and politeness in the full sentence. |
| “Dua tafsir yang menghasilkan jawaban berbeda sama kuatnya” and “sekadar mungkin”. | A merely imaginable complaint could turn a clear neutral request into an unresolved item. An equally supported reading could also be ignored. | Record the competing sentiment readings and their textual support. Uncertainty about whether a question is rhetorical need not change sentiment if both readings convey the same stance. |
| `context_required`, `target_required`, `ambiguous` and `mixed` | A missing parent message, an unspecified target and two supported readings call for different explanations. Some comments have several issues. | State exactly what is missing and why it would change the judgment. Distinguish needing a prior turn from needing to choose an aspect. Keep overlapping flags. Check any determinate response carrying a required-context or required-target flag for a possible misunderstanding. |
| “Bila ada keduanya, pilih `explicit` jika ungkapan langsung sudah cukup ...” | A stated event can be explicit while dissatisfaction remains implicit. Quoted or ironic praise may belong to someone else or express the opposite stance. | Identify whose evaluation is explicit and whether it alone supports the chosen polarity. Record explicitness disagreements even when both chose the same sentiment. |

## Keep case decisions and guide findings separate

Use `analysis/paired.json` to check each implicit judgment against the
comment. The software checks verbatim spans. A person checks whether the
quoted evidence actually supports the rationale. Complete the separate
[evidence worksheet](../../scripts/README.md#record-the-evidence-review)
for both reviewers. A weak explanation on an agreed label belongs in the
guide review. Leave the original agreement intact.

For **label disagreements only**, edit `decision` in `adjudication.json`.
Read the whole comment, identify whose stance is at issue and consider the
strongest alternative. Quote the decisive wording and explain why it favors
the decision. Where the evidence remains balanced or essential context is
missing, record `indeterminate`, the relevant flags and the unresolved
question. Quote the passage whose interpretation is unclear. Never invent
the missing context. Keep the two initial judgments unchanged.

Verify both worksheets. Check these identities:

- Adjudications equal the off-diagonal count in the original table.
- Final unresolved cases equal agreed indeterminates plus adjudicated
  indeterminates. All four final counts sum to 60.
- Inspected implicit judgments equal A's implicit count plus B's. A pair
  may contribute twice. Issue counts can overlap.
- Explicitness notes equal both-polar pairs minus explicitness agreements.

## Record a guide decision

After verification, check whether the same issue recurs across distinct
scenarios. Related variants can repeat one problem. For each recurring
issue, record the affected rule, competing interpretations, support and
counterexamples privately. Distinguish isolated defensible differences
from systematic reliance on unsupported assumptions.

Use this outline for the coordinator's record. Share only authorized
aggregates and a decision summary in the [decision log](../../research/decisions.md#entry-template).

```text
Date, annotation lead, adjudicator, guide and analysis revisions:
Both original exports validated and pre-adjudication report preserved:
Paired counts, agreement, kappa, directional disagreements, undefined measures:
Evidence coverage, issues, explicitness and recurring interpretation problems:
Adjudicated, agreed unresolved, newly unresolved and final label counts:
Reviewer, evidence-review and adjudication times; staffing by language:
Decision by affected use: retain, revise and retest, or withhold:
Reason, proposed wording if needed, fresh retest evidence and limitations:
Approved guide revision and qualified reviewers, or outstanding F2 blockers:
```

If the request wording repeatedly causes confusion, a candidate for a
**future version** is: “Pilih netral bila penulis meminta informasi tanpa
menyampaikan penilaian. Jika ada penilaian, pertimbangkan sikap penulis
dalam keseluruhan komentar.” Test any change that could affect a label or
eligibility on fresh material. Never apply a revision retrospectively.

The [F2 decision](05-independent-benchmark.md#freeze-sequence) requires
human sign-off, resolution of material guide issues and confirmed staffing
for each language. Neither a verifier exit code nor a kappa threshold grants
approval. Exclude all trial and retest families from the benchmark. The trial
cannot estimate natural prevalence, determine sample size or test C1–C3.
