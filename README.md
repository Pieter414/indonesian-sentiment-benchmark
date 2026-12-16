# Indonesian Sentiment Benchmark

How well do Indonesian, Southeast Asian, and multilingual encoders handle real-world Indonesian sentiment? Which changes in domain, language style, and training data change their rankings?

**[Stage 3 automated checks passed](docs/stages/03-correctness.md).** The three-classifier baseline, shuffled pass and offline replay passed. Release 0 awaits the [human review record](docs/stages/03-correctness.md#review-the-smoke-suite).

## Try the harness

From the repository root, run:

```bash
uv sync --locked
uv run sentbench validate --experiment smoke
uv run sentbench predict --experiment smoke
uv run sentbench report --run smoke
```

Open `results/smoke/report.md`. The two toy classifiers and their probability average exercise the pipeline without model downloads. Rebuild the report with `--slice phenomena --draws 100` to try different analysis settings without repeating inference.

## Project guide

Start with the [documentation index](docs/README.md), the [nine-stage roadmap](docs/roadmap.md), or the [Stage 1 visualizer](docs/stages/01-progress.html).

| Directory | Contents |
| --- | --- |
| [docs](docs/README.md) | Research design, references, and implementation plan |
| [research](research/README.md) | Research decisions, predictions, and experiment records |
| [src/sentbench](src/sentbench/) | CLI, adapters, prediction cache, scoring, and reporting |
| [configs](configs/README.md) | Experiment, model, and dataset configurations |
| [manifests](manifests/README.md) | Rules for recording versions and provenance |
| [tests](tests/README.md) | Synthetic correctness and offline replay checks |
| [scripts](scripts/README.md) | Reproducibility and remote run conventions |
| [results](results/README.md) | Output layout and sharing rules |

Run dataset builds, training, and evaluation on the remote GPU server. Keep test splits, row-level predictions, datasets, credentials, and checkpoints private.
