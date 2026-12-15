# Stage 1 feasibility review

[Substeps](../stages/01-protocol.md) · [Candidate revisions](../../manifests/public/stage1-candidates.toml) · [Decision deadlines](protocol.md#decisions-due-before-execution)

**15 December 2026.** This review used public papers, repository metadata, model configurations, release documentation, and dataset cards. It did not inspect examples, download weights, establish permission for new collections, or run models.

## Checkpoints

The candidate manifest records Hub revision IDs for every standalone [Track A](../stages/06-released-systems.md) and [Track B](../stages/07-controlled-adaptation.md) checkpoint. A Hub revision identifies a repository snapshot. Verify weights, tokenizer compatibility, preprocessing, and head loading on the server before admitting a system.

| ID | Evidence checked | Implication |
| --- | --- | --- |
| A01, A02 | [Base](https://huggingface.co/0xrsydn/nuansa-base/blob/main/config.json) and [Large](https://huggingface.co/0xrsydn/nuansa-large/blob/main/config.json) declare BERT sequence classifiers, ordered negative, neutral, positive. | Check emoji expansion against the processor revision. Base reports training on all four public source families. Audit Large separately. |
| A03 | The [Nuansa example](https://huggingface.co/0xrsydn/nuansa-base) computes `0.5 * pb + 0.5 * pl` after softmax. | Align component IDs and columns. Keep distinct tokenizers. |
| A04 | [CardiffNLP](https://huggingface.co/cardiffnlp/twitter-xlm-roberta-base-sentiment) documents username and URL replacement. Its config uses negative, neutral, positive. | Keep documented usage distinct from raw baseline reproduction. |
| A05 | The [config](https://huggingface.co/mdhugol/indonesia-bert-sentiment-classification/blob/main/config.json) only says `LABEL_0` etc. The [card](https://huggingface.co/mdhugol/indonesia-bert-sentiment-classification) supplies positive, neutral, negative. | Require explicit reversed polarity mapping. |
| A06 | The [config](https://huggingface.co/w11wo/indonesian-roberta-base-sentiment-classifier/blob/main/config.json) explicitly orders positive, neutral, negative. | This release also reverses the canonical order. |
| B02–B08 | The roster's public configurations declare a bare BERT model or masked-language models. | Never treat label metadata as proof of a trained sentiment head. Fit a new head in Track B. |

## Public sources

| Source | Verified metadata | Remaining work before use |
| --- | --- | --- |
| [IndoNLU](https://huggingface.co/datasets/indonlp/indonlu) | SmSA lists train, validation, and test. The card lists MIT. [Nuansa](https://huggingface.co/0xrsydn/nuansa-base) treats SmSA as CC BY-SA 4.0. | Resolve original corpus terms separately from loader licensing before reuse or redistribution. Verify split identity. |
| [NusaX](https://huggingface.co/datasets/indonlp/NusaX-senti) | The card states CC BY-SA 4.0. The [paper](https://aclanthology.org/2023.eacl-main.57.pdf) documents parallel splits. | Link translations to SmSA sources. Exclude uncertain links from confirmatory transfer. |
| [IndoLEM sentiment](https://huggingface.co/datasets/SEACrowd/indolem_sentiment) | Card lists train and test and states CC BY-SA 4.0. | Check upstream access, official development and fold conventions, and any missing examples. |
| [PRDECT-ID v1](https://doi.org/10.17632/574v66hf2v.1) | [DataCite](https://api.datacite.org/dois/10.17632/574v66hf2v.1) describes sentiment and emotion annotations under CC BY 4.0. | Establish split origin and verify sentiment mapping. Do not assume an official test partition. |
| [Nuansa report](https://git.rasyidanaf.com/0xrsydn/nuansa/src/branch/main/docs/BENCHMARK_REPORT.md) | Published evaluation descriptions and [baseline source](https://git.rasyidanaf.com/0xrsydn/nuansa/src/branch/main/scripts/benchmark_open_baselines.py) are readable. | Exact authorized evaluation files and their fingerprints are unverified. Mark original numbers unreplicated. |

## Fieldwork

**Open, before collection.** No independent source or annotator commitment is confirmed. The first candidate is a partner-provided, de-identified review export with written research permission. A second is a platform-approved sample with explicit retention and use terms. Neither public visibility nor an existing dataset license grants permission to collect new comments.

Record authorization scope, platform, collection window, allowed use, deletion date, and redistribution decision privately. Recruit two independent Indonesian speakers per item and an adjudicator. Assign regional cases only to speakers competent in the relevant languages. Use a separate trial to confirm agreement and naturalness before committing to slice sizes.

If permission or coverage falls short, continue the public benchmark and mark unsupported claims unavailable. Speaker-authored diagnostics can test style but cannot stand in for a natural population.

## Compute

**Open, before remote runs.** The project has no confirmed remote host, repository path, run prefix, result-return method, device, memory, free storage, or GPU-hour allocation. Record operational details in the [remote instructions](../../CLAUDE.md) without credentials.

Initial proposed limit: one synthetic smoke pass per Stage 3 classifier, then one development pilot each for B02 and B06 after split checks. No search grid until runtime, peak memory, throughput, and an approved GPU-hour ceiling are recorded. The [42-run proposal](../stages/07-controlled-adaptation.md) is a trial count, not an estimate of GPU-hours. Budget each family from development measurements and include failed trials. Reduce optional extensions first if the estimate exceeds the allowance.
