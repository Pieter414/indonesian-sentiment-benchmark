# Prior-work evidence matrix

[Sources and search limits](survey.md) · [Questions](../questions.md) · [Proposed contrasts](../hypotheses.md)

The main overlap is with **SEACrowd** for centralization and **Nuansa** for practical comparisons. The proposed study asks which rankings survive changes in source, then tests two specific interactions on matched scenarios. These are research questions, not claims that no other study has asked them.

| Source and evidence location | What it compares or provides | What to preserve or test here |
| --- | --- | --- |
| [Purwarianti and Crisdayanti (2019)](https://doi.org/10.1109/ICAICTA.2019.8904199), [§IV.A, Table I](https://arxiv.org/pdf/2009.05720) | Binary sentiment experiment on Indonesian texts from multiple platforms. IndoNLU cites this work for SmSA. | Cite for [corpus provenance](../../stages/04-public-datasets.md#smsa-provenance). The binary experiment is not a three-class SmSA baseline. |
| [IndoNLU (2020)](https://aclanthology.org/2020.aacl-main.85.pdf#page=3), §3.1.1, Table 1 and [dataset card](https://huggingface.co/datasets/indonlp/indonlu) | Defines the three-class SmSA benchmark and reports its split sizes. | RQ1–2: use the IndoNLU release for split definitions and keep aspect sentiment separate. |
| [SEACrowd (2024)](https://aclanthology.org/2024.emnlp-main.296.pdf), overview and benchmark description | Standardized regional resources and multi-task model evaluation | RQ1–3: reuse regional infrastructure. Add auditable comparisons between released systems and controlled adaptation under separate rules. |
| [IndoBERTweet (2021)](https://aclanthology.org/2021.emnlp-main.833.pdf), Table 1 and fine-tuning | Domain-specific vocabulary and Twitter pretraining. IndoLEM and SmSA use different labels and evaluation schemes. | RQ2, RQ5: compare B03 with the nominated group on the same supervision. Do not pool binary and three-class scores. |
| [NusaBERT (2025)](https://aclanthology.org/2025.sealp-1.2.pdf), pretraining and NLU evaluation | Extends IndoBERT vocabulary and training for regional coverage. Evaluates regional benchmarks including NusaX. | RQ2–3: distinguish regional transfer on translations from code mixing in natural comments. |
| [NusaX (2023)](https://aclanthology.org/2023.eacl-main.57.pdf), §§3.2–3.3 and split description | Stratified SmSA sampling, human translations, and parallel sentiment splits | RQ3: group by original before splitting or resampling. A language is not an independent copy of the sample. |
| [IndoRobusta (2022)](https://aclanthology.org/2022.sumeval-1.5.pdf), §§2–3 | IndoBERT and multilingual models on SmSA and EmoT under word translation perturbations and adversarial training | RQ3–4: separate model-targeted stress tests from shared speaker-validated transformations. |
| [Akbar et al. (2025)](https://doi.org/10.1109/ICIC68054.2025.11309449), abstract | ExtraTree, IndoBERT, and XLM-R under single- and multi-source adaptation | RQ3, RQ7: domain transfer and cost already have precedent. Verify exact splits, seed choice, and statistical procedures before comparing numbers. |
| [CheckList (2020)](https://aclanthology.org/2020.acl-main.442.pdf), test types and sentiment cases | Capability tests, invariance, and directional changes | RQ4: report both-correct pairs, then compare challenge penalties across two registers within each scenario. |
| [Yunitasari et al. (2019)](https://doi.org/10.22146/ijccs.41136), abstract | Indonesian tweet sentiment with sarcasm detection and feature extraction | RQ4: distinguish detecting sarcasm from predicting the author's sentiment in sarcastic text. |
| [Nuansa report](https://git.rasyidanaf.com/0xrsydn/nuansa/src/branch/main/docs/BENCHMARK_REPORT.md), social sets and public benchmark section | Released-system comparisons, paired sarcasm examples, and author-reported deduplication checks | RQ1, RQ4–5: preserve a historical condition where feasible. Independently audit exposure and preprocessing. Keep unavailable evaluations unreplicated. |

## What remains unverified

The current review supports the comparison design. It does not establish identical training resources, tuning budgets, seed policies, or statistical units across papers. Do not pool their headline scores. RQ6 requires our own shared nested subsets. For risk controls, see the [validity references](survey.md#validity-and-statistics).
