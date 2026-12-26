# Indonesian Sentiment Benchmark

How well do Indonesian, Southeast Asian, and multilingual encoders handle real-world Indonesian sentiment? Which changes in domain, language style, and training data change their rankings?

**Early findings:** [What happens when a sentiment model can’t say “neutral”?](research/public_blog.md) · [Offline preview](research/public_blog.html) · [Evidence and limits](docs/stages/09-publication.md#early-findings-blog). On one Indonesian test split, changing the allowed answers reversed the order of two models in all three training runs. The product-review comparison was inconclusive.

Independent annotation and IGAR work are on hold. The [Indonesian guide trial](research/experiment_log.md#p05a--f2-closeout--2026-12-22) is complete and v0.1 is approved. The Stage 4 four-source audit and [Track B supervision freeze](research/experiment_log.md#p04e--stage-4-closeout--2026-12-16) passed. Open the [dataset audit dashboard](docs/stages/04-audit.html) locally for a synthetic preview.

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

The [V2 proposal](docs/research/v2-roadmap.md) brings public Indonesian sentiment benchmarks together for four model comparisons. The [deferred V3 roadmap](docs/research/v3-roadmap.md) covers independent annotation, natural comments, and matched diagnostics.

Open the [100-example reviewer](docs/stages/03-review.html) in a browser for offline annotation, or follow the [manual deployment guide](scripts/README.md#deploy-the-reviewer-manually).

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
