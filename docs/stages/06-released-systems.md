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

## Admission and execution

1. Pin the model and tokenizer separately. Record the evidence for task-specific training, class indices, maximum input length, preprocessing, and known data exposure.
2. Reject missing or randomly initialized classification heads. Resolve contradictory mappings from release evidence before scoring.
3. For Nuansa, verify the exact emoji and platform-tag expansion code. For CardiffNLP, verify the documented username and URL handling. Record unavailable processors as deviations.
4. Run each component with its own tokenizer and processor. Align IDs, canonical class order, and score semantics before averaging. Verify whether the release averages probabilities or logits. Report missing components.
5. Reuse the same eligible inputs, [binary protocols](../research/protocol.md), and fixed argmax decision across comparable conditions.

## Experiment matrix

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
