# Indonesian Sentiment Benchmark

Start with the [research checkpoint](research/current.md), [documentation index](docs/README.md) and [roadmap](docs/roadmap.md). Follow the [checkpoint workflow](docs/harness.md) when resuming or handing off work. Check the current protocol status before interpreting any result.

## Working agreement

- Prioritize a defensible, publishable result and a sustainable workload. Preserve the hypotheses and settled methods unless new evidence reveals a material scientific problem.
- Handle routine technical choices independently. Escalate only decisions affecting scientific validity, ethics, authorization or scope. Avoid adding research exercises to routine work.
- Give at most three prioritized next actions. Separate essentials from desirable improvements and optional extensions. Defer extended experiments, regional expansion, more linkage work and unnecessary tooling.
- Keep benchmark sizes provisional until annotation capacity and statistical requirements are known. The existing 60-comment guide trial is separate from the benchmark.

Use the checkpoint for current priorities. The Stage 4 four-source freeze and the independent benchmark have separate permission requirements. A deadline grants no permission. Escalate any proposed change to the four-source requirement before changing the protocol or freeze checks.

## Research safeguards

- Use `uv` for Python and dependency changes. Generate `uv.lock` with `uv`.
- Keep adapters independent of gold labels. Preserve prediction replay without model access.
- Record hypotheses, seeds, and configuration revisions before experiments. Keep the protocol and results in separate revisions.
- Use synthetic fixtures locally. Run dataset builds, training, and model evaluation on the remote GPU server.
- Never inspect or access any `data/` directory, including through scripts. Keep datasets, private tests, row-level predictions, checkpoints, credentials, and identifying information out of Git and external services.

## Remote

For authorized remote work, use `bash scripts/remote.sh` from the local repository. Run `status` first. The helper uses the locally configured SSH host and works in `~/nlp/` on the server. Check the revision, existing patches, free memory, disk and both RTX 3060 GPUs before starting. Preserve in-progress work and pinned environments. Never pull over a patched checkout or repeat a spent run.

Use `run COMMAND ...` for short commands with safe output, `start NAME COMMAND ...` for persistent jobs, and `job NAME` to check completion. Retrieve only approved aggregates. When authentication or host verification fails, ask the researcher to resolve it locally. Never request passwords in chat or store them in the project. See the [remote workflow](scripts/README.md#remote-handoff).

Stage 3 allows a baseline and a shuffled pass per classifier. Run both sequentially on the same free GPU with `CUDA_VISIBLE_DEVICES=0 uv run --no-sync` (substitute `1` for both passes if needed). Record run summaries in [research/experiment_log.md](research/experiment_log.md).
