# When neutral predictions change model choice in Indonesian sentiment analysis

Working manuscript · 26 December 2026 · [Readiness review](../docs/stages/09-publication.md#public-paper-readiness) · [Blog post](public_blog.md)

## Abstract

Three-class sentiment models can predict neutral on tests that accept only positive and negative answers. How much does the scoring rule matter for model selection? We replayed two decision rules on the same saved predictions for two Indonesian binary sentiment tasks. On the official IndoLEM fold 0 test set, NusaBERT led IndoBERTweet when neutral counted as an error. IndoBERTweet led when each model had to choose a polarity. The ordering changed in all three training seeds. On PRDECT-ID, the mean differences between these encoders were smaller than the observed variation across seeds under both rules. The highlighted pair was selected after inspection. These exploratory comparisons show why a benchmark should specify the permitted outputs before comparing systems. Whether people would endorse the original neutral decisions remains open.

## 1. The evaluation question

Imagine a model that ranks neutral first, negative second and positive last. A binary test with negative gold counts the first choice as a miss. If the application requires a polarity, the same scores yield a correct answer. A model that often ranks neutral first has more decisions at stake. Whether it benefits depends on how often its preferred polarity matches the binary label and which classes gain or lose errors.

Three-class [SmSA](https://aclanthology.org/2020.aacl-main.85/) supervision makes this a practical issue for transfer to [IndoLEM](../docs/stages/04-public-datasets.md#indolem-fold-0). [Arief and Samsudin](https://doi.org/10.1109/ICIC60109.2023.10381911) discuss neutral sentiment in binary classification. [Mæhlum et al.](https://aclanthology.org/2024.cl4health-1.2/) restricted the possible responses to positive and negative in their binary evaluation. Here we keep the examples, gold labels and fitted models fixed. We ask whether two ways of decoding a model's output favor the same system.

## 2. Design

We evaluated [IndoLEM sentiment fold 0 and PRDECT-ID v1](../docs/stages/04-public-datasets.md). IndoLEM combines tweets and hotel reviews. The official test split contains 1,011 sentences. PRDECT-ID covers the full product-review corpus. The controlled populations apply the project's overlap filters and share examples with the official populations. We report them as sensitivity checks.

The [Track B protocol](track_b_public_v1.md) compares seven encoder packages under shared SmSA supervision and two classical references. For each encoder, we computed the metric separately for seeds 13, 37 and 71, then averaged. We selected [IndoBERTweet](https://aclanthology.org/2021.emnlp-main.833/) and [NusaBERT](https://aclanthology.org/2025.sealp-1.2/) for closer inspection after seeing ranks. The [full tables](track_b_public_v1_tables.md) retain the other systems. [Track A](track_a_v1.md) compares six released systems with different training histories. Its results informed Track B. We report it separately because the tracks share test items and differ in supervision.

The [primary decision](../src/sentbench/evaluation/metrics.py) takes the highest of three scores. A neutral prediction misses the binary gold label. We retain that example in the support of its true class. The secondary rule compares the negative and positive scores only, breaking ties in favor of negative. Both rules use macro-F1 averaged over the two gold classes.

We drew 10,000 paired bootstrap samples of connected groups with seed `20261215`. Each draw preserves the pairing of systems and fitted seeds. The descriptive 95% intervals condition on the fitted models. We also report the sample standard deviation of the paired seed differences. The intervals have no adjustment for pair selection or multiple comparisons.

## 3. Results

Each gap is **IndoBERTweet minus NusaBERT** in macro-F1 units. Positive values favor IndoBERTweet. The [paired results](track_b_public_v1_tables.md#exploratory-binary-gaps-indobertweet-minus-nusabert) include every seed and both population definitions.

| Official population | Decision rule | Mean gap | 95% group interval | Paired seed SD |
| --- | --- | ---: | ---: | ---: |
| IndoLEM fold 0 | Unrestricted | −0.0231 | [−0.0440, −0.0027] | 0.0026 |
| IndoLEM fold 0 | Polarity only | +0.0501 | [+0.0316, +0.0693] | 0.0389 |
| PRDECT-ID | Unrestricted | −0.0039 | [−0.0083, +0.0006] | 0.0099 |
| PRDECT-ID | Polarity only | −0.0069 | [−0.0111, −0.0026] | 0.0088 |

On IndoLEM, all three seed gaps changed sign under forced polarity, on both the official and controlled populations. The forced advantage varied considerably by seed. On PRDECT-ID, both mean gaps were within seed noise. Even the forced gap, whose group interval excludes zero, falls below the paired seed SD.

### Which decisions changed?

On official IndoLEM, IndoBERTweet predicted neutral on 36.56% of decisions and NusaBERT on 31.06%. Across fitted seeds, forcing a polarity matched gold on 837 of 1,109 previously neutral IndoBERTweet decisions and 639 of 942 for NusaBERT. These counts refer to [decisions across fits](track_b_public_v1_tables.md#binary-label-space). The same sentence can contribute several times. Each model chose its own neutral subset. These proportions cannot tell us which model resolves the same ambiguous cases better.

### A different outcome for released systems

On the same official IndoLEM fold, the [Nuansa ensemble minus Nuansa Large gap](track_a_v1_tables.md#ensemble-gaps) was −0.0245 [−0.0424, −0.0066] under unrestricted scoring. Under forced polarity, the gap was +0.0020 [−0.0108, +0.0153]. The apparent ensemble lead is sampling noise. Nuansa reports exposure to the source families. This comparison describes released systems under two rules.

## 4. Interpretation and limits

Decide whether the application allows neutral before choosing a system. If the answer is uncertain, report both rules, neutral rates and paired gaps. A higher forced score measures agreement with binary labels. It cannot establish that an author expressed a polarity. Even the [association with question marks](track_b_public_v1_tables.md#indonesian-surface-cues) differed across sources. Intent requires separate evidence.

Each interval estimates one model gap under one rule. A test of the change would require the difference of the two gaps within each paired draw. Subtracting interval endpoints would ignore dependence. The analysis here supports an observed ordering change only. A fresh prespecified comparison would be needed for confirmation.

The study covers one IndoLEM fold and a public product-review corpus. The controlled variants share items with their parent populations. Exposure to pretraining material remains uncertain. We cannot infer deployment performance, isolate tokenizer effects or answer the [independent C1–C3 questions](../docs/research/hypotheses.md). No IGAR reviews or guide-trial items enter these results.

## Reproducibility and disclosure

| Evidence | Specification and configuration | Table generation and verification |
| --- | --- | --- |
| Track A | [Plan](track_a_v1.md), [suite](../configs/benchmarks/reference-v0.yaml), inference seed 42, revision `19e2b39` | [Renderer](../scripts/track_a_tables.py), [coverage and replay](experiment_log.md#public-track-a-v1--2026-12-20) |
| Track B | [Plan](track_b_public_v1.md), [final fits](../configs/benchmarks/track-b-final.toml), [public evaluation](../configs/benchmarks/track-b-public.toml), revision `31b2722` | [Renderer](../scripts/track_b_public_tables.py), [audit and replay](experiment_log.md#track-b-public-evaluation--results-2026-12-20) |

The recorded offline replays reproduced the aggregate tables. The [source audit](../docs/stages/04-public-datasets.md#research-use-evidence) describes provenance and usage restrictions. Share permitted aggregates and code only. Keep examples, per-item predictions, checkpoints and approval correspondence private.
