# Reproducibility scripts

Use this directory for thin entry points that reproduce audits, experiment grids, and report figures. Keep shared logic in [sentbench](../src/sentbench/).

## Remote handoff

Before the first run, record the remote host, repository path, run prefix, and approved result-return method in the [project instructions](../CLAUDE.md).

1. Record the protocol and code revision. Sync that revision on the server and run `uv sync --locked --extra hf` for Hugging Face inference.
2. Check GPU availability with `nvidia-smi`. Record hardware and software versions.
3. Run the experiment with explicit configuration, seeds, and a private output path. Use a persistent terminal for long jobs.
4. Record coverage, warnings, the artifact version, and approved aggregate metrics in the [experiment log](../research/experiment_log.md).

## Stage 3 single-checkpoint preflight

After the [remote checks](../docs/research/feasibility.md#compute), select a free GPU. The commands below assume device 0. This uses the short synthetic fixture to check loading and reporting. It does not replace the [reviewed Release 0 suite](../docs/stages/03-correctness.md).

```bash
git pull --ff-only
uv sync --locked --extra hf
nvidia-smi
uv run --locked --extra hf sentbench validate --experiment cardiff_preflight
CUDA_VISIBLE_DEVICES=0 uv run --locked --extra hf sentbench predict --experiment cardiff_preflight
uv run --no-sync sentbench report --run cardiff_preflight
```

Check `results/cardiff_preflight/coverage.json` before interpreting the report. Record loading or mapping errors without private inputs. Retain the `hf` environment by using `--extra hf` or `--no-sync` for subsequent commands on that server.
