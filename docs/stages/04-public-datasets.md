# Stage 4: Integrate public datasets and audit overlap

[Previous: correctness](03-correctness.md) · [Roadmap](../roadmap.md) · [Next: independent benchmark](05-independent-benchmark.md)

**[Complete · 2026-12-16](../../research/experiment_log.md#p04e--stage-4-closeout--2026-12-16).** The private `frozen01` run reproduced `public02` at `fe41a7c`. Track B uses 10,520 controlled SmSA training examples and 1,252 validation examples. Both splits validated without additional exclusions.

Open the [offline dashboard](04-audit.html) in a browser. It starts with synthetic examples. Choose **Open summary** to inspect a [remote audit](../../scripts/README.md#stage-4-public-audit), then expand a split to see its class counts, groups and removals. Only the split list changes when you filter by dataset.

**[Three-source preparation passed](../../research/experiment_log.md#p04f--prep01-verified--2026-12-16).** The [server replay](../../scripts/README.md#three-source-preparation) verified the `public01` inputs and both `public-v2` manifests for SmSA, NusaX and PRDECT-ID. Adding IndoLEM can connect groups across sources and change which examples survive. The [blinded check and follow-up](../../research/experiment_log.md#p04d-follow-up--2026-12-16) did not authorize automatic NusaX assignments.

**[Four-source audit passed](../../research/experiment_log.md#p04e--public02-verified--2026-12-16).** Adding IndoLEM fold 0 removed one SmSA training example from `prep01`. The other six earlier splits retained the same IDs. Preserve the [reviewed and frozen runs](../../scripts/README.md#review-and-freeze) for replay.

Preserve each source's task definition. Maintain an official protocol for published conditions and an overlap-controlled protocol for transfer claims.

## Integration order

| Source | Task | Use and constraint |
| --- | --- | --- |
| [IndoNLU SmSA](https://huggingface.co/datasets/indonlp/indonlu) | Three classes | Shared training, development, and public evaluation. Preserve the official split as a reference. |
| [NusaX-Senti](https://github.com/IndoNLP/nusax) | Three classes | Parallel regional-language evaluation. Link translations to SmSA sources. |
| [PRDECT-ID](https://data.mendeley.com/datasets/574v66hf2v/1) | Binary sentiment | Product reviews. Keep emotion labels separate. |
| [IndoLEM sentiment](https://github.com/indolem/indolem/blob/777fdc680cfa85243f08e60045e3d34ca49756ed/sentiment/README.md) | Binary sentiment | Mixed Twitter and hotel reviews. Evaluate fold 0 separately from PRDECT-ID. |
| [Original Nuansa evaluation sets](https://git.rasyidanaf.com/0xrsydn/nuansa/src/branch/main/docs/BENCHMARK_REPORT.md) | Varies by set | Reproduce only when authorized files and the exact protocol are available. Otherwise mark unreplicated. |

See the [Nuansa reproduction review](../research/benchmark-expansion.md#nuansa-evaluation-suite) and [candidate dataset audit](../research/benchmark-expansion.md#candidate-datasets) before proposing additions. The four-source freeze stays unchanged.

Exercise the [optional adapters](04-extensions.md) on synthetic inputs. They use separate evaluation inventories and cannot add supervision to `frozen01`.

For each source, record its revision, license, split origin, class counts, group counts, fields, and permitted uses. Label reconstructed splits separately.

The [source contracts](../../src/sentbench/datasets/public.py) pin the raw repositories separately from the [Hub metadata revisions](../../manifests/public/stage1-candidates.toml). Confirm the [corpus terms](../research/feasibility.md#public-sources) and authorized input fingerprints before freezing. A cached file's checksum establishes its identity across runs, not its provenance.

The [Hugging Face `smsa` loader](https://huggingface.co/datasets/indonlp/indonlu/blob/939bfb4e87cd0f4f717f4222ec19c55cdc302982/indonlu.py) points to the IndoNLU `train_preprocess.tsv`, `valid_preprocess.tsv` and `test_preprocess.tsv` files on `master`. The [existing audit](../../research/experiment_log.md#p04--public01-retry-completed-freeze-blocked--2026-12-16) used the same paths at commit `ce728f6926a36174b9923dfe49d6a6839b6e9bb7`. Reuse the pinned inputs and verify their hashes rather than fetching the moving branch or counting a second copy as independent. Historical `public-v1` snapshots retain the old license string for replay.

| Source | Input and mapping | Reference check |
| --- | --- | --- |
| [SmSA](https://huggingface.co/datasets/indonlp/indonlu/blob/939bfb4e87cd0f4f717f4222ec19c55cdc302982/README.md) | Headerless text and sentiment TSV. Named labels or 0/1/2 = positive/neutral/negative. | Train, validation and test sizes from the card. Original reuse terms still need confirmation. |
| [NusaX](https://huggingface.co/datasets/indonlp/NusaX-senti/blob/a450ba4b1b6d2216c3674d3e576b2e85ce729add/NusaX-senti.py) | CSV `id,text,label`; 0/1/2 = negative/neutral/positive. Require a consistent parallel ID within each split. | Check the expected 500/100/400 per language across all 12 languages. Validate ID alignment on the server before accepting groups. |
| [PRDECT-ID](https://doi.org/10.17632/574v66hf2v.1) | `Customer Review` and `Sentiment` only. Ignore emotion and ratings. | Check the Mendeley v1 file SHA-256. Use `test` as an evaluation role for the **full corpus**, not a published split or an unseen holdout. |
| [IndoLEM](#indolem-fold-0) | Original fold 0 CSVs, `sentence,sentiment`. Expected `0` negative and `1` positive. | Check permission for both components, provenance, split-specific hashes, sizes and mapping. |

The `official` manifest preserves valid rows in the supplied partitions and records their origins. Invalid rows count separately. Binary evaluation uses [unrestricted output first, polarity-only second](../research/protocol.md#binary-protocols). Original Nuansa sets remain **unreplicated**.

### SmSA provenance

[Wilie et al. (2020), §3.1.1 and Table 1, p. 845](https://aclanthology.org/2020.aacl-main.85.pdf#page=3) explicitly attribute SmSA to [Purwarianti and Crisdayanti (2019), §IV.A and Table I](https://arxiv.org/pdf/2009.05720). Cite both: the earlier paper for the source corpus and IndoNLU for the benchmark release used here.

The earlier paper reports a **binary** experiment with 10,981 training and 412 test documents. IndoNLU reports **positive, neutral and negative** labels with 11,000 training, 1,260 validation and 500 test examples. The papers do not establish which rows coincide or how the neutral examples entered the benchmark. Preserve the pinned IndoNLU splits. Do not infer identical files, directly compare the two experiments' scores or treat the earlier corpus as independent evaluation material. The citation establishes provenance, not a license for supervised reuse.

### Research use evidence

Scope: university research, private processing, public code and aggregate reports. SmSA alone supplies controlled training and development examples. Keep source text, row-level outputs and permission correspondence private.

| Dataset | Evidence checked 2026-12-16 | Decision for this study |
| --- | --- | --- |
| SmSA | The [IndoNLP NusaCrowd loader](https://github.com/IndoNLP/nusa-crowd/blob/f3768bedf1038067080adf8bbc0a304c2ced2d96/nusacrowd/nusa_datasets/smsa/smsa.py#L45-L50) names CC BY-SA 4.0 for SmSA and references all three original paths. The IndoNLU Hub card lists MIT. [PR 37](https://github.com/IndoNLP/indonlu/pull/37) changed the [repository license](https://github.com/IndoNLP/indonlu/blob/ce728f6926a36174b9923dfe49d6a6839b6e9bb7/LICENSE) to Apache-2.0. | The researcher accepted the dataset-specific evidence for internal research preparation. [Record the supervision decision privately](../../scripts/README.md#authorize-smsa-supervision) before the full audit. |
| NusaX-Senti | The [authors](https://github.com/IndoNLP/nusax/blob/75b0be5d982348332509f296e10d9bf9cb66d60f/README.md#license) distinguish CC BY-SA data from Apache-2.0 code. The [dataset card](https://huggingface.co/datasets/indonlp/NusaX-senti/blob/a450ba4b1b6d2216c3674d3e576b2e85ce729add/README.md) specifies [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). | License identified for parallel evaluation. Attribute the dataset and describe filtering. ShareAlike applies if sharing adapted material. |
| PRDECT-ID | The [v1 DOI record](https://api.datacite.org/dois/10.17632/574v66hf2v.1) specifies [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). | License identified for binary evaluation. Credit the creators, cite the versioned DOI, link the license and describe changes. |
| IndoLEM sentiment | The [task authors](https://github.com/indolem/indolem/issues/2#issuecomment-743939411) refer to original publications. The SEACrowd card reports CC BY-SA 4.0. | The researcher accepted internal research use under [D17](../../research/decisions.md#2026-12-16--d17--indolem-fold-0-integration). [Record the evidence for both components](../../scripts/README.md#authorize-indolem-fold-0) privately. |

Review unresolved cases on **2026-12-23**. If IndoLEM remains unresolved, bring the proposed three-source roster back to the researcher for an explicit, versioned decision before changing the protocol or freeze checks. The date grants no permission. Unresolved SmSA supervision still blocks Track B.

### IndoLEM fold 0

The [pinned task README](https://github.com/indolem/indolem/blob/777fdc680cfa85243f08e60045e3d34ca49756ed/sentiment/README.md) describes Twitter posts and hotel reviews. It reports 3,638 training, 399 development and 1,011 test sentences. These are reference sizes, not observed counts for our files. The [official baseline](https://github.com/indolem/indolem/blob/777fdc680cfa85243f08e60045e3d34ca49756ed/sentiment/baseline_NB_LR.py) averages five folds. Our supplementary binary evaluation uses only the original fold 0 test partition. Train and development enter the overlap audit, never Track B supervision. The pooled score cannot isolate Twitter performance or reproduce a five-fold mean.

The baseline reads `sentence` and `sentiment` from the original CSVs. The pinned SEACrowd loader defines [negative then positive](https://huggingface.co/datasets/SEACrowd/indolem_sentiment/blob/09de504208dd5bdb658dedf113a4af7b00334425/indolem_sentiment.py#L129) and [indexes that list using the integer label](https://huggingface.co/datasets/SEACrowd/indolem_sentiment/blob/09de504208dd5bdb658dedf113a4af7b00334425/indolem_sentiment.py#L252-L256). This supports `0` negative and `1` positive. The [card's license field](https://huggingface.co/datasets/SEACrowd/indolem_sentiment/blob/09de504208dd5bdb658dedf113a4af7b00334425/README.md) is catalog metadata, not an upstream grant for both components. Preserve original files, split-specific hashes and the private basis for use.

## Audit related examples

The [NusaX paper, section 3.2](https://aclanthology.org/2023.eacl-main.57.pdf) describes translating sampled SmSA examples. Exact Indonesian matching alone misses translated counterparts.

1. Identify exact duplicates and normalized matches without altering the text used for inference.
2. Flag near duplicates for review. Record the matching method, threshold, review decisions, and unresolved candidates.
3. Link the Indonesian NusaX source to SmSA, then propagate that source group to all translations. Include derived diagnostic variants in the group.
4. Preserve thread and pair links. Audit connected groups across training, development, and test boundaries.
5. For controlled adaptation, remove evaluation-linked groups from training and development. Recheck the boundary and record attrition by class and source.
6. Withhold confirmatory transfer claims for unresolved source links. Keep the official comparison visibly distinct.

### Audit policy `public-v1`

The [audit](../../src/sentbench/datasets/audit.py) joins exact texts and forms additional matches after Unicode NFKC, case folding and whitespace collapse. Original text stays intact. Counts of repeats are excess rows, not pair counts. For normalized strings at least 12 characters long, compare sets of consecutive three-character sequences. A Jaccard similarity (intersection size divided by union size) of at least 0.85 sends the pair to private review. This provisional high threshold favors close edits and can miss paraphrases. A small change such as negation can flip sentiment without changing the underlying source.

Use source identity to decide links, not sentiment agreement alone. An accepted match joins components; a rejection adds no edge. Pending matches quarantine both connected components. NusaX needs an Indonesian match to SmSA through text or an accepted link, consistent labels and one member per language. An unmatched family, missing translation or label conflict blocks the group. Shared thread or translation membership alone cannot establish an Indonesian text match.

The controlled protocol uses **test → validation → train** priority across all selected sources. Keep rows in the highest-priority split of each resolved component. Keep same-split repeats grouped for resampling. Optional `thread_id`, `pair_id` and shared `source_id` fields in authorized flat exports connect threads, two-member pairs and derived variants within the source. Incomplete or originally split pairs stop the build. Recheck groups, threads and pairs after removal. A zero crossing count only covers identified links.

### Conservative exclusion: `public-v2`

The [policy decision](../../research/decisions.md#2026-12-16--d11--conservative-exclusion-and-indolem) changes the freeze criteria. Keep `public01` as the `public-v1` reference. Replay uses the saved policy and applied decisions. New builds use `public-v2` and reject reviews from another policy, corpus or authorization record. The dashboard JSON format stays `sentbench-public-v1`. Read `policy.version` to identify the audit.

Use the same matching rules and split priority. Leave uncertain pairs pending. Exclude **both** connected components of each pending pair and the entire connected component of every unresolved NusaX family, including translations and linked non-NusaX rows. Neither the shortlist, the blinded review nor the unblinded corrections supply edges. Exclusion makes no claim of independence.

Before a freeze, the [membership check](../../src/sentbench/datasets/audit.py) reconstructs blocked groups from family identities and candidate endpoints. It checks that official records retain their original contents and splits, each row is retained or excluded exactly once, and the retained rows follow group priority. Each retained NusaX family must have complete language coverage, consistent labels and an Indonesian text link to a label-consistent SmSA group. Thread, pair, normalized text and source links must stay together. Pending or unresolved counts can be nonzero only when no affected group survives.

Report original and retained classes, languages, rows, connected groups and exclusions per split. The global quarantine counts use the union of affected groups. Pending and unresolved counts can overlap. Groups by class need not sum to the distinct group total. Use connected groups as resampling units, not translated rows. Unknown links may remain. Selection favors easier matches, so summarize controlled NusaX descriptively and report coverage alongside official results. Withhold unsupported class or transfer claims.

The [freeze and offline replay](../../scripts/README.md#review-and-freeze) require all four sources, complete inputs, valid rows, matching reference sizes, class support, nonempty controlled splits and a clean recorded code revision. A freeze must reproduce the reviewed run, including its decisions, before publishing the eligible SmSA train and development IDs. Verification checks the frozen run against the same inputs and its reviewed predecessor.

### Unmatched-family review · `nusax-map-v1`

The [first replay](../../research/experiment_log.md#p04--public01-linkage-replay--2026-12-16) found 521 families without an Indonesian text link or a direct pending SmSA candidate. The [mapper](../../src/sentbench/datasets/linkage.py) retrieves candidates for exactly this category. It excludes the 404 families already awaiting near-match review, the label conflict and resolved families. This is an exploratory check of the existing threshold.

1. Search all SmSA splits using the Indonesian member. Use the same normalization and character trigram sets as `public-v1`. Rank positive Jaccard scores without filtering on sentiment. Keep up to five distinct normalized texts, breaking ties lexicographically. Include any additional texts with the same nonempty sequence of letters and digits after normalization. Group duplicate normalized SmSA records together. Display a representative and preserve all matching IDs privately.
2. Count the best length-eligible score per family in `[0, .50)`, `[.50, .70)`, `[.70, .80)`, `[.80, .85)` or `[.85, 1]`. Treat no shared trigrams as zero. Separate Indonesian queries under 12 characters. The shortlist may include short texts even though the official near-match rule ignores them.
3. Compare specific events, entities, numbers, uncommon phrases and sequence of details. A polarity reversal, generic praise or shared topic alone cannot establish an original source. Use translations as secondary context. Check similarity after forming a judgment; rank is visible, gold labels are hidden.
4. Choose a plausible source group, **None shown** if none fits, or **Unsure** when ambiguous. An absent shortlist match does not prove a sentence is new. Duplicate source rows and sources selected by multiple families need adjudication.

The review is a private proposal map. It cannot change `public-v1` decisions, remove quarantines or freeze training IDs. Record a separate linkage policy and validation evidence before incorporating any proposed links. Semantic similarity could help retrieve paraphrases but cannot by itself distinguish a common topic from shared origin.

### Supporting method: automatic linkage validation

**Question.** How often does the automatic first choice disagree with a blinded Indonesian reviewer? The [pilot](../../research/experiment_log.md#p04bc--retrieval-and-exploratory-pilot--2026-12-16) allowed a choice anywhere in the shortlist. Its 39 proposals do not count as validation successes.

**Population and rule.** Replay `public01` and its original pilot. Exclude all 40 reviewed families and the remaining 43 below 0.50. The population is 438 unreviewed families: 151 in [0.50, 0.70), 160 in [0.70, 0.80) and 127 in [0.80, 0.85). For each, freeze the highest-scoring length-eligible SmSA group from `nusax-map-v1` with Jaccard at least 0.50. Break ties by normalized text. The unit is a family, even if a source group contains multiple identical normalized rows. Sentiment labels do not enter the ranking.

**Sampling and blinding.** The [implementation](../../src/sentbench/datasets/top1.py) draws 55 distinct family keys from the sorted population by simple random sampling without replacement (`random.Random(20261216).sample`). No band quotas, replacements or redraws. Within each sampled family, order candidates by a separate hash of the protocol, seed, family and candidate key. The review file contains Indonesian texts and opaque keys, omitting scores, original rank, splits and labels. Use the [reviewer](04-linkage.html) without consulting the ranked queue or assignments. Choose a unique plausible source using distinctive details; mark ambiguous cases **Unsure**.

**Exact test.** For this fixed population, a disagreement rate of at least 5% means at least `ceil(0.05 × 438) = 22` disagreements. The largest probability of zero observed disagreements under that null occurs at exactly 22. With `n` sampled families it is `C(416, n) / C(438, n)`, where `C` counts combinations. This probability is 0.051224 at 54 and 0.048289 at 55. Thus 55 is the smallest sample meeting the one-sided 0.05 threshold.

| Completed review | Interpretation and action |
| --- | --- |
| 55 agreements | Pass the supporting check for this population. Reject the null of at least 22 reviewer disagreements. |
| Any different source, **None shown** or **Unsure** | Fail the acceptance rule. Investigate discrepancies; do not assume the true rate exceeds 5% or resample until the rule passes. |
| Any pending or missing response | Incomplete. No decision. |

This test assumes consistent reviewer judgments. It measures agreement on the displayed choices, not historical proof of derivation, shortlist recall, or accuracy within individual bands. A pass does not resolve the lower-scoring families, the pending near-match queue or the label conflict. [Run and verify](../../scripts/README.md#validate-automatic-nusax-links) before considering a separate amendment to the controlled audit.

## Released-system exposure

Create a model-by-source matrix with evidence for supervision, known split overlap, and unknown exposure. The [Nuansa card](https://huggingface.co/0xrsydn/nuansa-base) reports training on SmSA, IndoLEM, PRDECT-ID, and selected NusaX languages. A familiar source alone does not prove test leakage.

**Exposure matrix · 2026-12-16.** Reported = documented supervised use. Unknown = no source-specific training evidence established. Verified overlap requires matching particular test items to authorized training records. No such match has been verified for these released systems.

| System and evidence | SmSA | NusaX | PRDECT-ID | IndoLEM | Specific evaluation-item overlap |
| --- | --- | --- | --- | --- | --- |
| [A01 Nuansa-Base](https://huggingface.co/0xrsydn/nuansa-base/blob/66f8673426f2d3375b5dd76eca32d95b8f59b7bd/README.md) | Reported train | Reported train: id, jv, su, en | Reported train | Reported train | Unknown IDs. Full PRDECT-ID evaluation includes the source of training examples. |
| [A02 Nuansa-Large](https://huggingface.co/0xrsydn/nuansa-large/blob/520f21a378a9a95ec97ee7a8a37bbce88a24c802/README.md) | Unknown | Unknown | Unknown | Unknown | Card reports pooled public training. Dataset tags and evaluation tables do not establish individual training splits. |
| [A03 ensemble](06-released-systems.md#candidate-roster) | Via A01 | Via A01 | Via A01 | Via A01 | Inherits both components' exposure. |
| [A04 CardiffNLP](https://huggingface.co/cardiffnlp/twitter-xlm-roberta-base-sentiment/blob/f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8/README.md) | Unknown | Unknown | Unknown | Unknown | Eight fine-tuning languages reported; IDs unknown. |
| [A05 mdhugol](https://huggingface.co/mdhugol/indonesia-bert-sentiment-classification/blob/80ccb4c2817cf976534ac491020a9572e5dae54f/README.md) | Reported Prosa | Unknown | Unknown | Unknown | Split IDs unknown. SmSA-derived translations may be related. |
| [A06 w11wo](https://huggingface.co/w11wo/indonesian-roberta-base-sentiment-classifier/blob/ac452dcb0f4966130bba44f4ee0013bb5d52c282/README.md) | Reported | Unknown | Unknown | Unknown | Split IDs unknown. SmSA-derived translations may be related. |

## Completion checklist

- [x] Identify dataset licenses for NusaX-Senti and PRDECT-ID v1.
- [x] Record the maintainer's confirmation of SmSA controlled supervision rights privately.
- [x] Record the maintainer's confirmation for both IndoLEM components and check the fold 0 label mapping and file hashes.
- [x] Remote validation reports class distributions, groups, invalid records, and private split fingerprints.
- [x] Official and controlled protocols have distinct manifests and audit counts.
- [x] No identified groups cross controlled boundaries.
- [x] The training-provenance matrix distinguishes known, unknown, and verified exposure.
- [x] Freeze eligible training and development IDs privately and verify the frozen run against the reviewed run before Track B.
