# Stage 3: Verify end-to-end correctness

[Previous: harness](02-harness.md) · [Roadmap](../roadmap.md) · [Next: public datasets](04-public-datasets.md)

**Stage 3 complete · 2026-12-16.** The baseline, shuffled pass and offline replay passed at revision `d0ee57b`. The [human review](../../research/experiment_log.md#release-0-closeout) confirmed fixture v1 without corrections. Smoke accuracy cannot establish a model ranking.

## Review the smoke suite

Open [03-review.html](03-review.html) in a browser, or [deploy the standalone page manually](../../scripts/README.md#deploy-the-reviewer-manually). The page embeds the synthetic cases and requires no server or model. Have an Indonesian speaker review the fixture as follows:

1. Judge the author's sentiment from the text alone. Select **Negative**, **Neutral** or **Positive** (`1`, `2`, `3`). Use **Needs context** when the text is insufficient. After answering, compare with the proposal. Record corrections in the note box.
2. Use the arrow keys to navigate or click a number in the map. Flag uncertain examples (`F`). For pairs, label both sides and judge whether sentiment changes before seeing the proposals. For the two input checks, inspect the escaped strings and classify the input.
3. Use **Next pending** to find unanswered cases. Use the map filters to revisit flags and differences. The page saves progress in the current browser. **Export review → Download JSON** saves a portable backup; **Import review** restores it against the same fixture.
4. When all 100 are reviewed, use **Copy summary** to share the disposition. Keep the full backup and notes private. The reviewer does not rewrite the [source fixture](../../configs/datasets/release0.yaml) or approve a release. Resolve outstanding differences, then record the actual review date, fixture version, approved revision, and whether any corrections were needed in the [experiment log](../../research/experiment_log.md).

Keep every case in the `smoke` split and out of research splits. If the fixture changes, refresh the page and verify the new revision before release.

| IDs | What to check |
| --- | --- |
| `r001`–`r036` | Ordinary cases, informal spellings, questions and punctuation |
| `r037`–`r056` | Emoji, platform tags, placeholder mentions and URLs |
| `r057`–`r072` | Negation, Indonesian–English mixing, contrast, sarcasm and implicit complaints |
| `r073`–`r088` | Preserving pairs `p1`–`p3`, `p8`; changing pairs `p4`–`p7` |
| `r089`–`r098` | Repeated text under two IDs, whitespace, shared thread and long inputs |
| `r099`, `r100` | Empty and NUL-containing strings. Expect `empty_input` and `invalid_input`, respectively. |

Each system should return 100 statuses: 98 successful eligible rows, two declared failures on excluded rows and no missing rows. The last two rows test input handling. Their exclusion and failure counts overlap. The scorer permits comparisons only if the error IDs and categories match and every eligible row is scored.

```bash
uv sync --locked
uv run --locked sentbench validate --experiment release0
uv run --locked sentbench validate --experiment release0_shuffled
uv run --locked --offline pytest -q
```

These commands validate the configurations and exercise the pipeline without loading a checkpoint.

## Pinned classifier inputs

Use three [Track A systems](06-released-systems.md) to exercise different mappings and preprocessing:

| System | Index 0 | Index 1 | Index 2 | Distinguishing check |
| --- | --- | --- | --- | --- |
| [Nuansa-Base](../../configs/models/nuansa_base.yaml) | Negative | Neutral | Positive | Emoji and platform tags |
| [mdhugol](../../configs/models/mdhugol.yaml) | Positive | Neutral | Negative | Opposite polarity order, raw text |
| [CardiffNLP](../../configs/models/cardiff.yaml) | Negative | Neutral | Positive | Username and link normalization |

The manifests pin separate model and tokenizer revisions. Nuansa and CardiffNLP declare the labels in `config.json`. For mdhugol, the pinned release example interprets the generic `LABEL_n` indices. The [synthetic vector tests](../../tests/test_release0.py) check the three mappings against the same hand-computed confusion matrix. Never infer a mapping by maximizing accuracy.

Nuansa profile `1` follows the [pinned public processor](https://git.rasyidanaf.com/0xrsydn/nuansa/src/commit/6ea17ea5935d9797d522a0f7654173e982f82b1a/scripts/train_public.py). It expands known tags, collapses repeated emoji meanings and normalizes whitespace. Above 360 characters it keeps the first 230 and last 120 around an ellipsis. `token_count` measures the processed text before tokenizer truncation. Either kind of clipping sets `truncated`, excluding that ID from the shared untruncated slice.

## Execution and replay

The [baseline](../../configs/experiments/release0.yaml) uses one GPU, float32, batches of eight, a limit of 128 tokens and seed 42. It exercises identical text across different batches (`r089`, `r097`). The [second pass](../../configs/experiments/release0_shuffled.yaml) changes batch size to three and shuffles the actual adapter inputs with seed `20261215`. Run it only within the approved compute allowance. Both configurations disable individual retries so a batch failure remains visible.

The [verifier](../../src/sentbench/release0.py) checks the frozen configuration, inputs, gold, coverage, duplicate-text outputs and long-input truncation. The tolerance is **absolute difference ≤ 0.00001 per probability**, with identical decisions, errors, counts and truncation flags. A changed argmax fails even inside that tolerance. The verifier rebuilds the baseline report in a temporary directory containing only the manifest, gold and predictions, with CUDA hidden and the Hub offline. It compares metrics, comparisons and Markdown byte for byte, and compares Parquet slice rows by value.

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

- [x] Synthetic fixtures exercise all three classes, invalid inputs, and paired cases.
- [x] Local acceptance tests exercise all three mappings with simulated outputs.
- [x] Human review recorded for the frozen fixture.
- [x] Remote environment and compute allowance confirmed.
- [x] All three adapters complete remote smoke inference with coverage accounting.
- [x] Acceptance cases pass and artifacts identify the exact revisions.
- [x] Offline replay reproduces the smoke comparison and slice report.
