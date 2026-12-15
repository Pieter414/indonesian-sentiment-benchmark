# Stage 8: Test transfer, robustness, and efficiency

[Previous: controlled adaptation](07-controlled-adaptation.md) · [Roadmap](../roadmap.md) · [Next: publication](09-publication.md)

Choose experiments that distinguish competing explanations for Release 1 observations. Record predictions before each run. Keep findings developed on the pilot exploratory until tested on fresh examples.

## 8A. Domain transfer

Compare in-source performance against product reviews, service reviews, social media, and buyer interactions. Report absolute scores and changes in the model gaps. Separate platform, brand, and domain shifts where the design supports them.

For leave-one-domain-out training, obtain distinct domain-labelled training material. Exclude held-out domains from fitting and tuning. An independent test collection cannot double as training material.

Target 3,000–5,000 independent natural comments overall if the precision analysis supports that expansion. Prioritize underrepresented languages and mixed text. Report how many new groups remain untouched by pilot analysis.

## 8B. Data efficiency

Start with IndoBERTweet, NusaBERT, and SEA-LION ModernBERT as candidate representatives. Freeze the selection criteria before examining test scores.

Use shared, nested training subsets of 5%, 10%, 25%, 50%, and 100%. Stratify by class and preserve source groups. Record realized sizes and subset seeds. Keep development and evaluation fixed. Distinguish variation across sampled subsets from variation across training seeds.

## 8C. Preprocessing and tokenization

Compare documented pipelines with raw input and isolate emoji expansion where supported. Record tokens per word and comment, unknown-token frequency where meaningful, and truncation. Compare the full population with the common untruncated subset. Check whether differences persist within similar domains and lengths.

## 8D. Behavioural robustness

| Test | Measures |
| --- | --- |
| Single examples | Accuracy or relevant class recall with support |
| Meaning-preserving pairs | Both-correct accuracy and prediction consistency |
| Meaning-changing pairs | Both-correct accuracy and correct transition rate |
| All-negative sarcasm | Negative recall |
| Neutral buyer questions | Neutral recall and proportion predicted negative |

Inspect representative disagreements using a predefined sampling rule. Distinguish annotation ambiguity, truncation, and preprocessing failures from model errors.

## 8E. Computational efficiency

Use the same hardware, software versions, precision policy, CPU thread count, input mixture, and documented batch sizes. Record system load, warmup, and concurrency. Disable prediction-cache reuse during measurement.

Measure batch-one latency, batched throughput, peak GPU memory, model storage, and training GPU-hours. Separate model-only and tokenization-inclusive timing. Synchronize GPU work and consume outputs inside the timed interval. Verify example counts, failures, and prediction agreement.

Alternate systems over at least five repetitions per condition. Report units, median, range, and the limiting resource. Investigate unexpected gains in a separate profiling run. Treat differences below run-to-run noise as indistinguishable. Evaluate ONNX, quantized, and alternate-precision systems separately for both quality and speed.

## 8F. Optional frozen representations

For Track C, freeze encoder weights and fit a shared lightweight classifier on authorized training splits. Specify layer, pooling, normalization, feature caching, regularization, and tuning budget. Include [SEA-LION-ModernBERT-Embedding-300M](https://huggingface.co/aisingapore/SEA-LION-ModernBERT-Embedding-300M) as a distinct training stage.

Later size comparisons can add [NusaBERT-large](https://huggingface.co/LazarusNLP/NusaBERT-large) and [SEA-LION-ModernBERT-600M](https://huggingface.co/aisingapore/SEA-LION-ModernBERT-600M).

## Completion checklist

- [ ] Each primary hypothesis has a recorded outcome or an explicit evidence gap.
- [ ] Test plausible alternative explanations and document unresolved confounders.
- [ ] Report sample support and separate uncertainty sources.
- [ ] Distinguish exploratory discoveries from fresh confirmatory results.
