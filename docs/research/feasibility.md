# Stage 1 feasibility review

[Substeps](../stages/01-protocol.md) · [Candidate revisions](../../manifests/public/stage1-candidates.toml) · [Decision deadlines](protocol.md#decisions-due-before-execution)

**15 December 2026 · Stage 1 complete.** The asset review covers public papers, repository metadata, model configurations, and dataset cards. The researcher supplied the staffing and hardware information below. No project data collection, hardware measurements, or model runs inform this review.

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
| [IndoLEM sentiment](../stages/04-public-datasets.md#indolem-fold-0) | Mixed Twitter and hotel reviews. Original evaluation averages five folds. SEACrowd reports CC BY-SA 4.0. | Upstream authorization remains open for both components. Verify the original fold 0 files and labels before the four-source audit. |
| [PRDECT-ID v1](https://doi.org/10.17632/574v66hf2v.1) | [DataCite](https://api.datacite.org/dois/10.17632/574v66hf2v.1) describes sentiment and emotion annotations under CC BY 4.0. | Establish split origin and verify sentiment mapping. Do not assume an official test partition. |
| [Nuansa report](https://git.rasyidanaf.com/0xrsydn/nuansa/src/branch/main/docs/BENCHMARK_REPORT.md) | Published evaluation descriptions and [baseline source](https://git.rasyidanaf.com/0xrsydn/nuansa/src/branch/main/scripts/benchmark_open_baselines.py) are readable. | Exact authorized evaluation files and their fingerprints are unverified. Mark original numbers unreplicated. |

## Fieldwork

The researcher can recruit native Indonesian speakers. This is enough to plan the annotation trial. Before the trial, assign two independent annotators per item and an adjudicator who can resolve disagreements in the relevant language.

| New annotation | Current capacity | Stage 5 decision |
| --- | --- | --- |
| Indonesian | Native speakers available for recruitment | Start with the formal and informal complaint scenarios. Check agreement and naturalness in a separate trial. |
| Indonesian–Javanese | One potential Javanese-speaking reviewer | Invite them to review drafts. Include new cases in scored diagnostics only after independent second review and adjudication are available. |
| Indonesian–Sundanese | Online references only | Use references for drafting. Defer scoring new cases until qualified speakers can validate them. |

These requirements apply to newly authored cases. Existing NusaX translations follow the [public dataset audit](../stages/04-public-datasets.md).

**Before collecting natural comments:** secure written research permission for a de-identified partner export or a platform-approved sample. No source is approved yet. Record the authorized use, collection window, retention period, and redistribution terms privately.

If permission or coverage falls short, continue the public benchmark and mark unsupported claims unavailable. Speaker-authored diagnostics can test style but cannot stand in for a natural population.

## Compute

The researcher reports a server with **two NVIDIA RTX 3060 GPUs, each with 12 GB of VRAM**. Plan each model run to fit one device, allowing for runtime overhead. When both devices are free, independent runs can use separate GPUs and output directories. Do not assume a single 24 GB memory pool.

**Before Stage 3:** verify the devices and available VRAM with `nvidia-smi`, host RAM with `free -h`, and storage on the project volume with `df -h .`. Confirm the remote host, project path, run prefix, GPU allowance, and aggregate-result return method using the [remote handoff](../../scripts/README.md). The Git remote alone does not establish GPU-server access.

Initial proposed limit: one synthetic smoke pass per Stage 3 classifier, then one development pilot each for B02 and B06 after split checks. No search grid until runtime, peak memory, throughput, and an approved GPU-hour ceiling are recorded. The [42-run proposal](../stages/07-controlled-adaptation.md) is a trial count, not an estimate of GPU-hours. Budget each family from development measurements and include failed trials. Reduce optional extensions first if the estimate exceeds the allowance.
