# Stage 1 literature review

[Stage 1](../../stages/01-protocol.md) · [Prior-work comparison](comparison.md)

**15 December 2026 · scoped review.** Existing work covers benchmark aggregation, transfer, and behavioural testing separately. The question for this project is whether choices made on familiar datasets survive controlled changes in source and language register. The [evidence matrix](comparison.md) distinguishes direct readings from abstract-only evidence. This is not a claim of priority.

## Benchmark design and transfer

- [IndoNLU](https://aclanthology.org/2020.aacl-main.85/) (Wilie et al., 2020) already organizes Indonesian NLU evaluation. [SEACrowd](https://aclanthology.org/2024.emnlp-main.296/) (Lovenia et al., 2024) standardizes Southeast Asian resources and evaluates models across tasks. Reuse source definitions and document sentiment-specific exceptions.
- [NusaX: Multilingual Parallel Sentiment Dataset for 10 Indonesian Local Languages](https://aclanthology.org/2023.eacl-main.57/) (Winata et al., 2023). Section 3.2 of the [paper](https://aclanthology.org/2023.eacl-main.57.pdf) describes sampling SmSA for translation. This motivates source-group isolation.
- [Cross Domain Sentiment Analysis in Indonesian Using a Transformer-Based Language Model](https://doi.org/10.1109/ICIC68054.2025.11309449) (Akbar et al., 2025). The abstract compares single- and multi-source transfer. The proposed analysis also measures changes in *relative* model gaps.
- [IndoBERTweet](https://aclanthology.org/2021.emnlp-main.833/) (Koto et al., 2021), Table 1, reports separate IndoLEM and SmSA evaluation settings. This motivates a domain-specialized comparator and explicit distinction between binary and three-way tasks.

## Linguistic variation and behavioural testing

- [Beyond Accuracy: Behavioral Testing of NLP Models with CheckList](https://aclanthology.org/2020.acl-main.442/) (Ribeiro et al., 2020). Use capability-specific examples, invariance tests, and directional tests to complement aggregate metrics.
- [IndoRobusta](https://aclanthology.org/2022.sumeval-1.5/) (Adilazuarda et al., 2022), sections 2–3, replaces important words with translations. Such targeted perturbations answer a different question from naturally occurring code mixing. Keep separate panels.
- [NusaBERT](https://aclanthology.org/2025.sealp-1.2/) (Wongso et al., 2025) combines expanded vocabulary with regional pretraining. An observed package advantage cannot isolate either mechanism.
- [Sarcasm Detection For Sentiment Analysis in Indonesian Tweets](https://doi.org/10.22146/ijccs.41136) (Yunitasari et al., 2019) investigates sarcasm detection in Indonesian sentiment analysis. The register interaction requires matched versions of the same scenario, not just a sarcasm slice.

## Validity and statistics

- [Data Contamination Can Cross Language Barriers](https://aclanthology.org/2024.emnlp-main.990/) (Yao et al., 2024) deliberately exposes language models to translations of tests. That experiment motivates checking translated counterparts. It does not establish leakage in any Indonesian classifier.
- [Inter-Coder Agreement for Computational Linguistics](https://aclanthology.org/J08-4004/) (Artstein and Poesio, 2008) reviews agreement coefficients and their assumptions. Report raw agreement and disagreements by class alongside chance-corrected agreement before adjudication.
- [The Hitchhiker's Guide to Testing Statistical Significance in NLP](https://aclanthology.org/P18-1128/) (Dror et al., 2018) discusses paired bootstrap and randomization tests. Keeping translations and repeated scenarios together is our design adaptation.
- [Reporting Score Distributions Makes a Difference](https://aclanthology.org/D17-1035/) (Reimers and Gurevych, 2017) studies run variability in sequence tagging. This motivates separate seed reporting, not an assumption about the magnitude of Indonesian sentiment variance.

## Implementation and provenance

- The [Nuansa-Base card](https://huggingface.co/0xrsydn/nuansa-base) describes training sources, emoji handling, and the ensemble. The [original baseline script](https://git.rasyidanaf.com/0xrsydn/nuansa/src/branch/main/scripts/benchmark_open_baselines.py) uses raw text, whereas the [CardiffNLP card](https://huggingface.co/cardiffnlp/twitter-xlm-roberta-base-sentiment) documents normalization. Record historical reproduction separately from documented usage.
- The [released system roster](../../stages/06-released-systems.md) and [encoder roster](../../stages/07-controlled-adaptation.md) link to candidate checkpoints. Verify label orders, revisions, and fine-tuning histories before admission.
- [Hugging Face Evaluate](https://huggingface.co/docs/evaluate/base_evaluator) provides evaluation components. Check whether each component preserves IDs, grouping, and explicit label mappings.

## Search record and limits

Searches used Exa, Crossref title queries, and direct ACL Anthology papers, with Hub cards and DataCite for artifact evidence. Query families included `Indonesian sentiment classification cross-domain benchmark`, `Indonesian sarcasm sentiment analysis informal corpus`, `SEACrowd benchmarking Southeast Asian languages`, `Indonesian robustness perturbation code mixing`, `contamination cross lingual translations`, and `inter annotator agreement NLP`. Seed references supplied the statistical and behavioural testing papers.

Retain studies that define a relevant task, compare Indonesian models, test language variation, or inform a specific validity check. Exclude tutorials, duplicate preprints, and aspect-only results from the sentence-level comparison. Search rate limits and partial full-text access prevent an exhaustive review. Before publication, check the full Akbar and Yunitasari methods and extend the search for implicit sentiment and matched register designs.
