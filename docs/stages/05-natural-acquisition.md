# Stage 5: Acquire independent natural comments

[Stage 5 overview](05-independent-benchmark.md) · [Fieldwork status](../research/feasibility.md#fieldwork) · [Precision and capacity](05-quality-statistics.md#choose-a-feasible-design)

**C1 is pending.** Screen published corpus documentation first. A public corpus can supply natural comments for independent reannotation if its origin, permissions and sampling design qualify. A new annotation of a familiar source does not make the source independent.

## Screen a corpus revision

Keep one private register entry per source and revision. Record the reviewer, date, evidence for each field below, restrictions, open questions and next review date. Check upstream corpus terms separately from repository or loader licenses. Resolve permission before obtaining any comments.

| Check | Evidence required for C1 |
| --- | --- |
| Origin | Naturally occurring, human-authored Indonesian comments. Identify platform, collection window, acquisition method, original collector, revision and any filtering or rewriting. Exclude generated, translated and elicited examples. |
| Authorization | Written terms covering the proposed research, reannotation by the assigned reviewers, storage, evaluation and permitted reporting. Record institutional requirements, retention deadline, deletion terms and redistribution restrictions separately. |
| Task | The original comment is available as a unit for sentence-level author sentiment. No rating, supplied aspect, thread context or prior label is needed as input. Retain questions and factual statements. |
| Sampling frame | Document which comments could enter, how they were selected, domain coverage, language mix and available thread or source links. A polarity-only or rating-selected subset cannot recover the natural class mix. |
| Independence | Trace upstream collections, mirrors, translations and derivatives. Check supervised use, development and prior evaluation against the [public sources and exposure matrix](04-public-datasets.md#released-system-exposure). |
| Privacy | The authorized workflow can remove unnecessary identifiers, protect source links and preserve the cues needed for judgment. Record what may leave private storage, including whether excerpts are permitted. |

Assign one disposition. **Pending** means evidence is missing. **Ineligible** means the source fails a requirement such as authorization or authenticity. **Supplementary only** means permitted material can support a named descriptive analysis but cannot support C1. **Eligible** requires all checks and a recorded review of the authorized frame. Only eligible revisions enter the draw. Recheck a changed revision.

SmSA supplies supervision. SmSA, NusaX, PRDECT-ID and IndoLEM remain public references, including repackaged copies. Record reported model exposure separately from verified item overlap. Unknown pretraining exposure remains a limitation. Document any system-specific restriction on an independence claim.

## Define the sampling frame

Use the authorized collection as the population, subject to the recorded coverage limits. Assign one primary domain before sampling. Use documented channel and topic metadata, then the subject of the comment if needed. For overlaps, use the first applicable row below. Record secondary tags separately.

| Priority | Domain | Assignment rule |
| --- | --- | --- |
| 1 | Delivery and customer service | Fulfilment, returns, refunds or support interactions, including those in a review |
| 2 | Buyer interactions | Other buyer and seller exchanges about availability, ordering or transactions |
| 3 | App and service reviews | Use of an app or service, including functionality and reliability |
| 4 | Product reviews | Product properties and ownership experiences |
| 5 | General social media | Other in-scope public social discussion outside the above contexts |

Resolve uncertain assignments before the draw. Record out-of-scope items separately. General social media requires positive evidence of that setting. Do not use it for missing provenance.

1. On the authorized server, fingerprint each input revision. Keep opaque comment IDs, source and thread keys, collection window, domain, product category where applicable and language tags privately. Document missing linkage fields and whether grouping remains defensible.
2. Remove identifiers using a single recorded policy. Preserve spelling, punctuation, emoji and evaluative cues. Exclude text that cannot be made safe without changing the judgment. Reviewers and models receive the same resulting text.
3. Apply the [Stage 4 matching rules](04-public-datasets.md#audit-related-examples) within the frame and against all authorized training, development and evaluation partitions, including official rows omitted from controlled splits. Compare source IDs, exact and normalized text, near matches and known derivatives. Check guide, discussion, trial and feasibility families too.
4. Collapse repeated exports of the same comment to one stable record. Keep genuinely distinct linked comments grouped. Join accepted links, threads, translations and derivatives transitively, including across domains. Exclude the entire candidate component for a prohibited link. Quarantine all candidate components touched by unresolved matches. Do not change public split membership to admit a candidate.
5. Record match decisions and attrition. If a required comparison is unavailable, leave independence pending. Recheck against the verified four-source freeze and the diagnostic inventory before accepting the private benchmark.

## Draw and replace comments

At [F3](05-independent-benchmark.md#freeze-sequence), record the eligible frame fingerprint, per-domain submission budgets, reserve limits, random generator and version, seeds and stable ordering rule. Set budgets from the [precision study](05-quality-statistics.md#plan-sample-size), allowing for annotation losses. Keep whole groups separate from development and any reserved holdout before sampling.

Within each domain, sort unique opaque IDs and apply a seeded random permutation. Take the planned prefix without replacement. Keep the following IDs in order as the bounded reserve. Sample comments, not threads. Preserve group IDs for inference even if a thread contributes several comments. Hide original labels, ratings and predictions throughout selection and review. Do not balance sentiment classes.

| Event | Action |
| --- | --- |
| A selected record fails a documented eligibility check before the inventory freeze | Remove all affected records, skip blocked reserve IDs and take the next eligible ID from the same domain for each vacancy. Log original rank, reason and replacement rank. |
| The reserve runs out | Record the shortfall. Reassess support before proceeding. Never borrow another domain or redraw with a new seed. |
| A response is missing | Obtain a complete independent submission before analysis. Missing work is not an exclusion. |
| Adjudication excludes an item, or a class is sparse | Report the loss. Do not replace after reviewing answers or recruit by label. Apply the frozen support rules. |
| A late permission or linkage issue affects a frozen item | Stop use, quarantine the affected groups and follow the [amendment procedure](05-independent-benchmark.md#freeze-sequence). |

## Report the achieved population

Report each step by source and domain. Reconcile totals by unique ID using the [primary exclusion reasons](05-independent-benchmark.md#exclusion-record). A cross-domain group counts once in the overall group total. Report restrictions and coverage gaps with the results.

| Step | Counts to reconcile |
| --- | --- |
| Frame | Unique candidate comments less pre-draw removals and holdout reservations equals the eligible frame. Report duplicate exports separately. |
| Draw | Initial draw plus reserve selections less withdrawals before F4 equals the submitted inventory. Report skipped reserve IDs separately. |
| Review | Submitted comments less exclusions after F4 equals the sum of retained class counts. Report distinct retained groups overall and by class. |

For each retained row in domain `d`, use weight `1 / (5 × n_d)`, where `n_d` is the retained count in that domain. Pool the weighted confusion counts, then compute three-class macro-F1. Averaging five separate F1 scores gives a different quantity. Recalculate weights on every group bootstrap draw.

This estimates performance on an equal mixture of the five eligible domains, not platform prevalence. Withhold C1 if a planned domain or a gold class overall is absent, independence is unresolved or the frozen support requirements fail. Report supported descriptive metrics with denominators.
