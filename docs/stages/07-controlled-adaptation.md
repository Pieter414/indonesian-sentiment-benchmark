# Stage 7: Compare controlled supervised adaptation

[Previous: released systems](06-released-systems.md) · [Roadmap](../roadmap.md) · [Next: extensions](08-extensions.md)

Track B compares pretrained model packages under shared supervision. A smaller or larger architecture, different tokenizer, and different pretraining corpus all contribute to the observed result.

## Candidate roster

| ID | Model or checkpoint | Role |
| --- | --- | --- |
| B00 | Training-set majority class | Trivial reference |
| B01 | Word and character TF-IDF with a linear classifier | Lexical reference |
| B02 | [indobenchmark/indobert-base-p1](https://huggingface.co/indobenchmark/indobert-base-p1) | Indonesian reference |
| B03 | [indolem/indobertweet-base-uncased](https://huggingface.co/indolem/indobertweet-base-uncased) | Social-media specialization |
| B04 | [LazarusNLP/NusaBERT-base](https://huggingface.co/LazarusNLP/NusaBERT-base) | Regional-language specialization |
| B05 | [FacebookAI/xlm-roberta-base](https://huggingface.co/FacebookAI/xlm-roberta-base) | Multilingual reference |
| B06 | [answerdotai/ModernBERT-base](https://huggingface.co/answerdotai/ModernBERT-base) | English and code pretraining control |
| B07 | [jhu-clsp/mmBERT-base](https://huggingface.co/jhu-clsp/mmBERT-base) | Modern multilingual comparison |
| B08 | [aisingapore/SEA-LION-ModernBERT-300M](https://huggingface.co/aisingapore/SEA-LION-ModernBERT-300M) | Southeast Asian pretrained encoder |

Fit the majority rule and TF-IDF vocabulary on training examples only. Fix the lexical feature ranges and classifier search before test access. Train a sentiment head for each encoder. Reserve embedding-tuned SEA-LION checkpoints for Track C.

Before the pilots, check the [encoder review](../research/benchmark-expansion.md#track-b-controlled-adaptation) for weight formats, tokenizer requirements, and runtime constraints. The proposed extensions leave B02–B08 and the [primary contrasts](../research/hypotheses.md) unchanged.

## Proposed training defaults

| Setting | Value before development feasibility checks |
| --- | --- |
| Supervision | Overlap-controlled SmSA, fixed training and development groups |
| Optimizer | AdamW |
| Learning-rate candidates | `1e-5`, `2e-5`, `5e-5` |
| Effective batch | 32 examples, with accumulation if needed |
| Maximum epochs | 5 |
| Initial maximum sequence length | 256 tokens, subject to a training-only length audit |
| Weight decay | 0.01 |
| Warmup ratio | 0.1 |
| Gradient clipping | 1.0 |
| Selection | Development macro-F1 only |
| Search seed | 42 |
| Final seeds | 13, 37, 71 |
| Decision | Argmax |

Use comparable search opportunities. Freeze evaluation cadence, optimizer details, checkpoint selection, tie handling, precision, and rules for failed trials before launching the grid. Record effective batch size, update steps, token counts, GPU-hours, and memory per run. Equal trial counts do not imply equal compute.

## Remote execution sequence

1. Overfit a synthetic batch to check the head, loss, and labels.
2. Run an IndoBERT development pilot and a ModernBERT-family pilot. Check gradients, convergence, checkpoint reload, and memory.
3. Estimate the full budget from the pilots. Lock the search protocol and exact eligible training IDs.
4. Search three learning rates for each of seven encoders with the search seed. Select settings using development scores only.
5. Retrain the selected configuration with three final seeds. Retain all seed results, including failed runs and their disposition.
6. Use the frozen scoring pipeline and the same compatible evaluation populations as Track A. Report the tracks separately.

The proposed grid contains `7 × 3 = 21` search runs and `7 × 3 = 21` selected-configuration runs. The planned total is 42 transformer runs, excluding smoke checks, pilots, classical models, retries, and extensions.

## Release 1 checklist

- [ ] Every model uses identical eligible examples and a documented training budget.
- [ ] Development-only selection and search history recorded.
- [ ] Both classical baselines and all final encoder seeds accounted for.
- [ ] Costs, warnings, and failed trials visible in the run records.
- [ ] Separate Track A and Track B tables reproduce from frozen outputs.
- [ ] Record which hypotheses survive and which follow-ups require a fresh holdout.
