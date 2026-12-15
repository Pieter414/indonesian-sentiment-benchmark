# Stage 2: Build the evaluation harness

[Previous: protocol](01-protocol.md) · [Roadmap](../roadmap.md) · [Next: correctness](03-correctness.md)

The core requirement is offline scoring. A researcher must be able to change a slice definition or recompute confidence intervals without loading a model.

## Proposed command interface

These commands describe the target interface. The package structure exists; the commands have not been implemented.

```bash
uv run sentbench validate --dataset smsa
uv run sentbench predict --experiment smoke
uv run sentbench score --run smoke
uv run sentbench compare --experiment smoke
uv run sentbench report --experiment smoke
```

## Processing boundaries

```text
Dataset manifest and source records
    └── Validation and overlap audit
        ├── Permitted inputs → Adapter → Saved predictions ─┐
        └── Private labels and annotation metadata ─────────┤
                                                          ↓
                                              Join by stable ID
                                                          ↓
                                          Score → Compare → Report
```

Keep all model-specific logic inside adapters and preprocessing profiles. The scorer sees canonical labels and scores. Only the scorer and authorized analysis steps can join test predictions with gold metadata.

## Contracts

| Contract | Required information |
| --- | --- |
| `Example` | Stable ID, text, task, split, provenance, domain, platform, language, phenomena, annotation status, gold label where eligible, source group, thread, pair, optional target and context |
| `ModelInput` | Opaque ID, text, and only the context or target permitted by the task |
| `Prediction` | Example ID, run and model identifiers, decision, full aligned scores when available, score type, token counts, truncation, execution status, and error category |
| `ModelManifest` | Checkpoint, tokenizer, immutable revisions, adapter, task, label mapping evidence, head status, preprocessing version, and decision rule |
| `DatasetManifest` | Source, license, version, fingerprint, task, split definitions, grouping policy, and audit version |
| `ExperimentConfig` | Selected systems, datasets, tracks, preprocessing conditions, budgets, seeds, and compatible evaluation protocols |
| `RunManifest` | Resolved inputs, configuration, software, hardware, code revision, output fingerprints, seed, and completion counts |

### Illustrative manifest

This example requires resolved revisions and a verified processor version before use.

```yaml
name: nuansa_base
track: released_classifier
model_id: 0xrsydn/nuansa-base
revision: "<model-commit>"
tokenizer_revision: "<tokenizer-commit>"
adapter: hf_sequence_classifier
task: sentiment_3class
canonical_labels: [negative, neutral, positive]
output_index_to_label:
  0: negative
  1: neutral
  2: positive
preprocessing:
  profile: nuansa_documented
  version: "<processor-version>"
decision_rule: argmax
save_full_scores: true
```

## Module responsibilities

| Location under `src/sentbench/` | Responsibility |
| --- | --- |
| `cli.py`, `schemas.py`, `registry.py` | Parse commands, validate contracts, and resolve model and dataset entries |
| `datasets/` | Load sources, validate splits, and link related examples |
| `adapters/`, `preprocessing/` | Apply model-specific input rules and return aligned outputs |
| `training/` | Fit classical baselines, encoders, and later frozen probes on authorized splits |
| `inference/` | Batch, save, resume, and account for predictions |
| `evaluation/` | Join IDs, score examples and pairs, compare systems, and estimate uncertainty |
| `reporting/` | Render tables and figures from saved scores and run metadata |

Use `uv` for dependencies. Proposed libraries are PyTorch and Transformers for encoders, scikit-learn for classical baselines, YAML and Pydantic for configuration, and Typer for commands. Use Polars with Parquet for predictions, NumPy and SciPy for statistics, and Matplotlib and Seaborn for figures. Use pytest and Ruff for development.

Keep optional GPU dependencies out of the scoring path. Start with file-based run records. Add libraries when their modules need them.

## Completion checklist

- [ ] A new checkpoint using an existing adapter only needs configuration.
- [ ] Reject incompatible tasks, unknown mappings, and unverified released heads.
- [ ] Predict without gold labels. Save one status per requested ID.
- [ ] Key the cache by input fingerprint, model and tokenizer revisions, preprocessing, adapter version, precision, context policy, and inference settings.
- [ ] Invalidate caches for changed inputs or inference settings. Reuse predictions for scoring-only changes.
- [ ] Reproduce scores from saved predictions and the matching gold manifest with no GPU or model access.
