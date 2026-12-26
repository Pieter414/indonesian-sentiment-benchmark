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
| [IndoNLU SmSA](../stages/04-public-datasets.md#smsa-provenance) | IndoNLU attributes SmSA to Purwarianti and Crisdayanti (2019). [IndoNLP's SmSA loader](https://github.com/IndoNLP/nusa-crowd/blob/f3768bedf1038067080adf8bbc0a304c2ced2d96/nusacrowd/nusa_datasets/smsa/smsa.py#L45-L50) reports CC BY-SA 4.0. | Use the pinned three-class release for preparation. [Record the supervision decision privately](../../scripts/README.md#authorize-smsa-supervision) before the full audit. |
| [NusaX-Senti](https://huggingface.co/datasets/indonlp/NusaX-senti) | CC BY-SA 4.0 for the dataset. The [repository](https://github.com/IndoNLP/nusax/blob/75b0be5d982348332509f296e10d9bf9cb66d60f/README.md#license) assigns Apache-2.0 to code. | Credit the source and document changes. Verify quarantine of unresolved groups and report retained coverage. |
| [IndoLEM sentiment](../stages/04-public-datasets.md#indolem-fold-0) | Mixed Twitter and hotel reviews. Original evaluation averages five folds. SEACrowd reports CC BY-SA 4.0 in its catalog. | [D17](../../research/decisions.md#2026-12-16--d17--indolem-fold-0-integration) proceeds with fold 0. Record the basis for both components privately and verify the original files and labels. |
| [PRDECT-ID v1](https://doi.org/10.17632/574v66hf2v.1) | [DataCite](https://api.datacite.org/dois/10.17632/574v66hf2v.1) confirms CC BY 4.0. | Cite v1, verify the original CSV checksum and report full-corpus binary evaluation. |
| [Nuansa report](https://git.rasyidanaf.com/0xrsydn/nuansa/src/branch/main/docs/BENCHMARK_REPORT.md) | Published evaluation descriptions and [baseline source](https://git.rasyidanaf.com/0xrsydn/nuansa/src/branch/main/scripts/benchmark_open_baselines.py) are readable. | Exact authorized evaluation files and their fingerprints are unverified. Mark original numbers unreplicated. |

## Fieldwork

On 2026-12-16 the researcher reported laboratory approval for the [60-comment guide trial](../stages/05-independent-benchmark.md#independent-guide-trial). The [trial closed on 2026-12-22](../../research/decisions.md#2026-12-22--d21--indonesian-guide-approval). Permission to collect natural comments remains open.

| New annotation | Current capacity | Stage 5 decision |
| --- | --- | --- |
| Indonesian | [No annotators available as of 2026-12-26](../../research/decisions.md#2026-12-26--d23--phase-a-with-no-annotation-capacity) | Guide v0.1 approved. Pause all annotation, including rehearsals. |
| Indonesian–Javanese | No confirmed reviewers | Defer new scored cases until independent review and adjudication are available. |
| Indonesian–Sundanese | No confirmed reviewers | Defer new scored cases until independent review and adjudication are available. |

Confirm coverage for each language in newly annotated material, including reannotated public comments. Existing NusaX translations follow the [public dataset audit](../stages/04-public-datasets.md).

**[IGAR v3 authorization confirmed by the researcher](../../research/decisions.md#2026-12-26--d24--igar-authorization-and-archive-verification).** The [archive matches v3](../stages/05-source-eligibility.md#igar-v3-review). The sampling frame still needs review. New partner exports and platform samples remain deferred. Record the authorized use, collection window, retention period and redistribution terms privately.

Confirm institutional support for the benchmark round separately from trial approval. The [diagnostic validators and adjudicator](../stages/05-diagnostic-construction.md#validate-in-two-passes) must be independent of authorship. Confirm a separate writer and compare each participant's available hours against the [F3 workload projections](../stages/05-f3-design.md#hours-to-confirm).

If permission or coverage falls short, continue the public benchmark and mark unsupported claims unavailable. Speaker-authored diagnostics can test style but cannot stand in for a natural population.

## Compute

The researcher reports a server with **two NVIDIA RTX 3060 GPUs, each with 12 GB of VRAM**. Plan each model run to fit one device, allowing for runtime overhead. When both devices are free, independent runs can use separate GPUs and output directories. Do not assume a single 24 GB memory pool.

**Before Stage 3:** verify the devices and available VRAM with `nvidia-smi`, host RAM with `free -h`, and storage on the project volume with `df -h .`. Confirm the remote host, project path, run prefix, GPU allowance, and aggregate-result return method using the [remote handoff](../../scripts/README.md). The Git remote alone does not establish GPU-server access.

Initial proposed limit: one synthetic smoke pass per Stage 3 classifier, then one development pilot each for B02 and B06 after split checks. No search grid until runtime, peak memory, throughput, and an approved GPU-hour ceiling are recorded. The [42-run proposal](../stages/07-controlled-adaptation.md) is a trial count, not an estimate of GPU-hours. Budget each family from development measurements and include failed trials. Reduce optional extensions first if the estimate exceeds the allowance.
