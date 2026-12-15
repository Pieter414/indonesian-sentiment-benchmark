# Stage 2: Build the evaluation harness

[Previous: protocol](01-protocol.md) · [Roadmap](../roadmap.md) · [Next: correctness](03-correctness.md)

**Complete for synthetic fixtures.** The harness saves predictions independently of gold annotations. You can change the reporting slices or bootstrap draw count without weights, configuration files, or a GPU. Real classifier checks belong to Stage 3.

## Run the synthetic experiment

Run these commands from the project root. The [smoke experiment](../../configs/experiments/smoke.yaml) uses two deterministic word-voting fixtures with opposite native label orders and an equal-weight probability ensemble.

```bash
uv sync --locked
uv run sentbench validate --dataset smoke
uv run sentbench validate --experiment smoke
uv run sentbench predict --experiment smoke
uv run sentbench score --run smoke
uv run sentbench compare --run smoke
uv run sentbench report --run smoke
```

Open `results/smoke/report.md`. Expect nine requested IDs per system. One item needs missing context, so it receives a prediction but stays out of the eight eligible examples. A deliberately short length limit exercises truncation. These fixtures are for correctness only.

```mermaid
flowchart LR
    A[Validate YAML and split groups] --> B[Predict text only]
    B --> C[Save aligned probabilities]
    A --> D[Save private gold metadata]
    C --> E[Join by ID and score]
    D --> E
    E --> F[Compare groups]
    F --> G[Markdown report]
```

## Replay an existing run

`predict` defaults to the experiment name as the output directory. Supply `--run another_name` to keep a second run. Reusing a name replaces that run and clears its derived reports. Only successful batches enter `results/.cache/`. Rerunning resumes matching batches and recomputes the ensemble.

`score`, `compare`, and `report` each start from [saved artifacts](../../results/README.md). For these commands `--experiment` is an alias for `--run`. Overrides apply to one invocation. `report` also rebuilds scores and comparisons, so you can skip the two intermediate commands.

```bash
uv run --offline sentbench report --run smoke --slice domain --slice phenomena --draws 100
```

Choose `domain`, `platform`, `language`, or `phenomena`. The shared untruncated subset includes only IDs that fit every participating system. To compare two binary protocols on three-class scores, pass `--binary-rule unrestricted` or `--binary-rule polarity_only` on a compatible saved run.

The report uses an unweighted descriptive macro-F1 and a paired 95% percentile interval. The bootstrap samples entire connected source and thread groups with a fixed seed. It skips draws missing a gold class and reports the valid count. These intervals do not implement the later domain-weighted C1 or register-interaction C2–C3 studies.

Missing or duplicated IDs, changed gold, and modified predictions block scoring. Explicit prediction failures remain in coverage. Accuracy uses successful eligible rows. Incomplete systems are withheld from pairwise comparison. Both-correct pair accuracy counts a failed member as a failed pair.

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
| `Example` | Stable ID, text, split, domain, platform, language, phenomena, annotation status, gold label where eligible, source group, thread, pair, optional target and context |
| `ModelInput` | Opaque ID and text only. The sentence task excludes context and target fields. |
| `Prediction` | Example and model IDs, status, decision, canonical probabilities, token count before truncation, truncation flag, and error category. Parquet also stores the run ID. |
| `ModelManifest` | Checkpoint, tokenizer, immutable revisions, adapter, task, label mapping evidence, head status, preprocessing version, and decision rule |
| `DatasetManifest` | Population, source, license, version, task, selected split, and audit version |
| `ExperimentConfig` | One dataset, model names, optional ensemble name, inference and scoring settings |
| `RunManifest` | Resolved inputs, configuration, software, hardware, code revision, output fingerprints, seed, and completion counts |

## Check a real model configuration

The [CardiffNLP manifest](../../configs/models/cardiff.yaml) pins both revisions and cites evidence for its trained classification head and output order. Validate the declaration locally:

```bash
uv run sentbench validate --experiment cardiff_preflight
```

This reads YAML only. The [remote preflight](../../scripts/README.md) separately checks the loaded architecture, weights, head width, and label mapping. See [configuration rules](../../configs/README.md) to register another model.

## Module responsibilities

| Location under `src/sentbench/` | Responsibility |
| --- | --- |
| `cli.py`, `schemas.py`, `registry.py` | Parse commands, validate contracts, and resolve model and dataset entries |
| `datasets/` | Load sources, validate splits, and link related examples |
| `adapters/`, `preprocessing/` | Apply model-specific input rules and return aligned outputs |
| `training/` | Reserved for Stage 7 adaptation and later frozen probes |
| `inference/` | Batch, save, resume, and account for predictions |
| `evaluation/` | Join IDs, score examples and pairs, compare systems, and estimate uncertainty |
| `reporting/` | Render Markdown tables from saved scores and run metadata |

The default environment includes Typer, Pydantic, PyYAML, Polars, and NumPy. Only the optional `hf` extra installs PyTorch and Transformers.

## Completion checklist

- [x] A new checkpoint using an existing adapter only needs configuration.
- [x] Reject incompatible tasks, unknown mappings, and unverified released heads.
- [x] Predict without gold labels. Save one status per requested ID.
- [x] Key the cache by input fingerprint, model and tokenizer revisions, preprocessing, adapter version, precision, context policy, and inference settings.
- [x] Invalidate caches for changed inputs or inference settings. Reuse predictions for scoring-only changes.
- [x] Reproduce scores from saved predictions and matching gold with no GPU or model access.

The [local tests](../../tests/test_harness.py) cover these checks with synthetic examples and simulated checkpoint metadata. Stage 3 still requires independent review of the larger smoke suite and real remote runs.
