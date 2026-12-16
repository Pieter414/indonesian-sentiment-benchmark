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

## Stage 5 guide trial analysis

Wait for both final exports. Run this offline on the authorized coordinator device with the [original P05a manifest](../docs/stages/05-independent-benchmark.md#independent-guide-trial). This CPU-only check uses no models. Preserve the three original files together under `private/prep-p05a/`:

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

The command checks guide v0.1, the 60-item inventory, each assigned packet, exact response coverage and required evidence. It matches the two different presentation orders by item ID. If validation fails, resolve the problem privately before comparing answers. Never fill missing answers yourself.

The terminal prints aggregates only. Under `private/prep-p05a/analysis/`, `inputs.json` binds the original file hashes, `summary.json` records pre-adjudication statistics and `paired.json` aligns all responses for checking evidence, including agreements. Repeating the command checks the originals and preserves your worksheet.

Read the matrix with A as rows and B as columns. Unweighted Cohen's kappa and raw agreement include all four outcomes. A `null` kappa means expected agreement is one. The explicitness denominator includes only pairs where both reviewers chose a polarity. Category rates describe these constructed items. Flag counts can overlap. Mean seconds per item divides each form's total active time by 60.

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
```

The first successful check records `adjudicated.json` separately. It rejects later changes to the worksheet. The unresolved count includes both agreed indeterminate responses and indeterminate adjudications. Report only the aggregate output and code revision. Keep the entire trial out of the benchmark.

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
