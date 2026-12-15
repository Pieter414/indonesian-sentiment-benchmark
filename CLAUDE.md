# Indonesian Sentiment Benchmark

Start with [docs/README.md](docs/README.md) and the [roadmap](docs/roadmap.md). Check the current protocol status before interpreting any result.

- Use `uv` for Python and dependency changes. Generate `uv.lock` with `uv`.
- Keep adapters independent of gold labels. Preserve prediction replay without model access.
- Record hypotheses, seeds, and configuration revisions before experiments. Keep the protocol and results in separate revisions.
- Use synthetic fixtures locally. Run dataset builds, training, and model evaluation on the remote GPU server.
- Never inspect or access any `data/` directory, including through scripts. Keep datasets, private tests, row-level predictions, checkpoints, credentials, and identifying information out of Git and external services.

## Remote

The planned server has two NVIDIA RTX 3060 GPUs with 12 GB of VRAM each. Budget each job for one device. Verify availability, the host, repository path, execution prefix, GPU allowance, and aggregate-result return method before Stage 3. Record run summaries in [research/experiment_log.md](research/experiment_log.md). See [scripts/README.md](scripts/README.md) for the handoff procedure.
