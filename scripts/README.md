# Reproducibility scripts

Use this directory for thin entry points that reproduce audits, experiment grids, and report figures. Keep shared logic in [sentbench](../src/sentbench/).

## Deploy the reviewer manually

For offline review, open [03-review.html](../docs/stages/03-review.html) directly in a browser. The single HTML file is also the complete application. To prepare a static site, run from the repository root:

```bash
uv run --locked scripts/build_review.py
uv run --no-sync python -m http.server 8765 --bind 127.0.0.1 --directory dist/release0-review
```

Preview at <http://127.0.0.1:8765/>. Stop the preview with `Ctrl+C`. For manual deployment, upload only `dist/release0-review/index.html` as the site root on a static host. No build command, backend, API key or GPU is needed on the host. The HTML includes the synthetic proposals, hidden in the interface until answered.

Progress stays in each browser, not on the host. Ask reviewers to [export a backup](../docs/stages/03-correctness.md#review-the-smoke-suite) before switching devices or URLs, and to share their **summary** separately. Keep downloaded reviews outside the repository.

After editing the synthetic fixture, rerun the builder to refresh the tracked HTML and deployment copy. `uv run --locked scripts/build_review.py --check` checks the embedded fixture against the YAML without writing files. Backups are bound to the source file's SHA-256.

## Remote handoff

The researcher runs commands from `~/nlp/` on the GPU server and pastes aggregate output in chat. See the [project instructions](../CLAUDE.md#remote).

1. Record the protocol and code revision. Sync that revision on the server and run `uv sync --locked --extra hf` for Hugging Face inference.
2. Check GPU availability with `nvidia-smi`. Record hardware and software versions.
3. Run the experiment with explicit configuration, seeds, and a private output path. Use a persistent terminal for long jobs.
4. Record coverage, warnings, the artifact version, and approved aggregate metrics in the [experiment log](../research/experiment_log.md).

## Stage 3 Release 0

First [review the fixture](../docs/stages/03-correctness.md#review-the-smoke-suite) and record the review and run budget in the [experiment log](../research/experiment_log.md). Commit and push the approved configuration before collecting results. On the confirmed server, from the project checkout:

```bash
cd ~/nlp/
git pull --ff-only
git status --short --branch
git rev-parse HEAD
nvidia-smi
free -h
df -h .
```

Check that the working tree is clean, the commit matches the approved revision, and the selected GPU is free. Confirm available RAM and storage. The examples use GPU 0. If you choose GPU 1, change both `CUDA_VISIBLE_DEVICES` assignments. The three models run sequentially. Runtime has not been measured; allow for first-time checkpoint downloads.

Check Hub access before starting inference. The [probe](check_hub.py) checks the revision headers of the three public `config.json` files using the default client and anonymous access. It prints no credentials and downloads no weights.

```bash
bash -e <<'SH'
uv sync --locked --extra hf
uv run --no-sync python scripts/check_hub.py
SH
```

If only the default request fails, implicit authentication may be interfering. Both passes below disable implicit credentials for these public checkpoints. If anonymous access fails too, stop and share the status lines. This check tests config access, not large-file downloads.

Run the baseline after the probe passes. `--tokenizers` loads the three pinned tokenizers and encodes a synthetic batch before any model weights are loaded. This exercises CardiffNLP's SentencePiece conversion with the locked Protobuf runtime. The `bash -e` blocks stop at the first failure.

```bash
bash -e <<'SH'
export HF_HUB_DISABLE_IMPLICIT_TOKEN=1
uv run --no-sync sentbench validate --experiment release0 --tokenizers
CUDA_VISIBLE_DEVICES=0 uv run --no-sync sentbench predict --experiment release0
uv run --no-sync --offline sentbench report --run release0
uv run --no-sync --offline python -m sentbench.release0
SH
```

Stop on any error. Keep `results/release0/` and `results/.cache/` private. The last command checks the baseline and prints aggregate JSON. `shuffled: not checked` means the second GPU pass is outstanding. Do not overwrite the baseline or change revisions between passes.

After the baseline verifier passes, run the approved second pass on the same GPU to vary order and batch size:

```bash
bash -e <<'SH'
export HF_HUB_DISABLE_IMPLICIT_TOKEN=1
uv run --no-sync --offline python -m sentbench.release0
uv run --no-sync sentbench validate --experiment release0_shuffled
CUDA_VISIBLE_DEVICES=0 uv run --no-sync sentbench predict --experiment release0_shuffled
uv run --no-sync --offline python -m sentbench.release0 --shuffled
SH
```

The second run writes `results/release0_shuffled/`. Paste the final verifier's aggregate JSON and any runtime notes in chat. On failure, include the failing command and sanitized traceback without texts, row-level predictions, credentials or host identifiers. Record results in a separate revision of the experiment log.

## Optional single-checkpoint preflight

If a separate loading check is needed and budgeted, use the short synthetic fixture with CardiffNLP. The commands below assume device 0. This does not replace the [Release 0 suite](../docs/stages/03-correctness.md).

```bash
git pull --ff-only
uv sync --locked --extra hf
nvidia-smi
uv run --locked --extra hf sentbench validate --experiment cardiff_preflight --tokenizers
CUDA_VISIBLE_DEVICES=0 uv run --locked --extra hf sentbench predict --experiment cardiff_preflight
uv run --no-sync sentbench report --run cardiff_preflight
```

Check `results/cardiff_preflight/coverage.json` before interpreting the report. Record loading or mapping errors without private inputs. Retain the `hf` environment by using `--extra hf` or `--no-sync` for subsequent commands on that server.
