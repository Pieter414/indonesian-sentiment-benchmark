# Indonesian Sentiment Benchmark

Start with [docs/README.md](docs/README.md) and the [roadmap](docs/roadmap.md). Check the current protocol status before interpreting any result.

- Use `uv` for Python and dependency changes. Generate `uv.lock` with `uv`.
- Keep adapters independent of gold labels. Preserve prediction replay without model access.
- Record hypotheses, seeds, and configuration revisions before experiments. Keep the protocol and results in separate revisions.
- Use synthetic fixtures locally. Run dataset builds, training, and model evaluation on the remote GPU server.
- Never inspect or access any `data/` directory, including through scripts. Keep datasets, private tests, row-level predictions, checkpoints, credentials, and identifying information out of Git and external services.

## Remote

The researcher runs commands directly on the GPU server from `~/nlp/` and pastes aggregate terminal output in chat. Provide copyable commands; no SSH handoff is needed. The server has two NVIDIA RTX 3060 GPUs with 12 GB of VRAM each. Verify free resources on the server before running.

Stage 3 allows a baseline and a shuffled pass per classifier. Run both sequentially on the same free GPU with `CUDA_VISIBLE_DEVICES=0 uv run --no-sync` (substitute `1` for both passes if needed). Record run summaries in [research/experiment_log.md](research/experiment_log.md). See [scripts/README.md](scripts/README.md) for the handoff procedure.
