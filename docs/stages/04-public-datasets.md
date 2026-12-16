# Stage 4: Integrate public datasets and audit overlap

[Previous: correctness](03-correctness.md) · [Roadmap](../roadmap.md) · [Next: independent benchmark](05-independent-benchmark.md)

**In progress · 2026-12-16.** Open the [offline dashboard](04-audit.html) in a browser. It starts with synthetic examples. Choose **Open summary** to inspect a [remote audit](../../scripts/README.md#stage-4-public-audit), then expand a split to see its class counts, groups and removals. Only the split list changes when you filter by dataset.

For the unmatched NusaX families, [build a private candidate queue](../../scripts/README.md#map-unmatched-nusax-families) and open the [source reviewer](04-linkage.html) offline.

Preserve each source's task definition. Maintain an official protocol for published conditions and an overlap-controlled protocol for transfer claims.

## Integration order

| Source | Task | Use and constraint |
| --- | --- | --- |
| [IndoNLU SmSA](https://huggingface.co/datasets/indonlp/indonlu) | Three classes | Shared training, development, and public evaluation. Preserve the official split as a reference. |
| [NusaX-Senti](https://github.com/IndoNLP/nusax) | Three classes | Parallel regional-language evaluation. Link translations to SmSA sources. |
| [PRDECT-ID](https://data.mendeley.com/datasets/574v66hf2v/1) | Binary sentiment | Product reviews. Keep emotion labels separate. |
| [IndoLEM sentiment](https://huggingface.co/datasets/SEACrowd/indolem_sentiment) | Binary sentiment | Social-media transfer under a declared binary protocol. |
| [Original Nuansa evaluation sets](https://git.rasyidanaf.com/0xrsydn/nuansa/src/branch/main/docs/BENCHMARK_REPORT.md) | Varies by set | Reproduce only when authorized files and the exact protocol are available. Otherwise mark unreplicated. |

For each source, record its revision, license, split origin, class counts, group counts, fields, and permitted uses. Label reconstructed splits separately.

The [source contracts](../../src/sentbench/datasets/public.py) pin the raw repositories separately from the [Hub metadata revisions](../../manifests/public/stage1-candidates.toml). Confirm the [corpus terms](../research/feasibility.md#public-sources) and authorized input fingerprints before freezing. A cached file's checksum establishes its identity across runs, not its provenance.

| Source | Input and mapping | Reference check |
| --- | --- | --- |
| [SmSA](https://huggingface.co/datasets/indonlp/indonlu/blob/939bfb4e87cd0f4f717f4222ec19c55cdc302982/README.md) | Headerless text and sentiment TSV. Named labels or 0/1/2 = positive/neutral/negative. | Train, validation and test sizes from the card. Original reuse terms still need confirmation. |
| [NusaX](https://huggingface.co/datasets/indonlp/NusaX-senti/blob/a450ba4b1b6d2216c3674d3e576b2e85ce729add/NusaX-senti.py) | CSV `id,text,label`; 0/1/2 = negative/neutral/positive. Require a consistent parallel ID within each split. | Check the expected 500/100/400 per language across all 12 languages. Validate ID alignment on the server before accepting groups. |
| [PRDECT-ID](https://doi.org/10.17632/574v66hf2v.1) | `Customer Review` and `Sentiment` only. Ignore emotion and ratings. | Check the Mendeley v1 file SHA-256. Use `test` as an evaluation role for the **full corpus**, not a published split or an unseen holdout. |
| [IndoLEM](https://huggingface.co/datasets/SEACrowd/indolem_sentiment/blob/09de504208dd5bdb658dedf113a4af7b00334425/indolem_sentiment.py) | Authorized fold 0 export, `sentence,sentiment`; 0/1 = negative/positive. | Compare sizes to the [card](https://huggingface.co/datasets/SEACrowd/indolem_sentiment/blob/09de504208dd5bdb658dedf113a4af7b00334425/README.md). Verify the fold and mappings separately. Do not report a five-fold result. |

The `official` manifest preserves valid rows in the supplied partitions and records their origins. Invalid rows count separately. Binary evaluation uses [unrestricted output first, polarity-only second](../research/protocol.md#binary-protocols). Original Nuansa sets remain **unreplicated**.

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

### Unmatched-family review · `nusax-map-v1`

The [first replay](../../research/experiment_log.md#p04--public01-linkage-replay--2026-12-16) found 521 families without an Indonesian text link or a direct pending SmSA candidate. The [mapper](../../src/sentbench/datasets/linkage.py) retrieves candidates for exactly this category. It excludes the 404 families already awaiting near-match review, the label conflict and resolved families. This is an exploratory check of the existing threshold.

1. Search all SmSA splits using the Indonesian member. Use the same normalization and character trigram sets as `public-v1`. Rank positive Jaccard scores without filtering on sentiment. Keep up to five distinct normalized texts, breaking ties lexicographically. Include any additional texts with the same nonempty sequence of letters and digits after normalization. Group duplicate normalized SmSA records together. Display a representative and preserve all matching IDs privately.
2. Count the best length-eligible score per family in `[0, .50)`, `[.50, .70)`, `[.70, .80)`, `[.80, .85)` or `[.85, 1]`. Treat no shared trigrams as zero. Separate Indonesian queries under 12 characters. The shortlist may include short texts even though the official near-match rule ignores them.
3. Compare specific events, entities, numbers, uncommon phrases and sequence of details. A polarity reversal, generic praise or shared topic alone cannot establish an original source. Use translations as secondary context. Check similarity after forming a judgment; rank is visible, gold labels are hidden.
4. Choose a plausible source group, **None shown** if none fits, or **Unsure** when ambiguous. An absent shortlist match does not prove a sentence is new. Duplicate source rows and sources selected by multiple families need adjudication.

The review is a private proposal map. It cannot change `public-v1` decisions, remove quarantines or freeze training IDs. Record a separate linkage policy and validation evidence before incorporating any proposed links. Semantic similarity could help retrieve paraphrases but cannot by itself distinguish a common topic from shared origin.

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

- [ ] Remote validation reports class distributions, groups, invalid records, and split fingerprints.
- [ ] Official and controlled protocols have distinct manifests and audit counts.
- [ ] Related groups cannot cross controlled boundaries.
- [x] The training-provenance matrix distinguishes known, unknown, and verified exposure.
- [ ] Freeze eligible training and development IDs privately before Track B.
