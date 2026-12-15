# Stage 3: Verify end-to-end correctness

[Previous: harness](02-harness.md) · [Roadmap](../roadmap.md) · [Next: public datasets](04-public-datasets.md)

Release 0 tests the harness. Smoke accuracy cannot establish a model ranking.

## Build the smoke suite

Prepare about 100 synthetic, manually reviewed cases. Include ordinary sentiment, slang, emoji, punctuation, questions, negation, code mixing, long inputs, identical text with different IDs, and both kinds of pairs. Mark invalid and empty inputs with expected execution outcomes. Keep this suite out of all research splits.

Use three [Track A systems](06-released-systems.md) to exercise different mappings and preprocessing:

| System | Index 0 | Index 1 | Index 2 | Distinguishing check |
| --- | --- | --- | --- | --- |
| Nuansa-Base | Negative | Neutral | Positive | Emoji and platform tags |
| mdhugol | Positive | Neutral | Negative | Opposite polarity order |
| CardiffNLP | Negative | Neutral | Positive | Username and link normalization |

Verify the mapping against each pinned release. Use synthetic score vectors with known answers to check conversions. Never infer a mapping by maximizing test accuracy.

## Acceptance cases

| Intervention | Expected observation |
| --- | --- |
| Permute native output indices | Canonical scores, labels, and metrics stay correct. |
| Shuffle input order or vary batch size | ID-aligned predictions agree within declared numerical tolerance. |
| Duplicate, omit, or fail a row | The report distinguishes duplicate keys, missing rows, and explicit failures. |
| Load a newly initialized or mismatched head | Track A rejects the checkpoint. |
| Change preprocessing or tokenizer revision | The old cache cannot satisfy the new request. |
| Change a reporting slice only | The scorer reuses saved predictions. |
| Compare with a hand-computed confusion matrix | Class metrics, macro-F1, negative recall, and negative FPR agree. |
| Reverse component order and permute ensemble labels | Averaging matches a hand-calculated, ID-aligned reference. |
| Score a binary task with three outputs | The scorer requires an explicit binary protocol. |
| Make both members of a pair consistently wrong | Consistency can pass but both-correct accuracy fails. |
| Replay with model access disabled | Saved predictions reproduce the same metrics and report tables. |

## Release 0 checklist

- [ ] Synthetic fixtures exercise all three classes, invalid inputs, and paired cases.
- [ ] All three adapters complete remote smoke inference with coverage accounting.
- [ ] Acceptance cases pass and artifacts identify the exact revisions.
- [ ] Offline replay reproduces the smoke comparison and slice report.
