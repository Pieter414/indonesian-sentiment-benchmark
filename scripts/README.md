# Reproducibility scripts

Use this directory for thin entry points that reproduce audits, experiment grids, and report figures. Keep shared logic in [sentbench](../src/sentbench/).

## Remote handoff

Before the first run, record the remote host, repository path, run prefix, and approved result-return method in the [project instructions](../CLAUDE.md).

1. Record the protocol and code revision. Sync that revision on the server and run `uv sync --locked`.
2. Check GPU availability with `nvidia-smi`. Record hardware and software versions.
3. Run the experiment with explicit configuration, seeds, and a private output path. Use a persistent terminal for long jobs.
4. Record coverage, warnings, the artifact version, and approved aggregate metrics in the [experiment log](../research/experiment_log.md).

The [target CLI](../docs/stages/02-harness.md) is a design specification pending Stage 2.
