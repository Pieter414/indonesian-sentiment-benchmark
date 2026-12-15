# Reproducibility scripts

Use this directory for thin entry points that reproduce audits, experiment grids, and report figures. Keep shared logic in [sentbench](../src/sentbench/).

## Remote handoff

Before the first run, record the remote host, repository path, run prefix, and approved result-return method in the [project instructions](../CLAUDE.md).

1. Record the protocol and code revision. Sync that revision on the server and run `uv sync --locked --extra hf` for Hugging Face inference.
2. Check GPU availability with `nvidia-smi`. Record hardware and software versions.
3. Run the experiment with explicit configuration, seeds, and a private output path. Use a persistent terminal for long jobs.
4. Record coverage, warnings, the artifact version, and approved aggregate metrics in the [experiment log](../research/experiment_log.md).

## Stage 3 Release 0

First [review the fixture](../docs/stages/03-correctness.md#review-the-smoke-suite) and record the review and run budget in the [experiment log](../research/experiment_log.md). Commit and push the approved configuration before collecting results. On the confirmed server, from the project checkout:

```bash
git pull --ff-only
git status --short --branch
git rev-parse HEAD
nvidia-smi
free -h
df -h .
```

Check that the working tree is clean, the commit matches the approved revision, and the selected GPU is free. Confirm available RAM, storage and the [compute allowance](../docs/research/feasibility.md#compute). The example below assumes direct shell access and device 0. Use the approved execution prefix and device. The three models run sequentially. Runtime has not been measured; allow for first-time checkpoint downloads.

```bash
uv sync --locked --extra hf
uv run --no-sync sentbench validate --experiment release0
CUDA_VISIBLE_DEVICES=0 uv run --no-sync sentbench predict --experiment release0
uv run --no-sync --offline sentbench report --run release0
uv run --no-sync --offline python -m sentbench.release0
```

Stop on any error. Keep `results/release0/` and `results/.cache/` private. The last command checks the baseline and prints aggregate JSON. `shuffled: not checked` means the second GPU pass is outstanding. Do not overwrite the baseline or change revisions between passes.

**With approval for a second pass per model**, vary order and batch size on the same device:

```bash
uv run --no-sync sentbench validate --experiment release0_shuffled
CUDA_VISIBLE_DEVICES=0 uv run --no-sync sentbench predict --experiment release0_shuffled
uv run --no-sync --offline python -m sentbench.release0 --shuffled
```

The second run writes `results/release0_shuffled/`. Return only the verifier's aggregate JSON and approved runtime notes via the agreed channel. On failure, include the failing command and sanitized traceback without texts, row-level predictions, credentials or host identifiers. Record results in a separate revision of the experiment log.

## Optional single-checkpoint preflight

If a separate loading check is needed and budgeted, use the short synthetic fixture with CardiffNLP. The commands below assume device 0. This does not replace the [Release 0 suite](../docs/stages/03-correctness.md).

```bash
git pull --ff-only
uv sync --locked --extra hf
nvidia-smi
uv run --locked --extra hf sentbench validate --experiment cardiff_preflight
CUDA_VISIBLE_DEVICES=0 uv run --locked --extra hf sentbench predict --experiment cardiff_preflight
uv run --no-sync sentbench report --run cardiff_preflight
```

Check `results/cardiff_preflight/coverage.json` before interpreting the report. Record loading or mapping errors without private inputs. Retain the `hf` environment by using `--extra hf` or `--no-sync` for subsequent commands on that server.
