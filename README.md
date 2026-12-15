# Indonesian Sentiment Benchmark

How well do Indonesian, Southeast Asian, and multilingual encoders handle real-world Indonesian sentiment? Which changes in domain, language style, and training data change their rankings?

**Stage 1 complete.** [Protocol v0.2](docs/research/protocol.md) records the research design and the checks required before experiments. Next: [build the Stage 2 harness](docs/stages/02-harness.md) with synthetic examples.

Start with the [documentation index](docs/README.md), the [nine-stage roadmap](docs/roadmap.md), or the [Stage 1 visualizer](docs/stages/01-progress.html).

| Directory | Contents |
| --- | --- |
| [docs](docs/README.md) | Research design, references, and implementation plan |
| [research](research/README.md) | Research decisions, predictions, and experiment records |
| [src/sentbench](src/sentbench/) | Python package structure for the evaluation harness |
| [configs](configs/README.md) | Configuration layout for the planned experiments |
| [manifests](manifests/README.md) | Rules for recording versions and provenance |
| [tests](tests/README.md) | Correctness checks planned for Release 0 |
| [scripts](scripts/README.md) | Reproducibility and remote run conventions |
| [results](results/README.md) | Output layout and sharing rules |

Use `uv` to manage Python. Run `uv lock --check` to check the project lock. The [proposed CLI](docs/stages/02-harness.md) belongs to Stage 2.

Run dataset builds, training, and evaluation on the remote GPU server. Keep test splits, row-level predictions, datasets, credentials, and checkpoints private.
