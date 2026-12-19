# Optional Stage 4 sources: synthetic staging

[`datasets.extensions`](../../src/sentbench/datasets/extensions.py) accepts invented examples only. It has no downloader, raw column mapping, approval switch, or training split. It leaves `frozen01` unchanged. The [expansion review](../research/benchmark-expansion.md#candidate-datasets) lists the evidence still needed for each source.

## Permission check · 2026-12-20

[D19](../../research/decisions.md#2026-12-20--d19--additional-source-review) records the researcher's approval to proceed. The table separates published terms from the remaining checks for each revision.

| Source | Metadata rechecked | Decision |
| --- | --- | --- |
| Nuansa | [GitHub](https://api.github.com/repos/0xrsydn/nuansa/releases) and [Forgejo](https://git.rasyidanaf.com/api/v1/repos/0xrsydn/nuansa/releases) both returned empty release lists. The previous Forgejo request returned HTTP 403. | No verified release of the historical inventories. Keep the [four metrics](../research/benchmark-expansion.md#nuansa-evaluation-suite) author-reported. Request evidence of rights and historical membership before obtaining comments. |
| Indonglish | [Repository metadata](https://api.github.com/repos/laksmitawidya/indonglish-dataset) returned a null license field. The [pinned README](https://github.com/laksmitawidya/indonglish-dataset/blob/6252170e6d24971ebbde1d1e4d69ae3c02c82c21/README.md) gives citation instructions. [SEACrowd](https://huggingface.co/datasets/SEACrowd/indonglish) lists the license as unknown. | Obtain explicit corpus terms and establish platform rights. |
| ID-SMSA v3 | [DataCite](https://api.datacite.org/dois/10.17632/tn4vzs8tdw.3) lists CC BY 4.0. The [authors](https://pmc.ncbi.nlm.nih.gov/articles/PMC12099772/) report anonymization and acknowledge the original authors' ownership of tweets. | Verify the basis for X text reuse, grouping without conversation IDs and the financial sentiment target. The paper explains the two totals below. |
| Mobile reviews | [Pinned license](https://github.com/Ricco48/Multilabel-Sentiment-and-Emotion-Dataset-from-Indonesian-Mobile-Application-Review/blob/8165edda470bb5ed33c43307c29eff16ed7888f9/LICENSE) specifies CC BY-NC-ND 4.0. The [authors](https://pmc.ncbi.nlm.nih.gov/articles/PMC10520292/) specify research only, no trading and removal of identifying details. | Consider only private noncommercial evaluation. Verify reviewer access, Play terms and the compatibility of the sentiment guide. Exclude this processed release from C1. |

No corpus files were inspected. No new candidate has passed the record-level checks. Confirm actual column names, spelling and label encoding against authorized fixtures before connecting an import.

### Units and use restrictions

- **ID-SMSA:** use one Indonesian `Sentence` and its `Sentiment` per tweet ([Table 2 and Figure 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC12099772/)). The reported 1,769 positive, 733 neutral and 786 negative tweets total 3,288. Table 3 counts 4,363 stock mentions because tweets can name several stocks. Never expand a tweet into one scored item per stock. Keep translations linked. The authors removed disagreements and replaced handles, URLs and hashtags. Treat the result as an agreement-selected finance evaluation.
- **Mobile:** the [paper, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC10520292/) describes `content`, `Sentiment` and `Emotion`. Score only `Sentiment` from `content`. The authors split reviews by rating during preparation, removed emoji and report translation during annotation. [CC BY-NC-ND 4.0 §§1–3](https://creativecommons.org/licenses/by-nc-nd/4.0/legalcode.en) permits producing and reproducing adaptations for noncommercial use within the licensor's rights. It does not permit providing adapted material to the public. Keep adapted text private and limit reporting to permitted aggregates.

## Staging contract

`Staging.model_validate_json` accepts `{"population":"synthetic","rows":[...]}`. The only permitted values for `rights` and `use` are `pending` and `evaluation_only`. Each row has a globally unique opaque `id`, a namespaced `source_id` for the original, nonblank `text`, `source`, and a `label` of `negative`, `neutral`, or `positive`. Optional `links` list shared thread or lineage keys. A derivative contains only `id`, `text`, and optional `links`. It participates in screening but never in scoring.

| `source` | Additional fields |
| --- | --- |
| `indonglish` | `variant: skenario-ori`. Optional `processed` contains up to three derivatives. |
| `id_smsa` | `variant: indonesian_original`. Optional `translations` contains derivatives. Finance is separate from SmSA. |
| `mobile` | Optional `exports` contains repeated versions. Ratings and emotions are not polarity labels. |
| `nuansa` | `domain` is `product`, `out_of_topic`, or `in_domain`. |
| `deadpan` | Each `pair_id` has one `sarcastic` negative and one `literal` positive, identified by `role`. |
| `ecomm_sarcasm` | Each usable parent row has a unique nonnegative integer `source_index` and a `category`. Text and labels must already be canonical. |

## Screening and scoring

`prepare(staging, references, decisions=None)` screens all sources together against every nonempty inventory in `screening.REQUIRED`. Reference `Entry.links` use the same namespaced keys as candidate `source_id` and `links`. The result includes the private `audit` and one synthetic test `Dataset` per source with survivors. `public-v2` quarantines pending components. A clean screen cannot establish absence from training.

`nuansa_scores(prepared, decisions)` requires exactly one canonical decision per retained Nuansa, deadpan, and e-commerce example. Pooled accuracy requires all three domains. Negative FPR uses only non-negative product examples. Pair accuracy requires both decisions correct. The all-negative diagnostic reports recall, not specificity or macro-F1.

The e-commerce reconstruction selects trimmed, lowercased `sarcasm` categories in parent order, shuffles with seed 42, and caps at 500 before exclusions. `ecomm_indices` and `ecomm_counts` describe that selection without refills. Mixed labels block recall. A match to the reported 64 negatives does not establish a replica.

`READINESS` records pending rights and unresolved source checks. Prior evaluation refers to the authors' reports for A01, A02, and their ensemble A03. The evaluation-only training claim concerns the e-commerce parent. Item overlap remains unknown. Exact replication requires [authorized historical fingerprints](../research/benchmark-expansion.md#evidence-required-for-reproduction).
