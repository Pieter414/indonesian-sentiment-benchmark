# Optional Stage 4 sources: synthetic staging

[`datasets.extensions`](../../src/sentbench/datasets/extensions.py) accepts invented examples only. It has no downloader, raw column mapping, approval switch, or training split. It leaves `frozen01` unchanged. The [expansion review](../research/benchmark-expansion.md#candidate-datasets) lists the evidence still needed for each source.

## Permission check · 2026-12-19

| Source | Metadata rechecked | Decision |
| --- | --- | --- |
| Nuansa | [GitHub releases](https://api.github.com/repos/0xrsydn/nuansa/releases) returned an empty list. The [Forgejo API](https://git.rasyidanaf.com/api/v1/repos/0xrsydn/nuansa/releases) returned HTTP 403 on recheck. | No newly verified distribution. Keep the [four metrics](../research/benchmark-expansion.md#nuansa-evaluation-suite) author-reported. Request evidence of rights and historical membership before obtaining comments. |
| Indonglish | [Repository metadata](https://api.github.com/repos/laksmitawidya/indonglish-dataset) returned a null license field. | Obtain explicit corpus terms and establish platform rights. |
| ID-SMSA v3 | [DataCite](https://api.datacite.org/dois/10.17632/tn4vzs8tdw.3) lists CC BY 4.0. | Resolve platform rights, target interpretation and conflicting published totals. |
| Mobile reviews | [Pinned license](https://github.com/Ricco48/Multilabel-Sentiment-and-Emotion-Dataset-from-Indonesian-Mobile-Application-Review/blob/8165edda470bb5ed33c43307c29eff16ed7888f9/LICENSE) specifies CC BY-NC-ND 4.0. | Establish permitted processing and sharing, then check sampling and label compatibility. |

No files containing comments were inspected. None of these sources has cleared record-level independence or private reuse. Replace a staging assumption with a raw field mapping only after reviewing authorized provenance and fixtures.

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
