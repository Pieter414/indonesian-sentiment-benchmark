# Reproducibility scripts

Use this directory for thin entry points that reproduce audits, experiment grids, and report figures. Keep shared logic in [sentbench](../src/sentbench/).

## Early findings blog

Edit the [Markdown post](../research/public_blog.md). From the repository root, build the standalone page and chart, then check them without writing:

```bash
uv run scripts/build_public_blog.py
uv run --offline scripts/build_public_blog.py --check
```

The script pins its Markdown and plotting dependencies. Use `--offline` for
both commands once they are cached. It reads the post, [template](public_blog.html)
and the existing [Track A](../research/track_a_v1_tables.md) and
[Track B](../research/track_b_public_v1_tables.md) tables. It checks the reported
scores, gaps, intervals, neutral counts and rates, and the direction of each
IndoLEM seed gap. `--check` also compares the rendered files byte for byte.

Open [the HTML](../research/public_blog.html) locally. The embedded chart needs
no network connection. For a separate upload, the same chart is available as
[PNG](../research/figures/neutral-choice.png) and [PDF](../research/figures/neutral-choice.pdf).
Review the [publication conditions](../docs/stages/09-publication.md#early-findings-blog)
before sharing.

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

Run [remote.sh](remote.sh) from the local checkout. It connects by SSH to `~/nlp/`
with host verification enabled and agent forwarding disabled. Each clone needs a
verified SSH alias or hostname in its local Git configuration. For a new clone,
replace `ALIAS` in `git config --local sentbench.sshHost ALIAS`. Set up public-key
login in a trusted terminal first. The helper never prompts for a password.

```bash
bash scripts/remote.sh status
bash scripts/remote.sh run git ls-remote --exit-code origin refs/heads/main
bash scripts/remote.sh run uv run --offline --no-sync python -V
```

`status` checks tracked changes only. Compare the remote commit with the planned
revision and check for local patches or untracked source files before syncing.
For a clean checkout that should follow its upstream, use
`bash scripts/remote.sh run git pull --ff-only`. Preserve the patched checkout
and environment for [reference v0](#complete-reference-v0).

`run` returns the command's output and exit code. Pass individual arguments,
using `env CUDA_VISIBLE_DEVICES=0 ...` for environment assignments. For long
jobs, `start` launches a detached tmux session. For example, to test the setup
once with a fresh job name:

```bash
bash scripts/remote.sh start smoke-01 uv run --offline --no-sync python -V
bash scripts/remote.sh job smoke-01
```

`job` reports running, interrupted, or the final exit code. An interrupted job
requires investigation before retrying. Each name reserves a new directory in
`private/remote/` on the server. Keep `output.log` private. Use `run` only for
commands whose stdout and stderr are safe to share. Retrieve approved aggregate
reports separately. The helper executes trusted commands; the
[research safeguards](../CLAUDE.md#research-safeguards) apply on both machines.

1. Record the protocol and code revision. For new Hugging Face environments, sync that revision on the server and run `uv sync --locked --extra hf`.
2. Check GPU availability with `nvidia-smi`. Record hardware and software versions.
3. Run the experiment with explicit configuration, seeds, and a private output path. Use a persistent terminal for long jobs.
4. Record coverage, warnings, the artifact version, and approved aggregate metrics in the [experiment log](../research/experiment_log.md).

## Stage 4 public audit

Open [04-audit.html](../docs/stages/04-audit.html) directly in a browser. The built-in demo uses handwritten examples. To reproduce the demo from the repository root:

```bash
uv run --locked sentbench audit-public --run preview --demo
uv run --locked sentbench validate --dataset stage4-preview-controlled-smsa-train
```

Select **Open summary** and choose `private/stage4/runs/preview/summary.json`. The page reads the file locally. Run `uv run --locked scripts/build_audit_view.py` to refresh the embedded preview after changing the demo.

### Server handoff

Before building public splits, check [source permissions and exposure](../docs/stages/04-public-datasets.md), explain the matching rule and one way it can mislead, and record the [P04 prediction](../research/experiment_log.md) and committed revision. The audit runs on CPU. Allow for downloads and review; runtime has not been measured. Check available memory and disk space first.

```bash
cd ~/nlp
git pull --ff-only
git rev-parse HEAD
uv sync --locked --extra hf
free -h
df -h .
```

### Three-source preparation

After [server setup](#server-handoff), use the original `public01` cache. Record the checkout revision with the [preparation plan](../research/experiment_log.md#p04f--three-source-preparation--planned-2026-12-16). Run from `~/nlp/`:

```bash
uv run --offline --no-sync sentbench prepare-public --run prep01
```

This CPU command checks the cached SmSA, NusaX and PRDECT-ID hashes against `public01/inputs.json` and reconstructs the historical `public-v1` snapshot recorded in `applied.json`. It starts a fresh `public-v2` audit with all near matches pending. It neither downloads inputs nor reads IndoLEM or approval files.

The first run writes `private/stage4/runs/prep01/` and checks both manifests, splits, exclusions and group membership. Repeat the command at the same revision for a read-only replay. A mismatch stops the check. Preserve both runs and investigate the cache or revision before retrying.

Success prints **Verified public01 inputs and both three-source manifests. Track B remains blocked.** `Partial source coverage` is the expected freeze blocker. Any other blocker fails preparation. Share only aggregate terminal output and the revision. Open `prep01/summary.json` in the offline dashboard for the coverage review. Keep all other files private.

For the final run, check [SmSA supervision](#authorize-smsa-supervision) and [IndoLEM fold 0](#authorize-indolem-fold-0) before the [four-source audit](#audit-all-four-sources). Start from the authorized cache, never `--review prep01`. IndoLEM can change group membership across all sources.

### Partial acquisition reference

The following command is for a separate diagnostic when acquiring cleared sources. It does not check the cache against `public01`. Use `prepare-public` above for the current handoff.

```bash
uv run --no-sync sentbench audit-public --run partial_v2 --fetch \
  --source smsa --source nusax --source prdect_id
```

`--fetch` downloads missing pinned files to `private/stage4/inputs/`. Without it, the command is offline. A partial audit can diagnose problems but cannot freeze Track B. Send only aggregate stdout, or the redacted error and last relevant log lines on failure. For the dashboard, transfer only the run's `summary.json` to your laptop. Use a new run name after a successful build.

**PRDECT-ID download returns HTTP 403 or HTML:** open [Mendeley v1](https://data.mendeley.com/datasets/574v66hf2v/1) in a browser and download the individual `PRDECT-ID Dataset.csv`. Transfer the original CSV to the server without re-saving it in a spreadsheet. If it is in `~/Downloads/` on the server, run from `~/nlp/`:

```bash
mkdir -p private/stage4/inputs
install -m 600 "$HOME/Downloads/PRDECT-ID Dataset.csv" private/stage4/inputs/prdect_id-ind-test.csv
```

Repeat the same `partial_v2` command with `--fetch`. A download failure leaves the run name available. The loader reuses cached inputs, verifies the CSV against the publisher's v1 SHA-256 and fetches missing files. A checksum mismatch means the staged bytes differ from v1. Check that you downloaded the original CSV rather than a ZIP or a browser challenge page.

### Set up the private records

On the server, stage the [original fold 0 files](#authorize-indolem-fold-0) and have the following ready:

- The applicable terms or written permission for Twitter and hotel reviews separately, and the basis for controlled SmSA supervision. Include the authority, reference, scope and restrictions for each.
- The source of independently trusted SHA-256 values and the three digests for `train0.csv`, `dev0.csv` and `test0.csv` at the pinned revision. Hashing the staged copies alone cannot establish provenance.

From `~/nlp/`, run in a private terminal:

```bash
uv run --offline --no-sync sentbench setup-public
```

Enter one line per prompt. Private references and digests are hidden. The maintainer confirms each use separately. Decline or cancel if any basis is missing. The program records the maintainer's review; it cannot establish the authority of a reference. A catalog default or a matching repository revision alone does not settle permission.

After all decisions and fold hashes pass, the command saves `indolem-evidence`, `indolem.json`, `smsa-evidence` and `smsa.json` under `private/stage4/` with owner-only access. Keep all four files on the server. A repeat run verifies complete pairs without replacing them. If a pair is incomplete or changed, restore the original private files or preserve the old pair separately and start a fresh review. A new record invalidates prior reviews.

The templates below document the file formats for manual setup. Skip them if the guided setup succeeded.

### Authorize SmSA supervision

The [license review](../docs/stages/04-public-datasets.md#research-use-evidence) records the dataset-specific NusaCrowd statement and the repository metadata discrepancy. No supervision files are needed for `prep01`. For the full audit, document the basis and scope of the maintainer's supervision decision, including the pinned release, applicable terms and restrictions, in `private/stage4/smsa-evidence` on the server. Run `sha256sum private/stage4/smsa-evidence`. Record the decision in `private/stage4/smsa.json` using this template:

```json
{
  "revision": "IndoNLP/indonlu@ce728f6926a36174b9923dfe49d6a6839b6e9bb7",
  "controlled_supervision": "<approved only when verified>",
  "evidence_sha256": "<lowercase SHA-256 of smsa-evidence>"
}
```

Only `approved` is accepted. Keep both files private. Historical `public01` replay and partial diagnostics do not need a supervision decision and cannot authorize training.

### Authorize IndoLEM fold 0

Under [D17](../research/decisions.md#2026-12-16--d17--indolem-fold-0-integration), document the research-use basis for Twitter posts and hotel reviews separately. Keep the applicable terms or written authorization, permitted uses, restrictions, [label evidence](../docs/stages/04-public-datasets.md#indolem-fold-0), source revision and trusted file checksums private. SEACrowd's catalog license alone does not document the original terms.

On the server, stage the three original UTF-8 CSVs under `private/stage4/inputs/indolem/`. Keep their names, headers (`sentence,sentiment`) and bytes intact. Existing flat caches under `private/stage4/inputs/` also work. Use only one layout. The loader rejects ambiguous copies and symlinks. Obtain the expected SHA-256 values independently of the working copies, from a trusted original export at the pinned revision.

| Original under `inputs/indolem/` | Existing flat name under `inputs/` | Reference rows |
| --- | --- | ---: |
| `train0.csv` | `indolem-ind-train.csv` | 3,638 |
| `dev0.csv` | `indolem-ind-validation.csv` | 399 |
| `test0.csv` | `indolem-ind-test.csv` | 1,011 |

Save the supporting evidence as a nonempty private file `private/stage4/indolem-evidence`. Run `sha256sum private/stage4/indolem-evidence` on the server. The maintainer records the decision in `private/stage4/indolem.json` using this template. Replace the placeholders only after review. Use lowercase hexadecimal SHA-256 values. Keep both files out of Git and chat.

```json
{
  "revision": "indolem/indolem@777fdc680cfa85243f08e60045e3d34ca49756ed",
  "fold": 0,
  "twitter_research_use": "<approved only when verified>",
  "hotel_reviews_research_use": "<approved only when verified>",
  "evidence_sha256": "<evidence digest>",
  "labels": {"0": "negative", "1": "positive"},
  "sha256": {
    "train0.csv": "<train digest>",
    "dev0.csv": "<development digest>",
    "test0.csv": "<test digest>"
  }
}
```

Both permission fields must equal `approved`. The software checks the record, evidence digest, split identity, mapping and hashes. The maintainer verifies the content and authority of the evidence. The loader never downloads IndoLEM.

### Check the private records

To verify the existing records, evidence digests and fold hashes without prompting or writing, run from `~/nlp/`:

```bash
uv run --offline --no-sync sentbench setup-public --check
```

If the records are missing, [run setup](#set-up-the-private-records). If the audit stopped at authorization, reuse `public02` in the block below. Only a successful build writes `applied.json`; never create it manually or copy it from `prep01`.

### Audit all four sources

After [server setup](#server-handoff), use the authorized cache and both private records above. The full audit checks the records and their evidence before reading source files. Keep the recorded checkout through verification and freeze. Use a fresh name for a new audit. If `public02` already succeeded, rerun only the verification command at its original revision.

```bash
(
  set -e
  cd ~/nlp
  git rev-parse HEAD
  uv run --offline --no-sync sentbench setup-public --check
  uv run --offline --no-sync sentbench audit-public --run public02 \
    --source smsa --source nusax --source prdect_id --source indolem
  uv run --offline --no-sync sentbench verify-public --run public02 --prepared-from prep01
)
```

`verify-public` replays the cached inputs and applied decisions. It compares both manifests, split contents, original groups, candidates, unresolved families, exclusions and private provenance against the run. It prints aggregate counts and exits nonzero on a blocker or mismatch.

`--prepared-from prep01` also checks the original three inputs against `public01` and reconstructs both `prep01` manifests using their archived revision. Confirm `indolem_impact.code_revision` matches [P04f](../research/experiment_log.md#p04f--prep01-verified--2026-12-16). For each earlier split, `lost` and `gained` count changes in retained example IDs. The comparison requires all near matches to remain pending. It prints only counts and run metadata and leaves both runs intact. Check any gains and review the IndoLEM splits before [freezing](#review-and-freeze). The `public01` commands below document earlier investigations.

### Explain a saved audit

```bash
uv run --no-sync sentbench explain-public --run public01
```

This CPU-only replay reads cached inputs and the original `applied.json`. It checks the snapshot, audit counts and exact exclusions before printing aggregate JSON. It does not download files, use draft edits in `decisions.json` or write to the run directory.

Each NusaX family counts once in its split, under the first applicable condition: missing or duplicate Indonesian member, incomplete language coverage, inconsistent family labels, no established Indonesian text link to SmSA, conflicting SmSA labels, or resolved. Missing links with a direct pending candidate to SmSA appear as `pending_smsa_candidate`; the rest appear as `no_smsa_match`. Absent categories have count zero.

`smsa_train_or_validation_to_nusax_test_groups` counts distinct official connected groups where a resolved NusaX test family's Indonesian member links to SmSA train or validation by normalized text or accepted text links. This is the P04 check. It excludes pending-only evidence. Resolution alone does not guarantee retention: a separate pending edge can quarantine the whole group.

### Map unmatched NusaX families

From `~/nlp` on the server, use the same locked Python environment and cached inputs as `public01`. This is an offline CPU job. It replays the saved audit and writes a separate private queue. Runtime has not been measured.

```bash
git rev-parse HEAD
uv run --no-sync sentbench map-nusax --run public01
```

Check `families: 521` and the split counts (254 train, 52 validation, 215 test). Send only the aggregate terminal output in chat. The score bands measure the [threshold hypothesis](../docs/stages/04-public-datasets.md#unmatched-family-review--nusax-map-v1); the alphanumeric count can overlap any band.

1. On an authorized review device, open [04-linkage.html](../docs/stages/04-linkage.html) directly in a browser. Use **Open queue** to select `private/stage4/maps/public01/queue.json`. This file includes source and test text. Keep it private and offline.
2. Review the candidates. **Find next** skips to another family with the selected status. Progress saves in this browser when storage is available. Reopen the same queue to resume. **Export review** saves `review.json` with decisions, keys and notes. To restore a backup, open its queue first and use **Import review**.
3. Store the export at `private/stage4/maps/public01/review.json` on the server. Keep it separate from the original audit's `decisions.json`. Verify a partial or complete review:

   ```bash
   uv run --no-sync sentbench map-nusax --run public01 --verify
   ```

The verifier rebuilds the queue, checks its identity, family coverage and candidate membership, and prints aggregate counts. `by_best_eligible_band` groups decisions by the best eligible candidate. `proposed_in_80_to_85` counts selected candidates in that interval. Keep the review file private.

### Validate automatic NusaX links

This is a one-time [supporting check](../docs/stages/04-public-datasets.md#supporting-method-automatic-linkage-validation) of the remaining 438 eligible `public01` assignments. Preserve `private/stage4/maps/public01/review.json` as the original 40-family pilot. Keep the input cache, original audit and pilot on the server. Before the draw, record the code revision and explain why zero observed disagreements could still be consistent with some incorrect assignments.

```bash
cd ~/nlp
git pull --ff-only
git rev-parse HEAD
uv sync --locked --extra hf
uv run --no-sync sentbench validate-nusax --run public01
```

The CPU-only command replays the audit offline. Runtime on the server is unmeasured. It writes `assignments.json` and `sample.json` below `private/stage4/maps/public01/top1/`. Repeating the command reproduces the same draw. Unexpected pilot counts or conflicting frozen artifacts stop the command; check the original files rather than editing the cohort.

1. Give the reviewer **only `sample.json`** and the updated [offline source reviewer](../docs/stages/04-linkage.html). Keep the sample private. Open it with **Open queue**. Check that the page says **Blinded validation** and shows 55 families. Candidate 1 is a display position, not a prediction.
2. Review all 55 once, independently of the earlier ranked queue. Use **Export review** for a backup. The verifier uses the completed `top1-review.json`, stored beside `sample.json` on the server.
3. Score the complete review:

   ```bash
   uv run --no-sync sentbench validate-nusax --run public01 --verify
   ```

The first complete score fixes `result.json`. Replays must match the frozen assignments, sample and choices. Share only aggregate terminal output and the revision; keep all four files private. Record the outcome separately in the experiment log. A pass supports this automatic rule for the 438 families only. Neither outcome modifies the original audit or freezes training IDs.

### Review and freeze

Keep `private/stage4/runs/public02/` on the server. `official.json` and `controlled.json` contain split fingerprints. `inputs.json` records file hashes. `smsa.json` and `indolem.json` bind the reviewed permissions to the run. Preserve the original evidence files for replay. `original_groups.json`, the split files and `excluded.json` preserve the linkage and removal trail. `applied.json` records decisions actually used.

1. Review [conservative exclusions](../docs/stages/04-public-datasets.md#conservative-exclusion-public-v2). Check official and retained rows, classes, group counts, languages and reasons for losses. `unresolved.json` records private family reasons. Confirm quarantine and zero controlled crossings. Leave uncertain decisions pending. Never import exploratory or unblinded proposals.
2. Keep `public02` unchanged. Any revision to the inputs, approval, decisions or code requires a fresh audit and verification. A freeze rejects edits to the reviewed run.
3. After the maintainer confirms the evidence and retained coverage, freeze and replay both runs:

```bash
(
  set -e
  cd ~/nlp
  git rev-parse HEAD
  uv run --no-sync sentbench audit-public --run frozen01 --review public02 --freeze \
    --source smsa --source nusax --source prdect_id --source indolem
  uv run --no-sync sentbench verify-public --run frozen01 --frozen-from public02
  uv run --no-sync sentbench validate --dataset stage4-frozen01-controlled-smsa-train
  uv run --no-sync sentbench validate --dataset stage4-frozen01-controlled-smsa-validation
)
```

Return the commit and aggregate terminal output for both command blocks. On failure, stop and send the redacted error with the last relevant lines. Stage 4 remains open until both replays and the training and development checks succeed. Log results in a separate revision. To replay later, use the recorded code revision with the original private inputs and evidence.

The private `frozen01/track_b.json` contains only the controlled version and eligible SmSA training and development IDs. Use `stage4-<run>-<official|controlled>-<source>-<split>` in the harness for nonempty splits. Preserve the run directory; keep row files and split fingerprints out of Git and chat.

## Reference benchmark v0

Use the [existing public test splits](../research/experiment_log.md#p04e--public02-verified--2026-12-16)
without a new draw or annotation campaign. `reference-v0` is a descriptive Track A
starter suite. It uses the pinned Nuansa Base, mdhugol and Cardiff configurations
from the earlier smoke runs. The roster omits the other proposed Stage 6 systems.

`uv run --offline --no-sync sentbench benchmark-v0` lists the plan without
opening test files. Verification needs the existing Stage 4 environment and
private files. It requires no Hugging Face install. First sign in to the GPU
server and sync the benchmark code. Changing directories does not switch machines.

```bash
cd "$HOME/nlp" &&
test -f private/stage4/runs/frozen01/controlled.json &&
test -f private/stage4/runs/frozen01/official.json &&
test -f configs/benchmarks/reference-v0.yaml &&
git rev-parse HEAD &&
uv run --offline --no-sync sentbench benchmark-v0 --verify
```

This checks the Stage 4 audit revision, source metadata, policy, split fingerprints,
task, counts and adapter compatibility. Use the original `frozen01` directory
and matching Unicode runtime. Stop on a mismatch. Keep the existing private
files unchanged. No model weights are loaded during this check.

| Public reference | Controlled | Official | Use |
| --- | ---: | ---: | --- |
| SmSA | 492 | 500 | Three classes, first run |
| NusaX | 396 | 4,800 | Three classes, descriptive by language and connected group |
| IndoLEM | 963 | 1,011 | Supplementary binary, fold 0 test only |
| PRDECT-ID | 5,333 | 5,400 | Supplementary binary, full corpus, internal split key `test` |

### Complete reference v0

**All eight splits are complete and the inference budget is spent.** The
[results](../research/experiment_log.md#reference-v0--public-results--2026-12-19)
follow the [approved plan](../research/reference_v0.md). Keep the patched
server checkout and environment unchanged. Never rerun `predict` or `run`
under this budget. To rebuild scores from saved predictions only, use a fresh
job name from the local checkout:

```bash
bash scripts/remote.sh status
bash scripts/remote.sh start ref-v0-replay-02 env CUDA_VISIBLE_DEVICES= HF_HUB_OFFLINE=1 uv run --offline --no-sync python -m sentbench.reference_v0 replay
bash scripts/remote.sh job ref-v0-replay-02
```

After exit 0, verify the summary and regenerate the [aggregate tables](../research/reference_v0_tables.md)
without transferring any run directories. The renderer reads only aggregate
JSON files on the server.

```bash
bash scripts/remote.sh run sha256sum results/reference-v0-summary.txt
bash scripts/remote.sh run uv run --offline --no-sync python -c "$(cat scripts/reference_tables.py)" | diff -u research/reference_v0_tables.md -
```

Keep `results/<run>/` private. The `reference-argmax.json` or separate
`reference-unrestricted.json` and `reference-polarity_only.json` preserve
metrics, class tables, confusion matrices, group intervals and error counts.
The original SmSA report remains intact. No trial item enters the suite.

## Public Layers A and B

The [combined replay and review instructions](../docs/stages/04-public-layers.md)
cover `sentbench public-layers`. Unlike reference-only replay, this command also
needs the private frozen test texts to compute markers. It verifies them against
the saved runs. Follow the [remote handoff](#remote-handoff) before an authorized
run in a checkout with this implementation and the pinned environment:

```bash
bash scripts/remote.sh status
bash scripts/remote.sh start layers-v1-auto env CUDA_VISIBLE_DEVICES= HF_HUB_OFFLINE=1 uv run --offline --no-sync sentbench public-layers --run layers-v1 --step auto
bash scripts/remote.sh job layers-v1-auto
```

The command writes `private/layers/layers-v1/auto/{report.md,scores.json}`.
Keep the folder private. Inspect support and disclosure risk before retrieving
approved aggregates. Never rerun inference to repair a missing input.

For question forms and label-space compatibility, see the [two-stage workflow](../docs/stages/04-two-stage.md).
It writes to `private/evaluation/<run>/` and leaves both earlier layers untouched.
Use `uv run --offline --no-sync sentbench model-roster` for the local inventory.

## Track B search readiness

Use the isolated `~/nlp-search-v1` worktree and the committed
[search protocol](../docs/stages/07-controlled-adaptation.md#seven-encoder-search-protocol--2026-12-20).
The following read-only command checks all seven private readiness records,
prints the GPU-hour estimate and two suggested queues, and gives the digest
of the exact budget that needs approval:

```bash
bash scripts/remote.sh status
bash scripts/remote.sh run env CUDA_VISIBLE_DEVICES= HF_HUB_OFFLINE=1 uv run --directory ../nlp-search-v1 --offline --no-sync python -m sentbench.training.search budget
```

`check CODE ...` creates one exclusive directory per encoder. It audits the
training inputs and tests the GPU on synthetic examples only. Preserve the
records under `private/training/track-b-search-v1/checks/`. Reuse the
existing checks when reviewing the budget.

**The 21 development trials were authorized on 2026-12-20.** The `trial` subcommand
accepts one exact queue entry, `--approved-budget` with the reviewed digest
and `--hours` with the approved total GPU-hour allowance. It verifies the
minimum allowance at admission. Monitor actual elapsed GPU-hours across
both queues separately; the argument is not a wall-clock cutoff. Use the
verified code revision, one free GPU per worker, private job logs, offline
mode and `OMP_NUM_THREADS=2`. Stop dispatching on failure or insufficient
remaining allowance. Once all trials pass, `select` replays validation with
CUDA hidden and writes the winning settings. It does not train final seeds.

### Track B search verification

The [dispatcher](track_b_dispatch.py) uses the approved queues and budget
digest with a common deadline. The isolated checkout stays at `cb37bce`.
Preserve `dispatch/`, `trials/` and `selection.json` under the private
search directory. Do not repeat completed or interrupted trials.

After `select` has completed, run this read-only audit from the local
repository. The helper sends the audit source to the locked environment
and returns only the aggregate table. The audit checks the reservation,
device, coverage, training steps, validation fingerprints, checkpoint and
completion hashes for each trial. It independently rebuilds each confusion
matrix and macro-F1 and verifies all seven selected settings and GPU costs.

```bash
bash scripts/remote.sh status
bash scripts/remote.sh run env CUDA_VISIBLE_DEVICES= HF_HUB_OFFLINE=1 uv run --directory ../nlp-search-v1 --offline --no-sync python -c "$(<scripts/track_b_audit.py)"
```

## Track B final seeds

Use the isolated `~/nlp-final-v1` checkout with the locked HF environment
and the original search and freeze linked under `private/`. The
[final runner](../src/sentbench/training/final.py) writes only under
`private/training/track-b-final-v1/`. Run `bash scripts/remote.sh status`
first and verify the committed revision, both GPUs and the training budget.

`python -m sentbench.training.final prepare` verifies search settings,
reports, winners, environment and supervision. It writes an exclusive
prepared record and returns its digest, queue assignments and estimates.
After separate budget approval, run `dispatch --spec DIGEST --hours HOURS`
once through the remote helper from the same clean revision, with CUDA
hidden in the parent and `HF_HUB_OFFLINE=1`. The dispatcher assigns each
child one GPU, enforces a shared deadline and records every reservation.
Do not invoke the internal worker directly or remove an existing run.

After completion, verify the saved checkpoints and validation metrics
without loading models:

```bash
bash scripts/remote.sh run env CUDA_VISIBLE_DEVICES= HF_HUB_OFFLINE=1 uv run --directory ../nlp-final-v1 --offline --no-sync python -m sentbench.training.final replay
```

The [independent final-seed audit](track_b_final_audit.py) also checks the
seven search selections, unique checkpoint hashes, per-example argmax
decisions against the aggregate confusion matrices, per-seed scores and
sample standard deviations. Run this command locally to send only the audit
source to the isolated checkout and return the aggregate Markdown table:

```bash
bash scripts/remote.sh run env CUDA_VISIBLE_DEVICES= HF_HUB_OFFLINE=1 uv run --directory ../nlp-final-v1 --offline --no-sync python -c "import sys; sys.path.insert(0, 'scripts')
$(<scripts/track_b_final_audit.py)"
```

## Track B public evaluation

Read the [public protocol](../research/track_b_public_v1.md). Use
`bash scripts/remote.sh status` first. The isolated `~/nlp-public-b-v1`
worktree references the original `private/stage4/runs/frozen01`,
`private/training/track-b-final-v1` and
`private/evaluation/questions-v1/prepared/spec.json`. Preserve these inputs
and `private/evaluation/track-b-public-v1` in place. Never pull over the
patched server checkout.

The readiness revision uses `uv sync --offline --frozen --extra hf` in
the isolated environment, then `uv pip install --no-deps -r scripts/track-b-classical.txt`
and `uv pip check`. The four additional packages are pinned separately
because the original training specification includes the root `uv.lock`
hash. Keep `--no-sync` for every subsequent invocation. Run local synthetic
tests with `uv run --no-sync --with-requirements scripts/track-b-classical.txt python -m pytest -q tests`.

**Completed once.** The [inference allowance is closed](../research/experiment_log.md#track-b-public-evaluation--results-2026-12-20).
Keep the server at `31b2722`. The `fit`, `validate`, `prepare` and `run`
steps are complete. The `prepared` audit requires an unspent reservation.
Do not remove any records or relaunch inference. For model-free replay and
an independent check of the pooled confusion matrices, both binary rules
and family statistics, run from the local repository:

```bash
bash scripts/remote.sh status
bash scripts/remote.sh run env CUDA_VISIBLE_DEVICES= HF_HUB_OFFLINE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --directory ../nlp-public-b-v1 --offline --no-sync python -m sentbench.track_b verify
bash scripts/remote.sh run env CUDA_VISIBLE_DEVICES= HF_HUB_OFFLINE=1 uv run --directory ../nlp-public-b-v1 --offline --no-sync python scripts/track_b_public_audit.py scored
```

`verify` requires byte-identical reports. Both commands should return the
same aggregate digest as the [verified tables](../research/track_b_public_v1_tables.md#provenance).
Keep row outputs and small cells private. Retrieve reviewed aggregates only.

### Track B public tables

After the audit, use the [aggregate renderer](track_b_public_tables.py) from
the local repository. It sends the reporting code to the pinned worktree,
where it checks the run identities, paired contrasts and neutral transitions.
It reads the prepared specification, completed summary and aggregate scores
only. Compare its output with the committed tables:

```bash
bash scripts/remote.sh status
bash scripts/remote.sh run env CUDA_VISIBLE_DEVICES= HF_HUB_OFFLINE=1 uv run --directory ../nlp-public-b-v1 --offline --no-sync python -c "import sys; sys.path.insert(0, 'scripts')
$(<scripts/track_b_public_tables.py)" | cmp - research/track_b_public_v1_tables.md
```

The export applies conservative display rules to exploratory subsets:
at least 20 rows and five contributing groups per class on each side
of a marker comparison, or five examples per class in a truncation
subset. Correctness among forced choices requires at least five correct
and five incorrect choices. These display rules leave the prepared
membership, primary tables, NusaX languages and resampling unchanged.

## Track B development replay

The [two development pilots](../research/experiment_log.md#track-b-development-pilots--results-2026-12-20)
are complete. Keep the original private predictions, reports, execution
reservation and checkpoints on the server. The replay checks the frozen
inputs and recomputes validation metrics without Torch or model access:

```bash
bash scripts/remote.sh status
bash scripts/remote.sh run env CUDA_VISIBLE_DEVICES= HF_HUB_OFFLINE=1 uv run --directory ../nlp-track-b-v1 --offline --no-sync python -m sentbench.training replay
```

The command returns both aggregate reports after verifying their joint
digest against `completed.json`. See the [fixed settings](../configs/benchmarks/track-b-pilots.toml)
and [training protocol](../docs/stages/07-controlled-adaptation.md#development-pilots--2026-12-20).

## Public Track A replay

The [six-system run](../research/track_a_v1.md) is complete. Use the isolated
server worktree `~/nlp-questions-v1` with its original private inputs and
execution records. The following commands only score and render results:

```bash
bash scripts/remote.sh status
bash scripts/remote.sh run env CUDA_VISIBLE_DEVICES= HF_HUB_OFFLINE=1 uv run --directory ../nlp-questions-v1 --offline --no-sync python -m sentbench.track_a score
bash scripts/remote.sh run env CUDA_VISIBLE_DEVICES= HF_HUB_OFFLINE=1 uv run --directory ../nlp-questions-v1 --offline --no-sync python scripts/track_a_tables.py
```

Compare the digest with the [experiment log](../research/experiment_log.md#public-track-a-v1--2026-12-20).
The table renderer reads aggregate JSON only. Preserve the completed run,
execution reservation, and original prediction files.

## Stage 5 coordinator workflow

Run `uv run --locked --offline sentbench audit-igar --demo` for the
[synthetic IGAR feasibility check](../docs/stages/05-igar-feasibility.md).
It prints aggregate JSON and leaves source eligibility unchanged.

Use the [offline fieldwork instructions](../docs/stages/05-fieldwork.md) for `sentbench stage5-schemas`, `sentbench stage5`, and the separate reviewer form. These commands do not analyze P05a, freeze gold, or run models.

## Stage 5E precision study

The planner uses synthetic NumPy arrays and no test files. Reproduce the
[available-size report](../docs/stages/05-precision.html) from the repository root:

```bash
mkdir -p private/stage5
export OPENBLAS_NUM_THREADS=1
uv run --offline --no-sync sentbench simulate-stage5 --config stage5-smoke > private/stage5/smoke.json
uv run --offline --no-sync sentbench simulate-stage5 --config stage5-v0 > private/stage5/replay.json
uv run --offline --no-sync python scripts/check_stage5_null.py
uv run --offline --no-sync python scripts/stage5_report.py < private/stage5/replay.json > private/stage5/replay.html
```

Use fresh output names when preserving a run. The smoke configuration exercises
joint Holm adjustment. The v0 run asks separate questions about four hypothetical
families and a hypothetical five-domain sample of 60. It uses neither the rehearsal
as a test set nor the guide trial as a natural sample.

For a larger sensitivity analysis, record the config, code revision, CPU budget
and expectations first. On the server check `free -h` and `uptime`. No GPU is
needed. Run one plan at a time in a persistent session:

```bash
mkdir -p private/stage5
export OPENBLAS_NUM_THREADS=1
uv run --offline --no-sync sentbench simulate-stage5 --config stage5-diagnostics > private/stage5/diagnostics.json
uv run --offline --no-sync python scripts/stage5_report.py < private/stage5/diagnostics.json > private/stage5/diagnostics.html
uv run --offline --no-sync sentbench simulate-stage5 --config stage5-natural > private/stage5/natural.json
uv run --offline --no-sync python scripts/stage5_report.py < private/stage5/natural.json > private/stage5/natural.html
```

### Interpreting the simulation

The [plans](../configs/simulations) specify assumptions, not estimated Indonesian
class frequencies or model performance. Each design and scenario has an independent
generator stream indexed by their positions. Bootstrap draws use `20261215`.

- **C1:** Each domain rotates the assumed class mix. Class-specific loss varies by
  domain. Members of a simulated thread share gold and predictions. Losses occur
  per item. Wrong predictions split equally in expectation between the other classes.
  The generator calibrates the accuracy shift to the requested population macro-F1
  difference after losses. Each bootstrap draw resamples connected groups within
  strata and normalizes domain confusion matrices before pooling. The generator
  uses single-domain threads by default. An optional `cross_domain_fraction`
  links corresponding thread positions across all five domains with that probability.
  Linked members share a gold quantile and error draws. A group contributes to
  each represented domain and class but is resampled once, in its first retained
  domain's stratum. This is a sensitivity scenario.
- **C2 and C3:** The generator applies a family rejection probability, then draws
  all six binary recall outcomes jointly for B02–B08 and seeds 13, 37 and 71.
  A shared uniform difficulty draw replaces individual draws with probability
  `shared`. This is a mixing probability, not a correlation coefficient. Both
  contrasts use the same explicit baselines and resampled families. Praise
  controls cost time and contribute no complaint outcomes.
- **Uncertainty:** `effects` and `half_width` use C1, C2, C3 order. The report
  counts unsupported studies in the power and precision denominators. Confidence
  interval coverage is conditional on support. `mean_seed_sd` summarizes seed
  differences separately. Synthetic seeds and fixed offsets do not estimate actual
  training noise. Unavailable tests count as p=1 for Holm adjustment only.
- **Selection:** `smallest_passing_design` is null for short checks. For plans
  with at least 2,000 replicates and 10,000 draws it screens the configured grid
  by submitted text count, support, precision, conditional coverage, power and
  false positives. Review Wilson intervals and participant hours independently.
  The screen cannot authorize a draw or determine a universal minimum.

### Assess staffing and precision together

```bash
uv run --locked --offline sentbench simulate-stage5 --config stage5-linked-smoke | uv run --locked --offline sentbench assess-capacity
```

`assess-capacity` consumes one aggregate on stdin. The [capacity config](../configs/simulations/capacity.yaml) contains invented budgets and speeds. For each submitted design, it charges both readers, writing, construction validation, evidence, adjudication, coordination and breaks. Evidence and adjudication counts use separate binomial draws. If one person covers several roles, check their combined load separately. Budget scenarios and time assumptions require confirmation.

The smoke test checks wiring only. Selection requires a joint report covering the requested contrasts with null and effect scenarios, at least 2,000 replicates and 10,000 draws. For each budget, the planner reports zero-based design indices and the feasible option with the lowest worst-case mean hours across effort scenarios. `null` means no selection. Separate natural and diagnostic runs cannot establish joint feasibility. Inspect Monte Carlo uncertainty before making any decision.

### Reproduce the F3 design screen

The [P05f plan](../research/f3_plan.md) fixes three candidate designs,
four joint scenarios and two workload projections. The
[sampling report](../docs/stages/05-f3-design.md) explains the staffing
assumptions. The commands use only synthetic arrays and recorded timing
parameters. They never load the trial, test sets or models.

Run from the repository root in the pinned environment. Use an approved
CPU session for the full screen. The first command creates a fresh output
directory. Keep the same shell for subsequent commands.

```bash
out=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
uv run --offline --no-sync sentbench simulate-stage5 --config stage5-f3 > "$out/precision.json"
uv run --offline --no-sync sentbench assess-capacity --config capacity-f3 < "$out/precision.json" > "$out/hours.json"
uv run --offline --no-sync python scripts/stage5_report.py --capacity capacity-f3 < "$out/precision.json" > "$out/report.html"
```

The serial command uses the same `planning.simulate` call and independent
`[generator_seed, design_index, scenario_index]` streams as the parallel
screen. The [offline tables](../docs/stages/05-f3-precision.html) show
Monte Carlo uncertainty. The capacity report includes hours by task,
failed criteria, and example budgets. The example budgets are unconfirmed.
The 100-replicate screen cannot select a design.

For the [P05g follow-up](../research/experiment_log.md#p05g--lower-cost-reference-candidate--2026-12-22),
repeat the commands in a fresh output directory with `--config stage5-f3-minimum`
on `simulate-stage5` only. Keep `capacity-f3` for the workload and HTML.
Compare the output with the [lower-cost tables](../docs/stages/05-f3-minimum.html).

For a selection run, first record real capacity, authorized frames, support
assumptions and approved targets. Version a new joint configuration with
at least 2,000 studies per cell and 10,000 draws. Preserve the original
screen. Review the least-cost result, uncertainty and actual role assignments
before deciding whether to freeze F3.

## Stage 5 guide trial analysis

Wait for both final exports. Follow the [F2 coordinator checklist](../docs/stages/05-f2-review.md) offline on the authorized coordinator device with the [original P05a manifest](../docs/stages/05-independent-benchmark.md#independent-guide-trial). This CPU-only check uses no models. Preserve the three original files together under `private/prep-p05a/`:

```text
manifest.json
jawaban-P05a-A.json
jawaban-P05a-B.json
```

Use the files from **Unduh jawaban**, never `draf-*` backups. Keep the originals private and unchanged. Record the checkout revision and the analyzer's file hash, then run:

```bash
git rev-parse HEAD
git hash-object src/sentbench/trial.py
uv run --offline --no-sync sentbench analyze-trial
```

The command checks that all three files exist before reading any of them. It validates the manifest's guide v0.1 identity, the 60-item inventory, each assigned packet, exact response coverage and required evidence. It matches the two different presentation orders by item ID. If validation fails, resolve the problem privately before comparing answers. Never fill missing answers yourself. Preserve any pre-existing analysis with its original code revision. Do not replace a locked report to change versions.

The terminal prints aggregates only. Under `private/prep-p05a/analysis/`, `inputs.json` binds the original file hashes, `summary.json` records pre-adjudication statistics and `paired.json` aligns all responses for checking evidence, including agreements. Repeating the command checks the originals and preserves your worksheet.

Read the matrix with A as rows and B as columns. Unweighted Cohen's kappa and raw agreement include all four outcomes. A `null` kappa means expected agreement is one. The explicitness denominator includes only pairs where both reviewers chose a polarity. Category rates describe these constructed items. Flag counts can overlap. Mean seconds per item divides each form's total active time by 60.

`directions.A_negative` counts A negative with B neutral. `B_negative` reverses those roles. Each `rate` uses all 60 pairs. Each `implicit_rate` uses only the cases in that direction and is `null` for an empty denominator.

### Record the evidence review

After recording agreement, open `analysis/review.json` alongside `analysis/paired.json` privately. Keep `inputs`, both reviewer keys and all opaque IDs intact. Replace the `null` values as follows:

- For each judgment under `implicit.A` and `implicit.B`, enter `[]` after checking it if no issue applies, or list distinct issue codes. Check agreements too. Record `unsupported_stance` for a quote that fails to support the author's attitude, `weak_rationale` for a missing logical connection, `invented_fact` or `missing_target` for unsupported assumptions, `keyword_only` or `event_only` for reliance on one cue or the event alone, and `neutral_plausible` for an equally plausible neutral reading.
- For each ID under `explicitness_notes`, explain the explicit versus implicit disagreement in a nonempty private note. Do not change either label.
- Record active time separately in `evidence_seconds` and `adjudication_seconds` as nonnegative whole seconds, without double counting. Use zero for a task with no cases. Leave pending work incomplete.

### Adjudicate after recording agreement

Open `private/prep-p05a/analysis/adjudication.json` privately. It contains only label disagreements. Keep the item order and both original answers. Edit only the `decision` object in each case. For example, on an invented item:

```json
{
  "label": "negative",
  "explicitness": "implicit",
  "quotes": ["baru satu jam sudah harus dicas lagi"],
  "rationale": "Penulis menekankan bahwa baterai habis jauh lebih cepat dari yang dijanjikan.",
  "flags": []
}
```

Choose `negative`, `neutral`, `positive` or `indeterminate`. Use `explicit` or `implicit` for polarity and `null` otherwise. Give a verbatim quote and rationale for every adjudication. If unresolved, choose `indeterminate` with at least one [guide flag](../docs/stages/05-annotation-id.md). Review explicitness disagreements separately, even if the sentiment labels agree.

```bash
uv run --offline --no-sync sentbench analyze-trial --verify
uv run --offline --no-sync sentbench verify-trial-review
```

The first command records `adjudicated.json` separately. The unresolved count includes both agreed indeterminate responses and indeterminate adjudications. The second command checks the original analysis and verified decisions, then checks coverage of all implicit judgments and explicitness disagreements. It binds `reviewed.json` to both completed worksheets. Each command rejects later edits to its verified worksheet. Keep the records private, including notes and small cells. Only share approved aggregates and the code revision. Complete the [guide decision](../docs/stages/05-f2-review.md#record-a-guide-decision) separately. Keep the entire trial out of the benchmark.

### Optional P05a comparison with GPT-6.3 Astra and GPT-6.2 Sol

Prepare and collect both AI exports while human review is in progress. Keep
AI files and chat transcripts hidden from reviewers and the adjudicator until
`analyze-trial --verify` succeeds. If you adjudicate, have a separate operator
run the chats or postpone them. Neither model votes
on adjudication. Both belong to the same provider; shared errors are possible.
Keep these cases and their families out of the benchmark.

On the authorized coordinator device, confirm permission for OpenCode and its
model provider to process and retain synthetic trial text. The Python commands
run offline without API credentials. The chats use your OpenCode account and may
incur usage charges. Record the code revision before preparing packets:

```bash
git rev-parse HEAD
git hash-object src/sentbench/trial_ai.py
uv run --offline --no-sync sentbench prepare-trial-ai
```

The command prints two packet directories under `private/prep-p05a/ai/`. It reverses
the two seeded reviewer orders to preserve scenario spacing. Keep `run.json` private.

1. Copy only `instructions.md` and `packet.json` from each directory into its own
   empty workspace outside the repository. Restrict file access to that workspace.
   Start a fresh OpenCode chat there with no project history or connected tools
   beyond local file reading and writing. Never open the coordinator folder in either chat.
2. Select `openai/gpt-6.3-astra` for `astra/` and `openai/gpt-6.2-sol` for `sol/`,
   both at medium reasoning effort. Use this same prompt in each chat:
   **Baca instructions.md dan packet.json saja. Ikuti panduan dan simpan berkas JSON sesuai instruksi.**
   Record the actual model, settings, date and any retries privately. The importer
   checks the declared model and packet; it cannot authenticate the chat or settings.
3. Preserve each original export. Copy `jawaban-P05a-Astra.json` and
   `jawaban-P05a-Sol.json` into `private/prep-p05a/ai/submissions/`. Validate
   and freeze both exports without printing predictions or agreement:

```bash
uv run --offline --no-sync sentbench freeze-trial-ai
```

After human adjudication has been verified, compare the frozen records:

```bash
uv run --offline --no-sync sentbench annotate-trial-ai
```

The first successful import freezes the validated responses by hash. Repeating the
command checks the same records. Share only aggregates. Each model sees its batch
in one conversation, so earlier items may influence later responses.
Model–reviewer and model–model comparisons include all 60
responses, including `indeterminate`. Compare explicitness only when both chose polarity.
For `final`, exclude unresolved human decisions and retain model abstentions. A null
kappa means expected agreement was one. These descriptive comparisons cannot establish
model rankings or estimate disagreement rates on natural comments.

### Provisional P05a freeze while A is pending

On the coordinator device, after B's final submission and `freeze-trial-ai`, run:

```bash
uv run --offline --no-sync sentbench freeze-trial-provisional
uv run --offline --no-sync sentbench freeze-trial-provisional --verify
```

The first command creates `private/prep-p05a/provisional-v1/` once. Repeating
it checks the existing snapshot. `--verify` requires an existing snapshot.
Both commands validate the inputs and report the inventory size without
revealing agreement. No answers from A are needed or read.

Under [D18](../research/decisions.md#2026-12-19--d18--provisional-p05a-labels-with-one-human-reviewer),
`labels.json` retains the three votes by opaque ID. `provisional_label` is B's
positive, neutral or negative label when at least one model agrees, otherwise
`null`. `freeze.json` binds the source records and labels and counts unresolved
items. Keep both files hidden from reviewers and the adjudicator. This exploratory
snapshot cannot supply F5 gold or replace the separate two-human review.

### Check the P05d writing rehearsal

On the coordinator device, use the private `private/prep-p05d/scenarios.json`
and `drafts.json` files for `P05d-rehearsal-v1`:

```bash
uv run --offline --no-sync python scripts/check_diagnostics.py
```

The check requires one draft family per scenario, all six complaint cells and
the two separate praise controls used in this rehearsal. It rejects duplicate
keys, item IDs and texts that match after case folding and whitespace cleanup.
The word counts use whitespace. A histogram entry `"-2": 3` means three
informal texts each have two fewer words than their formal counterparts.
Group counts reflect the author's declarations. No automatic check establishes
semantic equivalence, independence or eligibility.

For fresh speaker writing, use the [blank worksheet](../docs/stages/05-diagnostic-author-id.md).
Choose control counts at F3. Follow the [two-pass review](../docs/stages/05-diagnostic-construction.md#validate-in-two-passes)
before accepting any family. Keep rehearsal materials out of reviewer packets.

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
