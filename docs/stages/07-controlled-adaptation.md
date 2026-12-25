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

## Development pilots · 2026-12-20

**[Both pilots completed](../../research/experiment_log.md#track-b-development-pilots--results-2026-12-20).**
Use [offline replay](../../scripts/README.md#track-b-development-replay) to
inspect the results. The two training attempts are spent.

**Scope.** Two one-epoch feasibility runs, B02 then B06 on the same free RTX
3060. No test access, tuning, grid runs, classical fits or retries. Keep the
[existing hypotheses](../research/hypotheses.md) and evaluation rules.
The [pilot plan](../../configs/benchmarks/track-b-pilots.toml) fixes the
supervision and file checksums; the [roster](../../src/sentbench/roster.py)
supplies the Stage 1 model and tokenizer revisions. Require a clean checkout
and locked environment. Keep all outputs in `private/training/track-b-pilots-v1/`.

**Expectation.** Both models should fit in memory, learn the synthetic labels
and reduce mean training loss from the first 32 to the last 32 updates.
IndoBERT may reach higher validation macro-F1 after one epoch given its
Indonesian pretraining. ModernBERT could compensate through transfer, or
require more tokens per example. These pilots measure feasibility; one seed
cannot establish a ranking or choose a model for the independent comparison.

**Procedure.** In the isolated server checkout set `HF_HUB_OFFLINE=1` and use
`uv run --offline --no-sync python -m sentbench.training ACTION`:

1. `prepare` with CUDA hidden: check the four-source authorization records,
   exact frozen SmSA IDs and content, eligibility and split separation.
   Load only pinned files, with remote code disabled, weights-only loading
   for IndoBERT and safetensors for ModernBERT. Discard the BERT pooler and
   masked LM head. Audit token counts and clipping on training inputs only.
2. `smoke` on one GPU: overfit six synthetic sentences for 48 updates.
   Require falling loss, six correct decisions, finite nonzero gradients
   and a strict checkpoint reload for each architecture. Reinitialize both
   encoders and heads before development training.
3. `pilot` on that GPU reserves both attempts before training. Use raw text,
   each pinned tokenizer, right padding, 256 tokens including specials,
   first-token hidden state, dropout 0.1 and a fresh linear three-class head
   in canonical order. Fine-tune all layers using SDPA and BF16 autocast,
   FP32 parameters and validation. Seed 42 fixes initialization and a common
   shuffle of sorted IDs. AdamW (β = 0.9/0.999, ε = 1e-8) decays matrices
   only. Accumulate microbatches of eight, divide summed cross-entropy by
   the actual window size (32, final 24), clip global norm at 1.0 and make
   329 optimizer steps. Warm up linearly for 33 steps to 2e-5 then decay
   linearly to zero. Record synchronized fit time, peak PyTorch memory,
   training loss, gradient norms, token counts and checkpoint hashes.
4. Score the sole end-of-epoch checkpoint by validation argmax macro-F1.
   Reload into a fresh model and require identical labels and absolute
   probability differences ≤1e-6 on all 1,252 validation rows. Stop on any
   error. Run `replay` with CUDA hidden to recompute metrics from private
   probabilities without loading a model. Review costs before proposing the
   grid; pilot checkpoints are excluded from final comparisons.

## Seven-encoder search protocol · 2026-12-20

[Readiness checks passed](../../research/experiment_log.md#track-b-search-readiness--results-2026-12-20).
The [search results](../../research/track_b_search_v1.md) cover all 105
development evaluations. The search allowance is spent. Use [offline
verification](../../scripts/README.md#track-b-search-verification) for replay.

The [search settings](../../configs/benchmarks/track-b-search.toml) extend
the pilot settings. Keep the same `frozen01` fingerprints, raw text, 256-token
limit, canonical labels, optimizer, dropout, precision, effective batch and
shuffle policy. Use the seven Stage 1 revisions and the [additional file
hashes](../../manifests/public/track-b-search-files.json). Each model must
pass offline loading, training-only tokenization, synthetic overfitting,
maximum-length training and reload verification before any trial.

Search each encoder independently at `1e-5`, `2e-5` and `5e-5`. Start every
trial from the original encoder with a fresh head, seed 42. Run all five
epochs (1,645 updates, 165 linear warmup steps, then linear decay). Evaluate
the full validation split in FP32 after each epoch. Keep all five private
probability files and strictly reload each new best checkpoint. Isolate
reload randomness from training. Select by unrounded validation macro-F1,
then earlier epoch, then lower learning rate. Selection requires offline
replay of all 105 evaluations, the winning checkpoint hash for each trial
and a complete 21-trial inventory.

The [runner](../../src/sentbench/training/search.py) reserves each trial once
and locks its GPU within the worktree. Failed or interrupted attempts retain
their directories. Stop and review failures; no automatic retry, roster
reduction or replacement. No test split, pilot checkpoint or Track A score
enters selection. A separate decision is required for final seeds 13, 37
and 71. Use each encoder's selected epoch with the five-epoch scheduler
horizon intact. The majority and lexical references remain separate.

## Final seeds · 2026-12-20

**[All 21 runs completed](../../research/experiment_log.md#track-b-final-seeds--results-2026-12-20).**
The [validation table](../../research/track_b_final_v1.md) reports all
three seeds per encoder. Use [offline replay](../../scripts/README.md#track-b-final-seeds)
to verify them. The training allowance is spent.

The [final configuration](../../configs/benchmarks/track-b-final.toml)
pins the search settings, all trial reports and the exact validation
selection. The [runner](../../src/sentbench/training/final.py) reproduces
the seven choices, then pairs each with seeds 13, 37 and 71. Each run starts
from the verified pretrained weights and a fresh head. Seed controls head
initialization, dropout and the shared shuffle of sorted training IDs.
Retain the search optimizer, 1,645-step horizon and 165-step warmup even
when training ends early. Each epoch consumes all 10,520 training examples.

| Encoder | Rate | Stop epoch | Updates per seed |
| --- | ---: | ---: | ---: |
| B02 IndoBERT | 5e-5 | 4 | 1,316 |
| B03 IndoBERTweet | 5e-5 | 3 | 987 |
| B04 NusaBERT | 5e-5 | 2 | 658 |
| B05 XLM-R | 2e-5 | 5 | 1,645 |
| B06 ModernBERT | 5e-5 | 3 | 987 |
| B07 mmBERT | 5e-5 | 4 | 1,316 |
| B08 SEA-LION ModernBERT | 5e-5 | 3 | 987 |

Score validation once per run at the fixed endpoint. Strictly reload the
checkpoint, require identical decisions and maximum absolute probability
change ≤1e-6, then replay from saved probabilities. Preserve every seed and
report mean and sample standard deviation of validation macro-F1. No seed,
epoch or rate can be reselected. These results describe training variation
on the development split already used for tuning. Test inference, classical
baselines and the independent comparison remain separate.

For each package, scale the median observed search trial duration by the
selected epoch divided by five. Balance the two queues using the analogous
maximum durations. Allow 25% headroom on the longer queue, round the
combined allowance up to tenths of a GPU-hour and reserve ten seconds per
GPU for shutdown. This approximation scales startup and validation costs
with the epoch count. Stop dispatch on error, preserve partial records and
never retry an interrupted attempt automatically.

## Public evaluation

The [frozen public comparison](../../research/track_b_public_v1.md) covered
two fitted references and all 21 encoder checkpoints. The [results and audit](../../research/experiment_log.md#track-b-public-evaluation--results-2026-12-20)
account for all 184 classifier–population combinations. The inference
allowance is closed. Use [offline replay](../../scripts/README.md#track-b-public-evaluation)
to verify saved outputs. Preserve all private records.

## Release 1 checklist

- [x] Every model uses identical eligible examples and a documented training budget.
- [x] Development-only selection and search history recorded.
- [x] Both classical baselines and all final encoder seeds accounted for.
- [x] Costs, warnings, and failed trials visible in the run records.
- [x] Separate public [Track A](../../research/track_a_v1_tables.md) and [Track B](../../research/track_b_public_v1_tables.md) tables reproduce from frozen outputs.
- [ ] Complete the independent pilot and matched diagnostics before testing C1–C3.
- [ ] Record which hypotheses survive and which follow-ups require a fresh holdout.
