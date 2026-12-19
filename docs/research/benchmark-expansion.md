# Indonesian sentiment benchmark expansion plan

[Documentation index](../README.md) · [Roadmap](../roadmap.md) · [Evaluation protocol](protocol.md) · [Hypotheses](hypotheses.md)

**Proposal · 2026-12-19.** The four-source freeze, model rosters, and primary contrasts remain unchanged. This review authorizes no data acquisition or model runs.

> Do modern and regionally specialized language models improve Indonesian sentiment analysis across domains, languages, and pragmatic challenges?

The [research questions](questions.md) give this comparison a concrete test. For RQ3, does the model you would choose change when the domain, language, or register changes? Measure changes in pairwise gaps within each track and compatible task. Report stable rankings too.

## Priorities after reference v0

1. Finish the separate [60-comment guide trial](../stages/05-independent-benchmark.md#independent-guide-trial) and resolve [source permissions](../stages/05-source-eligibility.md), especially for buyer interactions. No new source in this review qualifies for the independent draw. Keep the sample size provisional.
2. Prepare Nuansa Large and Indonesian RoBERTa for [Track A](#assemble-track-a-from-verified-components). Derive the Nuansa ensemble offline from Base and Large. Keep the existing [Track B roster](../stages/07-controlled-adaptation.md#candidate-roster). Require a new budget decision before inference or training.
3. Check documentation for the [original Nuansa artifacts](#evidence-required-for-reproduction), [Indonglish and ID-SMSA](#candidate-datasets). A cleared reconstruction of `ecomm_sarcasm` would support a narrow recall diagnostic. Defer further models and regional expansion to the [extension review](../stages/08-extensions.md).

[Reference v0](../../research/experiment_log.md#reference-v0--public-results--2026-12-19) is complete and its allowance is spent. Nuansa Base led the [pooled point estimates](../../research/reference_v0_tables.md), yet the point leader changed in six NusaX languages between protocols. Controlled NusaX had only 33 connected groups, three positive. All three pooled gaps on controlled NusaX were compatible with sampling noise. The protocols share examples. These observations motivate RQ3 but cannot establish a causal effect of filtering or broad superiority.

## Nuansa evaluation suite

All four results below are **author-reported and unreplicated**. The first two rows use counts reconstructed from [published confusion matrices][stats]. The last two use the unique integer counts compatible with the [reported percentages and support][report]. These checks use aggregates only.

| Published heading | What the score counts | Base | Large | Ensemble | Availability and use |
| --- | --- | ---: | ---: | ---: | --- |
| Real-World Accuracy | Correct predictions pooled across 842 product, 625 out-of-topic, and 838 in-domain social comments | 1,907/2,305 | 1,888/2,305 | 1,928/2,305 | Aggregate results and [scorer][pooled] available. No authorized release of the three labeled inventories located. |
| False Complaints | Negative false-positive rate (FPR) on the **product set only**. Denominator: 443 neutral + 233 positive. | 24/676 | 36/676 | 28/676 | Derived from the same product predictions. The [scorer][fpr] uses polarity labels alone. It cannot establish complaint intent. |
| Deadpan Sarcasm | Both the sarcastic negative and literal positive correct in a [minimal pair][pair] | 49/101 | 93/101 | 90/101 | [Generation code][generator] available. Original 101 pairs, allocation, and fingerprints unverified. Report both-correct accuracy and each role's recall separately. |
| Zero-Shot `ecomm_sarcasm` | Negative recall on a reported all-negative subset | 27/64 | 36/64 | 33/64 | Public parent and [selection code][select] located. Exact historical subset and rights remain pending. |

For an aggregate check, sum the diagonal of `splits.combined[model].confusion`. For product FPR, sum `neutral.negative` and `positive.negative` under `splits.product[model].confusion`, then divide by product non-negative support. Across all three sets, the corresponding fractions are 106/1,493, 104/1,493, and 96/1,493. Label the population every time. Preserve the counts to avoid rounding ambiguity.

### Construction and exposure

- The authors describe [general social collection][social], [held-out topics][topics], and [held-out product brands][brands]. The [curation script][curate] uses two blind model labellers and model-based adjudication. The reported agreement does not establish independent human agreement. Treat the authors' deduplication and isolation checks as reported until verified. Compass also appears in the project's source screen. A shared brand alone does not establish item overlap.
- The deadpan pairs are generated and model-filtered. Training and evaluation share a generation procedure with different scenarios. [Large's card][large] reports 586 counterfactual training pairs. "Unseen" refers to the reported holdout. Regenerating pairs creates a new diagnostic. Keep the separate 439-comment scraped evaluation and 31-case stress test out of the 101-pair denominator.
- The [comparison script][mcnemar] tests ensembles on individual rows. Do not attribute its McNemar result to a Large-only change in pair accuracy. The [all-negative scorer][ecscore] computes `2r / (1 + r)` from recall `r`. It cannot measure specificity or three-class macro-F1. An always-negative classifier gets full recall on this slice.
- [Base][base] names SmSA, IndoLEM, PRDECT-ID, and NusaX Indonesian, Javanese, Sundanese, and English in training. Large reports a pooled academic set and cites the same sources. The [preparation code][prepare] supports potential exposure to all four. Keep Large's exact source contributions and test-item overlap unresolved until a checkpoint-specific manifest establishes them. A03 inherits both members' exposure. Both cards call the e-commerce parent evaluation-only. The [builder uses evaluation texts for exclusion][exclude], and the authors have already reported performance. Limit "zero-shot" to that stated training claim.

### Evidence required for reproduction

The [Nuansa repository][release] excludes raw datasets. The [Forgejo][forge] and [GitHub][github] release listings returned no release assets at review. Apache-2.0 covers the code. The model cards declare CC BY-SA 4.0 for the weights. Neither establishes permission to use the comments. Request documentation of collection and reuse rights, immutable source and split fingerprints, pair IDs and roles, filtering and labeling rules, training exclusions, and the mapping from internal runs to released weights. Request no text or personal identifiers during this review.

The [comparison][hybrid] combines `v10_base` and `v11_large` as `hybrid_ens`. The [publication script][publish] calls both public releases `v1.0.0`. Hub metadata for the version tags and the project's pins agrees on weights, config, tokenizer, and tokenizer config. This does not identify the staging files behind the published predictions. Keep released-system evaluation separate from exact replication. In particular, the [upstream baseline runner][baselines] uses raw text at 128 tokens. Track A uses Cardiff's documented username and URL processing.

For `ecomm_sarcasm`, the [jakisjis revision][mirror] is a [declared copy][mirror-history] of [AIbnuHibban][original]. Both cards declare MIT. At these two pins, metadata-only `HEAD` requests for the root file `challange.json` returned the same `X-Linked-ETag`, `d180ad16277df0554eaeae8d8a1ec5b87b42bcaf`. Count one parent. This identifier covers only the parent file. The card documents 4,840 challenge entries. Human authorship, collection method, annotation, and underlying rights need confirmation.

If cleared, reproduce the [text and label normalization][clean] and [filter][select] on the authorized server. Select trimmed, lowercased category `sarcasm`, retain usable comments and recognized sentiment labels, shuffle with `random.Random(42)`, and cap at 500. Preserve source indices privately. The loader fetched mutable `main` and did **not** force negative labels. Check the result for 64 negatives and no other labels. Never trim or relabel to match this expectation. A count match alone supports only a **reconstruction**. Exact replication requires matching authorized source, membership, label, preprocessing, checkpoint, and scorer fingerprints.

## Candidate datasets

This is a metadata and lineage review of SEACrowd, IndoNLP, IndoNLU, and selected original releases. **Record-level overlap remains unverified for every new candidate.** Check upstream terms, platform rights, privacy, and the intended use separately from any loader license. All proposed additions are pending or excluded.

| Candidate | Population and possible use | Decision and missing evidence |
| --- | --- | --- |
| [Indonglish][indonglish] · [SEACrowd loader][indonglish-loader] | Indonesian–English Twitter, August 2020 to September 2022. South Jakarta keyword sampling, five annotators, three polarities. Closest fit for a new RQ3 code-switching comparison. | Permission hold. No clear corpus license. Verify X terms, original wording, actual mixing, and reviewer fluency. Use `skenario-ori` as the parent. Link the three processed versions. Matching IndoLEM split sizes do not establish shared records. |
| [ID-SMSA v3][idsmsa] · [methods][finance-methods] | Stock-market tweets with three sentiment classes assigned by human reviewers. Distinct collection from IndoNLU SmSA. Use Indonesian originals for a separate finance table. | Deposit CC BY 4.0. The authors excluded disagreements. Figure 2 counts 3,288 tweets; Table 3 counts 4,363 stock mentions. [Score each tweet once](../stages/04-extensions.md#units-and-use-restrictions) and group translations with originals. Verify X rights and the financial target. Rising prices and favorable news can count as positive without author praise. |
| [Mobile app reviews][mobile] · [methods][mobile-methods] | Human-labeled reviews with sentiment and emotion fields. Possible supplementary app-domain comparison only. | CC BY-NC-ND 4.0. Check noncommercial use, reviewer access and label compatibility. The guide ties sentiment to emotion categories. The authors report emoji removal and translation during annotation. Exclude the processed release from C1. |
| [UGM tweets][ugm] and [vaccine tweets][vaccine] | Informal three-way social sentiment. Vaccine corpus also labels subjectivity. | Loader licenses unknown. Verify original grants, annotation, and prior tweet sources. Separate stance and objective statements from author sentiment. Group formalized and original variants. |
| [Google Play marketplace apps][play] and [e-commerce challenge][mirror] | The former has binary polarity and star ratings. The latter has challenge categories and three sentiment labels in the parent. | Google Play loader reports CC BY 4.0. Verify whether ratings supplied the polarity. App reviews cannot establish buyer exchanges. Keep the challenge slice separate from natural prevalence estimates. |
| [IndoFinSent][indofin] · [paper][indofin-paper] | Financial news titles about a specific institution. | Hub card declares Apache-2.0. Verify news rights. Restrict to a target-specific diagnostic. Exclude translated Financial PhraseBank from native evidence. |
| [Javanese–Indonesian mixed text][jvid] and [Karonese sentiment][karo] | Paired language representations from two Twitter accounts, and a separate three-way regional tweet collection. | Defer. First loader reports CC BY 3.0, second unknown. Verify originals, translation direction, reference versus lexicon labels, rights, and speaker coverage. Count each linked family once. |
| [Reddit sarcasm][reddit], [X sarcasm][xsarc], and [Indonesian sarcasm research][sarc-paper] | Sarcasm detection or research leads. | Binary sarcasm flags and unlabeled text do not supply sentiment polarity. No independently cleared collection with verified polarity and implicitness or sarcasm flags emerged here. Preserve the speaker-validated design for C2 and C3. |

The [Stage 5 buyer-interaction leads](../stages/05-source-eligibility.md#buyer-interactions) still need proof of original buyer messages, roles, and thread or session keys. Product reviews, app ratings, and seller replies alone cannot fill that gap. Finance does not create a sixth C1 domain.

### Duplicate and task audit against the four frozen sources

| Frozen family | Known lineage or exclusion | Residual checks |
| --- | --- | --- |
| SmSA | [IndoNLU][indonlu], [NusaCrowd][nusa-crowd], and [SEACrowd SmSA][sea-smsa] point to the same task. The earlier binary corpus is related. | Check reposts and multilingual mirrors. The earlier publication does not establish identical three-class membership. |
| NusaX-Senti | [NusaX §3.2][nusax] translates a sample of SmSA. Indonesian and translated counterparts share source groups. | Propagate links in every language. A new translation, language, or loader cannot create an independent source. |
| IndoLEM | [Twitter and hotel reviews][indolem]. [NusaTranslation-Senti][nusatranslation] translates all 5,048 IndoLEM sentiment samples. [Minang-Senti §3.1][minang] shares the Twitter source and hotel aggregation design. Exact intersections remain unresolved. | Compare new tweets, hotel material, and derived variants against all fold 0 partitions. Treat Minang-Senti as related. Check paired and translated versions together. |
| PRDECT-ID | [SEACrowd][sea-prdect] references the [same Tokopedia deposit][prdect]. The [mixed-domain ASTE deposit][aste] reuses its product source. | Compare every product or marketplace export, including the e-commerce challenge, against the full corpus. Shared sites or brands warrant checks for copied content. |

[IndoNLU task definitions][tasks] also separate CASA and HoASA aspect sentiment, TermA spans, KEPS keywords, and EmoT emotions. Exclude these targets from the sentence-level three-class table. Do not infer exact IndoLEM overlap from the hotel domain alone.

Compare each authorized candidate against all four families, other candidates, and the guide, trial, diagnostic, and feasibility inventories. Include official rows omitted from controlled splits.

1. Apply the [Stage 4 matching rules](../stages/04-public-datasets.md#audit-related-examples) from `public-v2`. Check source IDs, exact text, and text normalized with Unicode NFKC, case folding, and whitespace collapse. Preserve the original text for inference.
2. For normalized strings of at least 12 characters, send pairs with character-trigram Jaccard similarity of at least 0.85 to private review. Join accepted links, threads, translations, pairs, and derivatives transitively.
3. [Exclude candidate groups](../stages/05-natural-acquisition.md#define-the-sampling-frame) with prohibited links and quarantine unresolved components. Leave existing splits untouched. If a comparison is unavailable, mark independence pending.

Record the permission scope, revision, field definitions, split origin, label mapping, source fingerprints, match decisions, exclusions, and retained class and group counts privately. Extend the [exposure matrix](../stages/04-public-datasets.md#released-system-exposure) to separate reported supervision, prior evaluation, verified item overlap, and unknown exposure. Publish only authorized aggregates. The process cannot prove absence from pretraining.

## Which models belong in each track?

Use the [Stage 1 checkpoint revisions](../../manifests/public/stage1-candidates.toml) for the existing rosters. Checkpoint metadata establishes candidacy. Admission requires the pinned tokenizer and weights to load with the expected head, labels, and processor. No new model was loaded for this review.

### Track A: released sentiment systems

| System | Evidence and action |
| --- | --- |
| A01 Nuansa Base, A04 Cardiff, A05 mdhugol | Already in v0. Reuse compatible saved probabilities. Preserve `nuansa`, `twitter`, and `raw` profiles respectively. A05's generic indices mean positive, neutral, negative per its card. A01 and A04 use negative, neutral, positive. Retain the existing exposure matrix. |
| A02 [Nuansa Large][large] | Existing Stage 6 candidate. [BERT classifier][large-config], negative, neutral, positive. CC BY-SA 4.0. Use its own tokenizer and the documented Nuansa processor. The upstream `train_public.py` text agreed between the local processor's reference `6ea17ea5935d9797d522a0f7654173e982f82b1a` and the report revision. Test local behavior on synthetic emoji, platform tags, and long text. |
| A03 Nuansa ensemble | Derived from A01 and A02 only. Apply softmax separately, reorder columns, align example IDs, then compute `0.5 * p_base + 0.5 * p_large`. No checkpoint, learned weights, or additional inference. |
| A06 [Indonesian RoBERTa][roberta] | Existing Stage 6 candidate. [RoBERTa classifier][roberta-config], **positive, neutral, negative**. MIT. Reports SmSA fine-tuning. Preserve the reversal and independently verify the tokenizer and input policy. |
| [clapAI ModernBERT Large][clap] | First optional released modern comparator, already flagged in Stage 6. Apache-2.0. The card heading says Base, while the usage example, backbone, and [config][clap-config] support Large. Verify the actual artifact. |
| [clapAI mmBERT Small][clap-mm] | Alternative if a multilingual mmBERT release is more relevant. MIT. The [config][clap-mm-config] declares a classifier. Its backbone is mmBERT Small. B07 uses the base-sized masked-language model. Choose at most one clapAI release for the first extension. |

Both clapAI classifiers declare `ModernBertForSequenceClassification`, negative, neutral, positive, and Indonesian coverage. Their shared [training collection][clap-data] reports 12,536 Indonesian records across splits and aggregates Hub and Kaggle sources. Exact Indonesian training membership and overlap with the four sources remain unknown. Obtain the source and split mapping before making transfer claims. Pooled multilingual F1 does not estimate Indonesian F1. The [SmSA-named mmBERT release][unverified] has a plausible config but lacked a model card and clear license at review. Hold it.

### Track B: controlled adaptation

Keep B00 majority and B01 word and character TF-IDF with a linear classifier. Fit both on training examples only. B02 IndoBERT is a bare encoder. B03 IndoBERTweet, B04 NusaBERT, B05 XLM-R, B06 ModernBERT, B07 mmBERT, and B08 [SEA-LION ModernBERT 300M][sea-lion] declare masked-language modeling heads. Each needs controlled sentiment training. B06 is the English and code control. B08 covers Indonesian, Javanese, and Sundanese. Use its own Gemma 3 tokenizer. Compare packages, without attributing differences solely to architecture or regional pretraining.

Keep [UltraBERT 150M][ultra] and [380M][ultra-large] outside Release 1. The releases are Apache-2.0 English-only masked-language models. No eligible Indonesian sentiment release surfaced. The authors specify Transformers 5.20 or newer for native support. `uv.lock` pins 4.57.6. Keep `trust_remote_code=False`. Reserve embedding-tuned releases for optional Track C.

Check weight formats per pin. B02, B03, and B07 exposed `pytorch_model.bin` without a root `model.safetensors` at review. Verify provenance and a supported safe loading path before a pilot. A missing artifact or unsupported tokenizer blocks that candidate. Do not silently switch revisions, enable remote code, or remove a required encoder.

Use `frozen01` controlled SmSA training and validation groups. Preserve the [Stage 7 training proposal](../stages/07-controlled-adaptation.md#proposed-training-defaults): development macro-F1 selection, search seed 42, comparable budgets, and final seeds 13, 37, 71. The 42-run grid remains a proposal. After budget approval, overfit a synthetic batch and run B02 and B06 development pilots. Record gradient, reload, memory, and cost checks before a grid decision.

## Implementation order and acceptance tests

### Preserve the protocol and existing artifacts

Keep `public02`, `frozen01`, `public-v2`, the [v0 configuration](../../configs/benchmarks/reference-v0.yaml), and the [v0 runner](../../src/sentbench/reference_v0.py) immutable. The [reference suite](../../src/sentbench/benchmark.py) validates exactly four sources. Use separate versioned experiment names and manifests for extension work. Keep additional sources evaluation-only and out of `datasets.public.SOURCES` and Track B supervision. A change to the four-source requirement needs an explicit versioned decision.

Before obtaining text, record written authorization for the intended use, institutional requirements, privacy safeguards, retention, deletion, and allowed reporting. Require reannotation permission for material entering Stage 5. A review date grants no permission. Follow the [acquisition rules](../stages/05-natural-acquisition.md) and [F2–F6 freeze sequence](../stages/05-independent-benchmark.md#freeze-sequence). Preserve both independent submissions, adjudication, minimum support checks, and exclusions. Freeze both tracks' comparisons before inspecting their test results. Record existing v0 observations and subsequent amendments separately.

### Assemble Track A from verified components

Prepare `configs/models/nuansa_large.yaml` and `configs/models/indonesian_roberta.yaml` using [`ReleasedModel`](../../src/sentbench/schemas.py). Pin weights and tokenizers separately. Verify the release evidence and the actual load through the [classifier adapter](../../src/sentbench/adapters/hf_classifier.py) before admission. Reject missing, mismatched, or randomly initialized classifier weights. Pass only `ModelInput(example_id, text)` to the [prediction interface](../../src/sentbench/adapters/base.py) for each example. Keep card-specific, raw-input, and historical reproduction conditions distinct.

For the four existing sources, use new `configs/experiments/` IDs for the missing classifiers. Each experiment names a `stage4-frozen01-{protocol}-{source}-test` split. [`registry.resolve`](../../src/sentbench/registry.py) can load these splits, but ordinary experiment IDs bypass the stricter `benchmark.resolve_reference` checks. Before loading a model, validate the matching v0 population through `benchmark.resolve_reference`. Verify the audit revision, policy, source metadata, task, split, and eligibility. Separately compare input and gold fingerprints and group support against the verified v0 run.

For any cleared external source, resolve a separate private evaluation manifest. Commit only the public specification, never the texts or labels. Keep a historical replica, a reconstruction, and an independently annotated sample under distinct IDs. New diagnostics use their own eligibility and support checks.

For each population and condition, use [`artifacts.read_run`](../../src/sentbench/artifacts.py) to verify the saved runs. Check IDs, canonical probabilities, model and tokenizer revisions, preprocessing, inference settings, runtime provenance, and coverage against the proposed comparison. Block inconsistent reuse. Retain the original runs unchanged and record their prediction fingerprints in a separate comparison manifest.

When `ensemble_name` is set, the [inference runner](../../src/sentbench/inference/__init__.py) sends every supplied system to [`ensemble.average`](../../src/sentbench/adapters/ensemble.py). Never use that switch across the full roster. Derive A03 during offline comparison by selecting exactly A01 and A02. Require identical unique IDs. Propagate component failures and either component's truncation flag. Use canonical argmax after averaging. An unrelated model must have no effect on A03.

For budgeting only, the eight source and protocol counts in `configs/benchmarks/reference-v0.yaml` sum to 18,895 prediction requests per classifier. If all three prior systems are reusable and both missing classifiers run once per listed condition, `2 × 18,895 = 37,790` additional requests before any cross-protocol reuse. This counts repeated comments. It excludes new datasets, ablations, smoke checks, and retries.

Before a run, record the question, expected direction, competing explanation, immutable configuration, seeds, and approved limits. Follow the [remote workflow](../../scripts/README.md#remote-handoff). Start with `bash scripts/remote.sh status` and preserve the patched checkout used for v0. Stop for review on a mismatch or interruption. A previous run's allowance cannot fund a retry.

### Verify scoring and controlled training separately

Reuse [dataset validation](../../src/sentbench/datasets/validation.py), [class metrics](../../src/sentbench/evaluation/metrics.py), and [pair scoring](../../src/sentbench/evaluation/paired.py). Validate complete pairs and their roles. Keep three-way macro-F1, negative FPR, single-class recall, and both-correct accuracy separate with support. For binary gold, unrestricted output is primary. Count neutral predictions as errors and report their rate. Replay polarity-only decisions from the same probabilities. Withhold unsupported metrics. Incomplete coverage blocks a full ranking. Report failures, truncation, and the common untruncated subset.

`src/sentbench/training/` is a stub. Add a distinct adapted-model contract and training implementation when Stage 7 proceeds. Persist training and validation fingerprints, selected settings, seed, checkpoint identity, and canonical predictions. Keep evaluation replay independent of model access. Never relax the released-head checks to admit an untrained encoder.

Use synthetic fixtures locally for the following checks. Repeat the replay check on authorized artifacts after each approved run.

- A reversed class map scores correctly. A missing head, duplicate ID, changed fingerprint, or incomplete pair blocks the affected comparison. A mismatched audit policy blocks inference even when the split's own checksum matches.
- Reordered A01 and A02 rows yield the same A03 probabilities. A third classifier cannot change them. A failed member remains a failure.
- Product-only FPR excludes gold negatives and all other domains. An all-negative slice has recall but undefined FPR and three-class macro-F1. A pair with only one correct prediction fails the both-correct test.
- A translated or unresolved duplicate cannot enter the candidate holdout. Existing four-source membership and legacy replay remain unchanged.
- Offline replay reproduces the new aggregate tables with models and GPUs unavailable. Check [legacy replay](../../scripts/README.md#complete-reference-v0) against the [recorded hashes](../../research/experiment_log.md#reference-v0--public-results--2026-12-19) on the authorized server. Keep labels, predictions, checkpoints, and correspondence private.

## What the study can claim

| Question | Required evidence |
| --- | --- |
| RQ1 | Compare released systems by macro-F1 on independently sampled and adjudicated natural comments. Report domain results and paired differences. |
| RQ2 and C1 | On that same eligible population, pool confusion counts with equal weight per planned domain. Average seed-level macro-F1 within each encoder. Compare the mean of B04, B07, and B08 against B03. Withhold C1 if a planned domain, class, required model, or seed is missing. |
| RQ3 | Within each track, compute `gap = score(A) − score(B)` on matched examples. Compare `gap(domain 2) − gap(domain 1)` only on compatible tasks. A reversal requires a sign change. Follow the [analysis plan](../stages/09-publication.md#statistical-analysis) for intervals. Draw independent domains separately and keep shared source groups aligned across languages. Treat gaps below measured noise as indistinguishable. |
| RQ4, C2, and C3 | Calculate `penalty = recall(literal) − recall(challenge)` on negative examples, then `penalty(informal) − penalty(formal)`. Use sarcasm for C2 and implicit complaints for C3. Average seeds within each encoder and give the seven encoders equal weight. Require complete six-cell families, all planned seeds, and separate genuine-praise controls. Follow the [two-pass speaker validation](../stages/05-diagnostic-construction.md#validate-in-two-passes). Nuansa's pairs cannot estimate these interactions. |

For RQ3, keep translated NusaX, Indonesian–English mixing, and speaker-validated regional mixing separate. Preserve the planned B04 versus B02 regional comparison with B07 and B08 as references. Indonglish cannot substitute for local-language reviewer coverage.

Preserve the [contrast implementation](../../src/sentbench/evaluation/contrasts.py) and [planned analysis](protocol.md#planned-analysis). Use 10,000 paired group draws with seed `20261215`, report training-seed variation separately, and apply Holm correction to the three primary contrasts. Without the independent sample, report source-specific evidence and keep real-world generalization unanswered.

Record natural-source decisions in the [eligibility matrix](../stages/05-source-eligibility.md), protocol amendments in the [decision log](../../research/decisions.md), and authorized results in a later revision of the [experiment log](../../research/experiment_log.md).

[stats]: https://git.rasyidanaf.com/0xrsydn/nuansa/src/commit/ab24ee8249acd38cdc8a3561c5124579080038bc/docs/benchmark_stats.json
[report]: https://git.rasyidanaf.com/0xrsydn/nuansa/src/commit/ab24ee8249acd38cdc8a3561c5124579080038bc/docs/BENCHMARK_REPORT.md
[pooled]: https://git.rasyidanaf.com/0xrsydn/nuansa/src/commit/ab24ee8249acd38cdc8a3561c5124579080038bc/scripts/generate_paper_benchmarks.py#L253-L287
[fpr]: https://git.rasyidanaf.com/0xrsydn/nuansa/src/commit/ab24ee8249acd38cdc8a3561c5124579080038bc/scripts/eval_golden_social.py#L49-L65
[pair]: https://git.rasyidanaf.com/0xrsydn/nuansa/src/commit/ab24ee8249acd38cdc8a3561c5124579080038bc/scripts/compare_v11.py#L143-L169
[generator]: https://git.rasyidanaf.com/0xrsydn/nuansa/src/commit/ab24ee8249acd38cdc8a3561c5124579080038bc/scripts/build_counterfactual_sarcasm.py#L199-L303
[select]: https://git.rasyidanaf.com/0xrsydn/nuansa/src/commit/ab24ee8249acd38cdc8a3561c5124579080038bc/scripts/fetch_and_prepare.py#L179-L199
[social]: https://git.rasyidanaf.com/0xrsydn/nuansa/src/commit/ab24ee8249acd38cdc8a3561c5124579080038bc/scripts/collect_public_comments.py
[topics]: https://git.rasyidanaf.com/0xrsydn/nuansa/src/commit/ab24ee8249acd38cdc8a3561c5124579080038bc/scripts/collect_wave2.py
[brands]: https://git.rasyidanaf.com/0xrsydn/nuansa/src/commit/ab24ee8249acd38cdc8a3561c5124579080038bc/scripts/collect_wave3_products.py
[curate]: https://git.rasyidanaf.com/0xrsydn/nuansa/src/commit/ab24ee8249acd38cdc8a3561c5124579080038bc/scripts/curate_social_dataset.py
[mcnemar]: https://git.rasyidanaf.com/0xrsydn/nuansa/src/commit/ab24ee8249acd38cdc8a3561c5124579080038bc/scripts/compare_v11.py#L386-L399
[ecscore]: https://git.rasyidanaf.com/0xrsydn/nuansa/src/commit/ab24ee8249acd38cdc8a3561c5124579080038bc/scripts/compare_v11.py#L344-L347
[base]: https://huggingface.co/0xrsydn/nuansa-base/blob/66f8673426f2d3375b5dd76eca32d95b8f59b7bd/README.md#L249-L272
[large]: https://huggingface.co/0xrsydn/nuansa-large/blob/520f21a378a9a95ec97ee7a8a37bbce88a24c802/README.md#L247-L267
[prepare]: https://git.rasyidanaf.com/0xrsydn/nuansa/src/commit/ab24ee8249acd38cdc8a3561c5124579080038bc/scripts/fetch_and_prepare.py#L401-L415
[exclude]: https://git.rasyidanaf.com/0xrsydn/nuansa/src/commit/ab24ee8249acd38cdc8a3561c5124579080038bc/scripts/fetch_and_prepare.py#L322-L346
[release]: https://git.rasyidanaf.com/0xrsydn/nuansa/src/commit/ab24ee8249acd38cdc8a3561c5124579080038bc/README.md#L55
[forge]: https://git.rasyidanaf.com/api/v1/repos/0xrsydn/nuansa/releases
[github]: https://api.github.com/repos/0xrsydn/nuansa/releases
[hybrid]: https://git.rasyidanaf.com/0xrsydn/nuansa/src/commit/ab24ee8249acd38cdc8a3561c5124579080038bc/scripts/compare_v11.py#L235-L257
[publish]: https://git.rasyidanaf.com/0xrsydn/nuansa/src/commit/ab24ee8249acd38cdc8a3561c5124579080038bc/scripts/publish_hf.py#L609-L635
[baselines]: https://git.rasyidanaf.com/0xrsydn/nuansa/src/commit/ab24ee8249acd38cdc8a3561c5124579080038bc/scripts/benchmark_open_baselines.py
[mirror]: https://huggingface.co/datasets/jakisjis/e-commerce-sentiment-bahasa-indonesia/blob/920d6699653f4f14927f953e6eeacc7e658ccc27/README.md
[mirror-history]: https://huggingface.co/api/datasets/jakisjis/e-commerce-sentiment-bahasa-indonesia/commits/920d6699653f4f14927f953e6eeacc7e658ccc27
[original]: https://huggingface.co/datasets/AIbnuHibban/e-commerce-sentiment-bahasa-indonesia/blob/295cbc457b8282dde9cf43910ecb57efe57320b8/README.md
[clean]: https://git.rasyidanaf.com/0xrsydn/nuansa/src/commit/ab24ee8249acd38cdc8a3561c5124579080038bc/scripts/fetch_and_prepare.py#L29-L54
[indonglish]: https://github.com/laksmitawidya/indonglish-dataset/blob/6252170e6d24971ebbde1d1e4d69ae3c02c82c21/README.md
[indonglish-loader]: https://github.com/SEACrowd/SEACrowd-datahub/blob/597e4e6cf16792324252c139617b135fc6e1b898/seacrowd/sea_datasets/indonglish/indonglish.py
[idsmsa]: https://api.datacite.org/dois/10.17632/tn4vzs8tdw.3
[finance-methods]: https://pmc.ncbi.nlm.nih.gov/articles/PMC12099772/
[mobile]: https://github.com/Ricco48/Multilabel-Sentiment-and-Emotion-Dataset-from-Indonesian-Mobile-Application-Review/blob/8165edda470bb5ed33c43307c29eff16ed7888f9/LICENSE
[mobile-methods]: https://pmc.ncbi.nlm.nih.gov/articles/PMC10520292/
[ugm]: https://github.com/SEACrowd/SEACrowd-datahub/blob/597e4e6cf16792324252c139617b135fc6e1b898/seacrowd/sea_datasets/id_sentiment_analysis/id_sentiment_analysis.py
[vaccine]: https://github.com/SEACrowd/SEACrowd-datahub/blob/597e4e6cf16792324252c139617b135fc6e1b898/seacrowd/sea_datasets/id_vaccines_tweets/id_vaccines_tweets.py
[play]: https://github.com/SEACrowd/SEACrowd-datahub/blob/597e4e6cf16792324252c139617b135fc6e1b898/seacrowd/sea_datasets/id_google_play_review/id_google_play_review.py
[indofin]: https://huggingface.co/datasets/intanm/IndoFinSent/blob/15afc147aa9ba4c34fe26a9385b2b33e4cbe9cf2/README.md
[indofin-paper]: https://arxiv.org/abs/2310.09736
[jvid]: https://github.com/SEACrowd/SEACrowd-datahub/blob/597e4e6cf16792324252c139617b135fc6e1b898/seacrowd/sea_datasets/code_mixed_jv_id/code_mixed_jv_id.py
[karo]: https://github.com/SEACrowd/SEACrowd-datahub/blob/597e4e6cf16792324252c139617b135fc6e1b898/seacrowd/sea_datasets/karonese_sentiment/karonese_sentiment.py
[reddit]: https://huggingface.co/datasets/jonathanjordan21/reddit-id-sarcasm-enriched/blob/d1f604effa200c8c1ca49dc210cd1ffe3e2e12d8/README.md
[xsarc]: https://huggingface.co/datasets/savioruz/id-x-sarcasm/blob/73d5ed557359129d006ba5d5b64dd1be5ccee941/README.md
[sarc-paper]: https://doi.org/10.22146/ijccs.41136
[indonlu]: https://github.com/IndoNLP/indonlu/blob/ce728f6926a36174b9923dfe49d6a6839b6e9bb7/README.md
[nusa-crowd]: https://github.com/IndoNLP/nusa-crowd/blob/edf9f19c28dbbcfb7c9afbd6f5d726f69d1ee059/nusacrowd/nusa_datasets/smsa/smsa.py
[sea-smsa]: https://github.com/SEACrowd/SEACrowd-datahub/blob/597e4e6cf16792324252c139617b135fc6e1b898/seacrowd/sea_datasets/smsa/smsa.py
[nusax]: https://aclanthology.org/2023.eacl-main.57/
[indolem]: https://github.com/indolem/indolem/blob/777fdc680cfa85243f08e60045e3d34ca49756ed/sentiment/README.md
[nusatranslation]: https://arxiv.org/abs/2309.10661
[minang]: https://aclanthology.org/2020.paclic-1.17/
[sea-prdect]: https://github.com/SEACrowd/SEACrowd-datahub/blob/597e4e6cf16792324252c139617b135fc6e1b898/seacrowd/sea_datasets/prdect_id/prdect_id.py
[prdect]: https://doi.org/10.17632/574v66hf2v.1
[aste]: https://api.datacite.org/dois/10.17632/95tyfj2k6v.1
[tasks]: https://github.com/IndoNLP/indonlu/blob/ce728f6926a36174b9923dfe49d6a6839b6e9bb7/utils/data_utils.py
[large-config]: https://huggingface.co/0xrsydn/nuansa-large/blob/520f21a378a9a95ec97ee7a8a37bbce88a24c802/config.json
[roberta]: https://huggingface.co/w11wo/indonesian-roberta-base-sentiment-classifier/blob/ac452dcb0f4966130bba44f4ee0013bb5d52c282/README.md
[roberta-config]: https://huggingface.co/w11wo/indonesian-roberta-base-sentiment-classifier/blob/ac452dcb0f4966130bba44f4ee0013bb5d52c282/config.json
[clap]: https://huggingface.co/clapAI/modernBERT-large-multilingual-sentiment/blob/8dd735339a1eeca6583884cfd7357dae8b39c0d7/README.md
[clap-config]: https://huggingface.co/clapAI/modernBERT-large-multilingual-sentiment/blob/8dd735339a1eeca6583884cfd7357dae8b39c0d7/config.json
[clap-mm]: https://huggingface.co/clapAI/mmBERT-small-multilingual-sentiment/blob/8a91a1c31d8e2756cb8f6f8bb7ef6ff4386c42ed/README.md
[clap-mm-config]: https://huggingface.co/clapAI/mmBERT-small-multilingual-sentiment/blob/8a91a1c31d8e2756cb8f6f8bb7ef6ff4386c42ed/config.json
[clap-data]: https://huggingface.co/datasets/clapAI/MultiLingualSentiment/blob/08b1866c310cdf38fa58e2336569423bdb027a5c/README.md
[unverified]: https://huggingface.co/fikri0o0/mmbert-base-smsa-id/tree/06ddd19e7278a54fb9b30d1a3eeab32de24424a9
[sea-lion]: https://huggingface.co/aisingapore/SEA-LION-ModernBERT-300M/blob/e3d70b810769bf86ae9041d1943e0ecd10b62b31/README.md
[ultra]: https://huggingface.co/dmis-lab/UltraBERT-150M/blob/545ac9d9c7aece444f014ada5a1e9818132b4d35/README.md
[ultra-large]: https://huggingface.co/dmis-lab/UltraBERT-380M/blob/671a38c087233c0cc72c5bfceea6fffa2822f1db/README.md
