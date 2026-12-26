# V2 proposal: a centralized Indonesian sentiment benchmark

**Question.** Which models perform best on each public benchmark, and when does the choice change with the dataset, scoring rule, or overlap policy?

Build one catalog and a set of comparable score tables. A reader should be able to pick a task, see which models covered the same examples, and trace each score to its source.
Report source-specific results. The suite cannot establish a universal winner or performance on fresh comments.

**Design revision `public-v2-draft-1` · 2026-12-26.** This is a proposal, not an executable configuration or a run approval.
V2 and [deferred V3](v3-roadmap.md) organize the work. The [release criteria](../roadmap.md#release-criteria), [protocol v0.2](protocol.md), and [decisions](../../research/decisions.md) retain their existing meaning.
Completing the public suite alone leaves the independent release criteria open.

## Evidence already available

The [Track A tables](../../research/track_a_v1_tables.md) and [Track B tables](../../research/track_b_public_v1_tables.md) cover four public sources under official and overlap-controlled conditions.
On [IndoLEM fold 0](../../research/track_b_public_v1_tables.md#exploratory-binary-gaps-indobertweet-minus-nusabert), NusaBERT led under unrestricted output. IndoBERTweet led under forced polarity in all three seeds.
Both PRDECT-ID gaps were within seed noise. The pair was selected after inspecting ranks.
The intervals describe individual gaps. They cannot supply an interval for the change between rules.

## Catalog and frozen baselines

Start with the [four-source freeze](../stages/04-public-datasets.md). Keep `public02`, `frozen01`, and the existing `public-v2` overlap policy unchanged.
Use one catalog entry per source revision. Link mirrors, translations, and processed variants to their parent.

| Source | Evaluation population | Label space and limit |
| --- | --- | --- |
| SmSA | IndoNLU test split | Three classes. Controlled training and validation remain separate. |
| NusaX-Senti | Parallel test split, by language | Three classes. Keep translations linked to SmSA originals. Report pooled and equal-language summaries separately. |
| IndoLEM | Fold 0 test only | Binary. The mixed Twitter and hotel sample cannot identify separate domain effects or a five-fold mean. |
| PRDECT-ID | Full corpus in the evaluation role | Binary sentiment. The corpus has no designated unseen test split. |

For each source, retain the original valid partition and show its controlled counterpart separately.
Compare models within track, task, population, language, and scoring rule. Never average unrelated tasks into a leaderboard.

| Track | Frozen roster and baseline | Reproduction record |
| --- | --- | --- |
| A: released systems | A01 Nuansa Base is the reference for Large, their equal-weight ensemble, Cardiff, mdhugol, and Indonesian RoBERTa. Preserve documented preprocessing and exposure notes. | [Track A plan](../../research/track_a_v1.md), [reference suite](../../configs/benchmarks/reference-v0.yaml), and [run record](../../research/experiment_log.md#public-track-a-v1--2026-12-20) at `19e2b39`. Inference seed `42`. |
| B: controlled adaptation | B01 word and character TF-IDF is the reference. Include B00 majority and all seven encoders: IndoBERT, IndoBERTweet, NusaBERT, XLM-R, ModernBERT, mmBERT, and SEA-LION ModernBERT. | [Track B plan](../../research/track_b_public_v1.md), [public config](../../configs/benchmarks/track-b-public.toml), and [run record](../../research/experiment_log.md#track-b-public-evaluation--results-2026-12-20) at `31b2722`. Controlled SmSA supervision, encoder seeds `13`, `37`, `71`, one fit per classical baseline. |

### Adding public sources

Use the [candidate review](benchmark-expansion.md#candidate-datasets) as the initial inventory. Record the search sources, terms, cutoff date, revisions, and reasons for inclusion, exclusion, or pending status.
Search coverage beyond this inventory remains unknown. Claim coverage only for the cataloged revisions.

- Prioritize documented sentence-level polarity tasks. Indonglish needs reuse rights and original wording. ID-SMSA v3 needs target verification and one observation per original tweet. Keep finance separate.
- Record how labels were obtained. Flag processed mobile reviews, rating-derived labels, and automatically assigned labels. Keep target-specific tasks and single-class challenges in separate supplementary tables. Preserve unavailable Nuansa inventories as unreplicated.
- Before importing any candidate, verify permitted use, privacy, split origin, label mapping, and grouping. [Screen related examples](benchmark-expansion.md#duplicate-and-task-audit-against-the-four-frozen-sources) against all original partitions and candidates. Quarantine unresolved groups.
- Add approved sources through separate evaluation-only manifests. Never expand the frozen training pool. The current [extension adapters](../stages/04-extensions.md) cover invented inputs only. Pending sources need no placeholder scores.

## Four proposed experiments

These are descriptive comparisons. The predictions below are exploratory because the V1 results are known.
Define `gap` as the first model's macro-F1 minus the second's, in the same order throughout.
For E2 through E4, focus on IndoBERTweet minus NusaBERT in Track B and the Nuansa ensemble minus Large in Track A. Report the complete roster in E1.

| Experiment | Target and reference | Prediction and discriminating check |
| --- | --- | --- |
| **E1. Unified evaluation** | Report each system's macro-F1 and gap against its track baseline on each eligible split. | On SmSA, expect the ensemble to beat Base and IndoBERTweet to beat TF-IDF. Truncation could change the ordering. Compare full coverage with the common untruncated rows. A stable gap weakens that explanation. |
| **E2. Ranking stability** | Compare unrounded ranks and `gap(PRDECT-ID) - gap(IndoLEM)` under the same unrestricted binary rule. Start with official populations. | Expect a smaller NusaBERT lead on PRDECT-ID. Class mix could explain the change. Compare within-class errors and, as a sensitivity check, recompute macro-F1 with equal gold-class weights on each source. Persistence weakens a class-mix-only account. |
| **E3. Scoring sensitivity** | On identical binary examples and scores, compute `gap(forced polarity) - gap(unrestricted)` per source. Unrestricted output counts neutral as a miss. Forced output takes the higher polarity score. | Expect a positive shift for the encoder pair on IndoLEM. More neutral decisions alone need not help. Report neutral rates and correct versus wrong forced choices by gold class. A zero or negative shift challenges the prediction. |
| **E4. Overlap sensitivity** | Hold fits and scoring fixed. Report `gap(controlled) - gap(official)` and the retained rows, source groups, and class counts for each source. | Expect wider intervals after heavy exclusions, especially on NusaX. A more homogeneous retained sample could offset the loss of groups. Check widths and class support. On shared rows, identical inputs, labels, and rules must reproduce the same scores. A mismatch blocks interpretation. |

E2 and E4 compare different populations. A change in gap counts as a rank reversal only if the sign changes.
Selection alone can move a score. E4 cannot establish the causal effect of training exposure.
E3 isolates the scoring rule on the observed examples. It cannot explain human intent or establish annotation errors.

## Comparison and uncertainty

- Weight each eligible row equally within its population. Use fixed task labels and the [existing tie and missing-class rules](protocol.md#planned-analysis). Report coverage, support, confusion matrices, truncation, and failures. Withhold incomplete rankings and macro-F1 with a missing gold class.
- Compute the metric per fit before averaging encoder seeds. Report each seed and the sample SD of paired seed gaps separately. With a single-fit baseline, hold that fit fixed. Use unrounded scores and equal ranks for ties.
- For an authorized analysis, use 10,000 paired connected-group bootstrap draws with seed `20261215`. Recompute macro-F1, gaps, and changes inside each draw. Share draws across models, seeds, scoring rules, and linked translations.
- Draw independent sources separately for E2. Preserve shared source links where present. For E4, draw entire linked groups from the union and apply each population's membership within the draw. Verify group alignment first. Never count overlapping protocols as replications.
- Report descriptive 95% percentile intervals conditional on the fitted models, independent group counts, and invalid draws. If joint group contributions or support are unavailable, leave the interval unavailable. Separate aggregate intervals cannot recover paired uncertainty.
- Treat gaps within measured seed variation or compatible with zero as noise. Sparse classes and wide intervals leave the comparison unresolved. A useful minimum difference and precision target for V2 remain **unset**. Make no equivalence or multiplicity-adjusted claims. Confirmation needs a prespecified comparison on fresh evidence.

## Resource ceiling and completion

**Current ceiling:** documentation and approved aggregates only. Zero new data acquisitions, annotation hours, training runs, inference requests, evaluation jobs, retries, or GPU-hours.
V1 allowances are spent. The V2 executable revision, search cutoff, additional eligible sources, and future compute budget remain **open**.
Before any run, record the exact script, configuration revision, source and model versions, seeds, prediction, rival, and limits in the [experiment log](../../research/experiment_log.md).
Require separate authorization. Stop on a mismatch, missing coverage, or budget exhaustion. Record deviations and results in a later revision.

- [ ] Account for each candidate and document its label origin, allowed use, exposure, and relationship to other sources.
- [ ] Link every E1 cell to its split, rule, track, fit, support, and reproducible aggregate. Separate verified V1 results from proposed additions.
- [ ] Report E2 through E4 with counterexamples and uncertainty, or state precisely which comparison lacks evidence. Do not mark an unrun analysis complete.
- [ ] Before release, verify offline replay against the [recorded procedures](../../scripts/README.md) and check attribution and permitted disclosures. Keep restricted text, identifiers, tests, predictions, and checkpoints private.

New annotation, independent sampling, and matched scenarios belong to [V3](v3-roadmap.md). Additional training, efficiency studies, and Track C remain [optional extensions](../stages/08-extensions.md).
