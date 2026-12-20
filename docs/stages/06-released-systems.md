# Stage 6: Compare released sentiment systems

[Previous: independent benchmark](05-independent-benchmark.md) · [Roadmap](../roadmap.md) · [Next: controlled adaptation](07-controlled-adaptation.md)

Track A asks which released system works best without further training. Freeze the documented configuration for each system before comparing it to a common-input ablation.

## Candidate roster

| ID | System | Checkpoint or construction |
| --- | --- | --- |
| A01 | Nuansa-Base | [0xrsydn/nuansa-base](https://huggingface.co/0xrsydn/nuansa-base) |
| A02 | Nuansa-Large | [0xrsydn/nuansa-large](https://huggingface.co/0xrsydn/nuansa-large) |
| A03 | Nuansa ensemble | Average the canonical softmax probabilities of A01 and A02 with equal weight, as shown in the [release example](https://huggingface.co/0xrsydn/nuansa-base) |
| A04 | CardiffNLP | [cardiffnlp/twitter-xlm-roberta-base-sentiment](https://huggingface.co/cardiffnlp/twitter-xlm-roberta-base-sentiment) |
| A05 | Indonesian BERT | [mdhugol/indonesia-bert-sentiment-classification](https://huggingface.co/mdhugol/indonesia-bert-sentiment-classification) |
| A06 | Indonesian RoBERTa | [w11wo/indonesian-roberta-base-sentiment-classifier](https://huggingface.co/w11wo/indonesian-roberta-base-sentiment-classifier) |

The [Track A integration plan](../research/benchmark-expansion.md#assemble-track-a-from-verified-components) covers reusing v0 predictions, adding A02 and A06, and deriving A03 from A01 and A02 alone. The [checkpoint review](../research/benchmark-expansion.md#track-a-released-sentiment-systems) lists the remaining provenance checks for optional clapAI classifiers.

## A02 and A06 admission check · 2026-12-20

**Scope:** the [reviewed synthetic fixture](03-correctness.md) only. The
researcher requested GPU experiments after the two-stage replay passed.
Use the [baseline](../../configs/experiments/track_a_smoke.yaml) and
[shuffled](../../configs/experiments/track_a_smoke_shuffled.yaml) once each,
sequentially on the same free RTX 3060. Keep v0 and Stage 3 outputs intact.
This checks adapter correctness before a new public comparison. Smoke accuracy
does not support ranking claims.

The pinned [A02](../../configs/models/nuansa_large.yaml) and
[A06](../../configs/models/indonesian_roberta.yaml) heads loaded on CPU
with no missing, unexpected or mismatched weights. The pinned label orders
are negative/neutral/positive and positive/neutral/negative respectively.
Use Nuansa preprocessing v1 with A02 and the release card's raw pipeline
with A06. The server checked each `model.safetensors` against its Hub LFS
SHA-256 before loading:

| Model | SHA-256 |
|---|---|
| A02 | `2e7c064a6a2401467c3e81702ae4eca203ee355c25cecd3d43238be27eff359b` |
| A06 | `04bdb7325603e8d7c820b26873c6ed75cea8b7e3410fab17773d02ea9bf504bd` |

**Prediction:** changing order and batch size preserves decisions, error
categories and tokenization. Padding or floating-point differences could
shift scores or flip a near tie. Use float32, seed 42, length 128, batch
sizes 8 then 3, shuffle seed `20261215`, no retries. Require all 98 eligible
cases, exactly the two declared input errors, no missing or cached cases,
and absolute probability differences at most `1e-5`. Check duplicates and
truncation. Stop on any discrepancy.

On the authorized server, use `sentbench predict --experiment NAME` with
`NAME=track_a_smoke`, check coverage, then use `track_a_smoke_shuffled`.
With CUDA hidden and the Hub offline, run `sentbench report --run track_a_smoke`
and `python -m sentbench.release0 --track-a --shuffled` through
`uv run --offline --no-sync`. Keep per-item outputs private.

## Admission and execution

1. Pin the model and tokenizer separately. Record the evidence for task-specific training, class indices, maximum input length, preprocessing, and known data exposure.
2. Reject missing or randomly initialized classification heads. Resolve contradictory mappings from release evidence before scoring.
3. For Nuansa, verify the exact emoji and platform-tag expansion code. For CardiffNLP, verify the documented username and URL handling. Record unavailable processors as deviations.
4. Run each component with its own tokenizer and processor. Align IDs, canonical class order, and score semantics before averaging. Verify whether the release averages probabilities or logits. Report missing components.
5. Reuse the same eligible inputs, [binary protocols](../research/protocol.md), and fixed argmax decision across comparable conditions.

## Experiment matrix

The [public Track A plan](../../research/track_a_v1.md) covers the first
six-system comparison. [A1 results](../../research/track_a_v1_tables.md)
are complete for the frozen inputs. The inference allowance is spent.

| ID | Evaluation | Output |
| --- | --- | --- |
| A1 | Public datasets | Official and overlap-controlled reference tables with exposure status |
| A2 | Independent natural comments | Primary macro-F1 and per-domain performance |
| A3 | Single diagnostics | Case-level accuracy or recall with class counts |
| A4 | Paired diagnostics | Both-correct accuracy and transformation failures |
| A5 | Common minimally modified input | Within-system change relative to documented preprocessing |

For each system, report separate columns for SmSA, the natural pilot, each domain, and specific diagnostics. Identify the metric and support for each column. Never combine them into an overall winner score.

## Completion checklist

- [ ] Six systems evaluated on compatible tasks, with unresolved reproduction issues visible.
- [ ] Private predictions cover each requested ID or explicitly record failure.
- [ ] Documented and common-input conditions remain distinct.
- [ ] Reproduce all comparison tables offline.
- [ ] Keep Track B configuration and selection independent of Track A test outcomes.
