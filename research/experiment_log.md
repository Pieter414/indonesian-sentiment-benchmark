# Experiment log

## P01 · Initial expectations · 2026-12-15

Source: the researcher's answers to the first four Stage 1 questions, before this project's model runs. Published Nuansa materials were already known. No benchmark inference, annotation, or training results are recorded here.

| Prompt | Researcher's expectation | What remains uncertain |
| --- | --- | --- |
| Leading pretrained encoders | NusaBERT, mmBERT, and SEA-LION ModernBERT form the expected leading group. | No strict ordering, margins, or reasons supplied. Regional coverage is a proposed explanation, not an attributed belief. |
| Released versus controlled | Tentatively expect Nuansa to outperform, probably by little. The answer qualified this with “unless fine tune”. | Which variant, which fine-tuning condition, and how large a difference count as small are unresolved. Keep this descriptive. |
| Hard cases | Sarcasm, implicit dissatisfaction, and possibly their combination hurt more in informal social conversation than in formal writing. | The combined effect is a separate question. Informal language and social platform can be confounded. |
| Priority | Centralize existing benchmarks first, understand generalization second, then use findings to improve or build a model. | New data collection is supporting evidence, not the main deliverable. |

See the [operational hypotheses](../docs/research/hypotheses.md) for proposed tests. Future clarifications belong in new dated entries. Preserve these initial statements.

## R0 · Harness correctness plan · 2026-12-15

**Status:** remote workflow and two-pass budget confirmed by the researcher. Fixture review, resource checks and execution pending. This is an engineering check under protocol v0.2. No research ranking is proposed.

- **Question:** Does each pinned classifier produce ID-aligned decisions independent of batching, and can saved artifacts reproduce every report table?
- **Prediction:** Each system returns 98 successful predictions and exactly the two declared errors on the [100 synthetic IDs](../configs/datasets/release0.yaml). Repeated text and shuffled batches should preserve decisions under evaluation mode. Padding-dependent roundoff may perturb probabilities; a mapping or ID join error can change decisions. Synthetic vectors check polarity independently of model accuracy.
- **Rejection criteria:** unexpected or missing statuses, load or head errors, wrong native mapping, decision or tokenization changes, absolute probability difference above `1e-5`, or any changed replay table. Investigate deviations before advancing.
- **Configuration:** [baseline](../configs/experiments/release0.yaml), [shuffled](../configs/experiments/release0_shuffled.yaml), fixture v1, models A01/A05/A04 with checkpoint and tokenizer commits in the manifests. Inference seed 42, shuffle and descriptive bootstrap seed `20261215`, 500 draws to exercise replay.
- **Budget:** one baseline and one shuffled pass per model, sequentially on the same GPU. The researcher will run the [server commands](../scripts/README.md#stage-3-release-0) and paste the verifier's aggregate JSON.
- **Before execution:** fixture and configuration revision `2e96232`. Record reviewer sign-off, actual run SHA and server checks. Record returned aggregates and deviations in a later revision.

## R0 · Remote loading failure · 2026-12-16

Source: researcher-pasted terminal output. Both `release0` and `release0_shuffled` validated the three adapters and 100 requested IDs (98 eligible, two excluded). Both stopped while resolving `0xrsydn/nuansa-base`. The baseline manifest was absent, so reporting and verification could not run. No model coverage or scores are available. The remote Git SHA and HTTP status were not in the output.

The pinned Nuansa revision was publicly accessible from a separate client. Check [Hub access on the server](../scripts/README.md#stage-3-release-0) before retrying the baseline. The server-side cause remains unresolved.

## R0 · Tokenizer initialization failure · 2026-12-16

The server probe at `d168385` returned HTTP 401 with default credentials and succeeded anonymously for all three pinned configs. The next prediction attempt reached CardiffNLP's XLM-R tokenizer. SentencePiece `0.2.3` loaded bindings generated with Protobuf `7.36.1` against runtime `6.33.6` and raised `VersionError`. The same failure reproduced locally by importing `sentencepiece_model_pb2`. No completed baseline or model scores were reported.

Resync the locked `hf` extra and [validate all tokenizers](../scripts/README.md#stage-3-release-0) before retrying. The Protobuf version participates in the prediction cache key, so rerun the baseline before the shuffled pass.

## R0 · Remote baseline passed · 2026-12-16

Source: researcher-pasted output from the [baseline commands](../scripts/README.md#stage-3-release-0) and [verifier](../src/sentbench/release0.py). Run `release0`, revision `d0ee57bf5cb9bedd72e5144cdcc0b411c350d92e`, GPU 0 (NVIDIA GeForce RTX 3060), [baseline configuration](../configs/experiments/release0.yaml), float32, batch size 8, inference seed 42. The locked environment installed Protobuf `7.37.0`. All three tokenizer checks passed with implicit Hub credentials disabled.

Nuansa-Base, mdhugol and CardiffNLP each returned 100 statuses: 98 successful, two expected errors, zero missing and zero cached. The verifier confirmed the exact error categories on the excluded IDs, duplicate-text agreement and long-input truncation. Offline replay reproduced the metrics, comparisons, slice rows and Markdown report under `results/release0/`. The `torch_dtype` deprecation warning did not interrupt execution.

The baseline matched the pre-run coverage prediction. The baseline-only verifier reported `shuffled: not checked` before the second pass.

## R0 · Shuffled pass verified · 2026-12-16

Source: researcher-pasted `release0_shuffled` prediction output and `uv run --no-sync --offline python -m sentbench.release0 --shuffled`. The [second pass](../configs/experiments/release0_shuffled.yaml) used the same revision `d0ee57bf5cb9bedd72e5144cdcc0b411c350d92e` and RTX 3060 environment as the baseline. Batch size changed from 8 to 3, with shuffle seed `20261215` and inference seed `42`.

Nuansa-Base, mdhugol and CardiffNLP each returned 98 successes and the two expected errors across 100 IDs, with no missing rows or cache hits. The [verifier](../src/sentbench/release0.py) reported `replay: passed` and `shuffled: passed`. Decisions, error categories, token counts and truncation flags agreed by ID. Every absolute probability difference was within `1e-5`; the verifier does not report the observed maximum.

The result met the pre-run reproducibility criteria. Retain `results/release0/` and `results/release0_shuffled/` on the server.

## Release 0 closeout

**2026-12-16.** The researcher completed the [visual review](../docs/stages/03-review.html) after the two smoke runs. The private export's last edit was `2026-12-16T03:22:47.833Z`. Its full SHA-256 for [fixture v1](../configs/datasets/release0.yaml) matched the file used at inference revision `d0ee57b`: `c04fb8c6ee096a7c8b87460f9223d07fdc66b5f2fc2b6b837779cd3c7cb61668`.

Checked the exported choices by ID against the fixture. The reviewer confirmed all 98 sentiment labels and both expected input errors. All eight pair judgments matched: four preserving and four changing. No cases were pending, flagged or different. No corrections were needed.

**Decision:** accept fixture v1 unchanged and close Stage 3. The completed review and reproducibility checks establish harness correctness on these synthetic cases. Proceed to [Stage 4](../docs/stages/04-public-datasets.md) for public dataset integration and overlap auditing.

## P04 · Public overlap audit · planned 2026-12-16

Question: do source links change the SmSA supervision available for transfer? Prediction: at least one SmSA training or development group connects to held-out examples because NusaX translated sampled SmSA texts. A source selection confined to matching partitions could instead produce no cross-boundary links. Check linked groups and attrition by split and class; distinguish confirmed links from quarantined candidates. No model scores or ranking claims.

Use protocol v0.2, [public-v1](../docs/stages/04-public-datasets.md#audit-policy-public-v1), the [pinned source contracts](../src/sentbench/datasets/public.py) and the [Stage 4 commands](../scripts/README.md#stage-4-public-audit). Deterministic CPU processing, no random sampling or seed. Record the committed revision, authorized sources and run name before execution. Require zero controlled boundary violations. Public results and the freeze decision are pending a separate revision.

## P04 · public01 acquisition blocked · 2026-12-16

Researcher-pasted server output: revision `5046c9dfd2d464ab87f7c2bb07e656bc33a69308`, locked sync succeeded. The [three-source command](../scripts/README.md#server-handoff) stopped on HTTP 403 while fetching PRDECT-ID. A separate headers-only check of the published URL returned a Cloudflare challenge. No overlap counts or split manifests were produced. The prediction remains untested.

Retry `public01` with the original Mendeley v1 CSV staged privately and the existing checksum check enabled. Keep all three sources and the same linkage policy.

## P04 · public01 retry completed, freeze blocked · 2026-12-16

Source: researcher-pasted aggregate output from the [three-source command](../scripts/README.md#server-handoff), `public-v1`, CPU, deterministic. Last reported checkout: `5046c9dfd2d464ab87f7c2bb07e656bc33a69308`. The private run summary is `private/stage4/runs/public01/summary.json`. Each cell shows valid source rows → provisional controlled rows. All seven splits reported zero invalid records.

| Source | Train | Validation | Test or full corpus | Total |
| --- | ---: | ---: | ---: | ---: |
| NusaX | 6,000 → 396 | 1,200 → 60 | 4,800 → 396 | 12,000 → 852 |
| PRDECT-ID | — | — | 5,400 → 5,333 | 5,400 → 5,333 |
| SmSA | 11,000 → 10,521 | 1,260 → 1,252 | 500 → 492 | 12,760 → 12,265 |

The audit counted 183 exact repeats, 94 additional normalized matches and 476 pending candidates (none accepted or rejected). Of 1,000 NusaX families, 926 were unresolved. The 57 identified cross-split groups fell to zero in the controlled subset. This satisfies the boundary check on retained groups. The pooled count does not identify which groups connect SmSA training or validation to NusaX test, so the specific P04 prediction remains open.

**Decision:** keep the freeze blocked for missing IndoLEM coverage, pending decisions and unresolved families. [Replay the linkage breakdown](../scripts/README.md#explain-a-saved-audit) before changing the linkage policy. The excluded rows include quarantined cases; they are not a count of proven duplicates.

## P04 · public01 linkage replay · 2026-12-16

Source: researcher-pasted output of [`uv run --no-sync sentbench explain-public --run public01`](../scripts/README.md#explain-a-saved-audit). Diagnostic implementation: `7bc29af`; original audit: `5046c9d`. The deterministic replay used the saved decisions under `public-v1`. Each NusaX family contributes to one column.

| Split | Resolved | Pending SmSA candidate | No SmSA match | SmSA label conflict | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Train | 36 | 209 | 254 | 1 | 500 |
| Validation | 5 | 43 | 52 | 0 | 100 |
| Test | 33 | 152 | 215 | 0 | 400 |
| **Total** | **74** | **404** | **521** | **1** | **1,000** |

The 926 unresolved families reconcile with `public01`. No family failed the Indonesian-member, language-coverage or within-family label checks. The 404 count is in families with a pending SmSA candidate; the original 476 count is in candidate pairs across all sources.

**P04:** the replay identified 33 distinct official groups linking SmSA training or validation to NusaX test. This meets the pre-run prediction of at least one. The count covers established links only. “No SmSA match” means no established link or direct pending candidate under this policy; it does not establish independent origin. Keep the freeze blocked.

## P04b · NusaX candidate retrieval · planned 2026-12-16

Exploratory, after the `public01` replay and before retrieving its unmatched families. The researcher's hypothesis is that small edits left some Indonesian texts just below the 0.85 Jaccard threshold. Define “just below” as `[0.80, 0.85)`. Competing explanations include shorter texts excluded by the length rule, substantive rewriting, or no corresponding text in this SmSA snapshot.

Use the [mapping commands](../scripts/README.md#map-unmatched-nusax-families) on `public01` with [nusax-map-v1](../docs/stages/04-public-datasets.md#unmatched-family-review--nusax-map-v1). Record the committed revision with the run. CPU, deterministic, no sampling or seed. Report best eligible score bands for all 521 families, short queries, alphanumeric matches, empty shortlists and human selections by band. No eligible candidate near the cutoff would contradict the narrow threshold explanation. Similarity alone cannot verify a link; record ambiguous cases separately. No results yet.

## P04b–c · Retrieval and exploratory pilot · 2026-12-16

Researcher-pasted aggregate output from [mapping and verification](../scripts/README.md#map-unmatched-nusax-families) on `public01`. Mapping revision `e9afc581b44ce65d9f19fdf79160f228090cf6af`, `nusax-map-v1`, deterministic CPU. The 521 families comprised 254 train, 52 validation and 215 test. All had a shortlist; 111 had at least one candidate with the same alphanumeric sequence. This count overlaps the bands below.

| Best eligible Jaccard | Families | Proposed | None shown | Pending |
| --- | ---: | ---: | ---: | ---: |
| [0.80, 0.85) | 139 | 12 | 0 | 127 |
| [0.70, 0.80) | 175 | 15 | 0 | 160 |
| [0.50, 0.70) | 163 | 12 | 0 | 151 |
| Below 0.50 | 44 | 0 | 1 | 43 |

The researcher expected a plausible source in roughly half or fewer of the 40 pilot shortlists, with easier matches at higher similarity. The reviewer proposed 39 sources, including 12 selected candidates in [0.80, 0.85), and chose **None shown** once. No proposal involved multiple normalized duplicate rows or the same source proposed by two families. The reviewer reported wording and brand changes. The pilot exceeded the prediction for shortlist retrieval but provides little information below 0.50 and does not establish top-ranked accuracy.

The 438 pending families at or above 0.50 form a separate validation population. Keep the pilot export private and unchanged. No validation result or change to controlled membership is recorded here.

## P04d · Blinded top-1 validation · 2026-12-16

`public01`, Stage 4 supporting check. [D10](decisions.md#2026-12-16--d10--stage-4-supporting-linkage-validation) predicted fewer than 5% disagreements across 438 eligible families. The [protocol](../docs/stages/04-public-datasets.md#supporting-method-automatic-linkage-validation) required zero disagreements in one random draw of 55 without replacement (`nusax-top1-v1`, seed `20261216`, one-sided α = 0.05). Protocol revision `cd69fc61e40ff8ca8e3fb4a293cf44496646db91`; the server SHA was not in the pasted output.

The researcher supplied aggregate output from `uv run --no-sync sentbench validate-nusax --run public01 --verify`. Private result: `private/stage4/maps/public01/top1/result.json`. All 55 decisions were present.

| Question | Result |
| --- | ---: |
| Did the reviewer select a source anywhere in the shortlist? | 54/55 (98.2%) |
| Did the reviewer select the automatic first choice? | 53/55 (96.4%) |
| Did the reviewer select a different source? | 1/55 |
| Was the reviewer unsure? | 1/55 |

**Decision: fail.** The different choice and the uncertain case both count against automatic acceptance. The observed disagreement rate (2/55, 3.6%) was below 5%, but the sample did not establish that the population rate is below 5%. The earlier pilot measured shortlist selections (39/40), not top-1 agreement. Neither review independently verified historical origin.

Keep the 54 selections as proposals. Inspect the two exceptions privately without regrading or redrawing. Do not apply the automatic rule to the unreviewed families or change `public-v1` membership on this evidence.

### P04d follow-up · 2026-12-16

After seeing the automatic first choices in the private comparison, the same reviewer withdrew the alternative selection and resolved the uncertain case in favor of the automatic choice. Together with the 53 original agreements, the reviewer now endorses all 55 proposed links. Only the two exceptions were revisited.

This clarification was unblinded and came after the [original result](#p04d--blinded-top-1-validation--2026-12-16) was recorded at `09cb09ccda0a4c66f929e38e1356cc77d063a94e`. It closes the discrepancy review. The predeclared test remains **53/55, fail**. The later endorsement cannot establish a disagreement rate below 5% for the 438 families.

## P04e · Four-source audit and freeze · planned 2026-12-16

**Initial status before [D17](decisions.md#2026-12-16--d17--indolem-fold-0-integration).** The [official documentation and licensing review](../docs/stages/04-public-datasets.md#indolem-fold-0) established the proposed fold and mixed domains. Upstream authorization, original file hashes, observed class distributions and independent confirmation of the mapping were outstanding. Keep the `public01` audit and P04d verdict as historical evidence.

Under [D11](decisions.md#2026-12-16--d11--conservative-exclusion-and-indolem), the deterministic CPU audit uses `public-v2` with no sampling or seed. Record the clean commit before the [four-source run](../scripts/README.md#audit-all-four-sources). Expect unresolved links to reduce coverage but leave zero identified controlled boundary crossings. A transitive link or changed source could invalidate that expectation. Require full exclusion of blocked components, consistent linked families, preserved official splits and reproducible controlled IDs.

Record the server revision, aggregate rows and groups by split and class, exclusions, residual uncertainty, and both [verification outcomes](../scripts/README.md#review-and-freeze) in a subsequent revision. Synthetic checks cannot establish real coverage, permissions or a completed freeze.

### P04e implementation check · 2026-12-16

Local synthetic verification of `6d192f64e9aa24fdcb0a03fe75d3fbbace567e9e`, CPU, deterministic audit. `uv run --offline --no-sync pytest -q` passed all 53 tests. Ruff lint and format checks passed for `src/sentbench`, `scripts` and `tests`. The [four-source fixture](../tests/test_stage4.py) exercised both manifests and frozen ID replay with invented records and a stand-in revision. Altered inputs, approvals, quarantined membership, manifests and IDs failed verification. A separate CLI check without permission evidence stopped before creating a run.

The offline dashboard displayed both policies. Replaying a synthetic `public-v1` run built at `3c9d3e8` preserved its files and review queue identity. The real `public01` run remains on the server. **Stage 4 remains open:** no authorized IndoLEM inputs, four-source server result or verified Track B freeze have been reported.

## P04f · Three-source preparation · planned 2026-12-16

**Pre-run expectation.** Under [D16](decisions.md#2026-12-16--d16--three-source-preparation), run [prep01](../scripts/README.md#three-source-preparation) on CPU at a clean recorded revision. The audit is deterministic with no sampling. Expect unchanged official and retained counts relative to [public01](#p04--public01-retry-completed-freeze-blocked--2026-12-16): the same cached sources, matching rules, pending decisions and exclusion priority apply. A changed input, grouping rule or imported decision could invalidate this comparison.

Require both manifests to replay, zero controlled crossings and full quarantine of pending and unresolved groups. Review per-split class and group coverage against the reference. Report the commit and aggregate results separately. This check cannot establish final four-source coverage or authorize Track B.

### P04f · prep01 verified · 2026-12-16

**Pass for three-source preparation.** The researcher supplied the server verification message and aggregates from `private/stage4/runs/prep01/summary.json`. Command: `uv run --offline --no-sync sentbench prepare-public --run prep01` at `a0f56a4cb2c5c1f088d5bd6f677e3542cd203936`, `public-v2`, Unicode 15.1.0, deterministic CPU, no seed. The command verified the `public01` inputs and both manifests. The earlier `public-v1` summary at `5046c9d` is the reference only.

All seven official and controlled row counts matched [public01](#p04--public01-retry-completed-freeze-blocked--2026-12-16). Groups and class counts below describe the controlled splits.

| Source | Split | Official | Controlled | Groups | Negative | Neutral | Positive |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SmSA | Train | 11,000 | 10,521 | 10,460 | 3,252 | 1,009 | 6,260 |
| SmSA | Validation | 1,260 | 1,252 | 1,252 | 392 | 127 | 733 |
| SmSA | Test | 500 | 492 | 492 | 204 | 80 | 208 |
| NusaX | Train | 6,000 | 396 | 33 | 168 | 192 | 36 |
| NusaX | Validation | 1,200 | 60 | 5 | 12 | 48 | 0 |
| NusaX | Test | 4,800 | 396 | 33 | 120 | 240 | 36 |
| PRDECT-ID | Full corpus | 5,400 | 5,333 | 5,224 | 2,814 | — | 2,519 |

Identified cross-split groups fell from 57 to zero. All 476 near candidates remained pending and 926 of 1,000 NusaX families remained unresolved. The 900 pending groups and 923 unresolved groups overlap: their union quarantined 1,419 groups (11,641 rows). This left 17,465 of 18,884 distinct groups across sources. Split priority removed another 69 rows, leaving 18,450 of 30,160.

**Decision:** keep controlled NusaX descriptive. Its test split represents only 33 groups and validation lacks positive examples. `Partial source coverage` was the sole blocker. Track B remains unfrozen pending a fresh four-source audit and freeze verification.

### P04e · IndoLEM integration plan · 2026-12-16

**Pre-run expectation.** Under [D17](decisions.md#2026-12-16--d17--indolem-fold-0-integration), add only the original IndoLEM fold 0 to the [verified three-source inputs](#p04f--prep01-verified--2026-12-16). The baseline establishes the CSV columns. The pinned SEACrowd loader maps `0` to negative and `1` to positive. Check the private source records and trusted split hashes before the [offline run](../scripts/README.md#audit-all-four-sources).

Run `public02` and `verify-public --run public02 --prepared-from prep01` at the same clean commit, CPU, deterministic `public-v2`, no seed. Expect the earlier official rows to remain identical. New links can remove previously retained rows through quarantine or split priority. With decisions still pending, investigate any gains before freezing. Report changes by source and split, IndoLEM class and group support, and controlled crossings. Record actual results and any subsequent freeze separately.

### P04e · public02 stopped before input access · 2026-12-16

Researcher-pasted server output, revision unreported. The [four-source audit](../scripts/README.md#audit-all-four-sources) stopped because `indolem.json` or `indolem-evidence` was missing or unusable. The separate `verify-public --run public02 --prepared-from prep01` command then failed because the audit had not produced `applied.json`. Neither the SmSA record nor the fold files were checked. No four-source counts, manifests or freeze resulted.

The researcher's subsequent server check found all four private record and evidence files absent. All three staged fold 0 files were nonempty. The reported source checkouts match the pinned IndoLEM (`777fdc680cfa85243f08e60045e3d34ca49756ed`) and IndoNLU (`ce728f6926a36174b9923dfe49d6a6839b6e9bb7`) revisions. The hotel-source checkout was `annisanurulazhar/absa-playground@96d9e309b8a6b06e1ac8efc53d753b7276c69d3f`. These checks establish neither the original fold checksums nor the applicable terms.

### P04e · Private setup passed · 2026-12-16

The researcher reported a server fast-forward to `fe41a7c` and ran `uv run --offline --no-sync sentbench setup-public` from `~/nlp/`. The [setup](../scripts/README.md#set-up-the-private-records) verified both private records and their evidence digests. All three staged IndoLEM fold 0 files matched the supplied reference hashes. The maintainer is responsible for the underlying terms and reference provenance.

### P04e · public02 verified · 2026-12-16

**Four-source audit passed.** The researcher supplied the [server verification](../scripts/README.md#audit-all-four-sources) message and aggregates from `verify_public("public02", prepared_from="prep01")` at `fe41a7c8a54092efda223d98a43b59d5914449bc`. Deterministic CPU, `public-v2`, no sampling or seed. Both manifests replayed, with no invalid rows or blockers and `frozen=False`.

Counts are official → controlled. Each class cell gives rows / groups containing that class. Groups can contain multiple labels and span sources. PRDECT-ID and IndoLEM are binary.

| Source | Split | Rows | Distinct groups | Negative | Neutral | Positive |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| IndoLEM | Train | 3,638 → 3,401 | 3,557 → 3,358 | 2,567/2,513 → 2,453/2,425 | — | 1,071/1,048 → 948/935 |
| IndoLEM | Validation | 399 → 375 | 398 → 375 | 282/281 → 269/269 | — | 117/117 → 106/106 |
| IndoLEM | Test | 1,011 → 963 | 1,001 → 955 | 713/707 → 690/686 | — | 298/295 → 273/270 |
| NusaX | Train | 6,000 → 396 | 499 → 33 | 2,304/192 → 168/14 | 1,428/119 → 192/16 | 2,268/189 → 36/3 |
| NusaX | Validation | 1,200 → 60 | 100 → 5 | 456/38 → 12/1 | 288/24 → 48/4 | 456/38 → 0/0 |
| NusaX | Test | 4,800 → 396 | 399 → 33 | 1,836/152 → 120/10 | 1,152/96 → 240/20 | 1,812/151 → 36/3 |
| PRDECT-ID | Full corpus | 5,400 → 5,333 | 5,288 → 5,224 | 2,821/2,746 → 2,814/2,740 | — | 2,579/2,542 → 2,519/2,484 |
| SmSA | Train | 11,000 → 10,520 | 10,933 → 10,459 | 3,436/3,412 → 3,251/3,227 | 1,148/1,138 → 1,009/1,000 | 6,416/6,383 → 6,260/6,232 |
| SmSA | Validation | 1,260 → 1,252 | 1,260 → 1,252 | 394/394 → 392/392 | 131/131 → 127/127 | 735/735 → 733/733 |
| SmSA | Test | 500 → 492 | 500 → 492 | 204/204 → 204/204 | 88/88 → 80/80 | 208/208 → 208/208 |

The audit found 322 exact repeats and 112 additional normalized matches. All 649 near candidates remained pending. Of 1,000 NusaX families, 926 remained unresolved. The union of 1,104 pending and 923 unresolved groups quarantined 1,623 groups and 11,871 rows. Split priority removed 149 more rows. Overall, 35,208 → 23,188 rows and 23,775 → 22,152 distinct groups. Identified cross-split groups fell from 119 to zero. Unknown links can remain.

**Impact versus [prep01](#p04f--prep01-verified--2026-12-16)** (`a0f56a4cb2c5c1f088d5bd6f677e3542cd203936`): one negative SmSA training row lost, no other losses and no gains across the seven earlier splits. IndoLEM retained 4,739 of 5,048 rows, with 230 pending-match exclusions and 79 split-priority exclusions. Only the fold 0 test split supplies supplementary evaluation. Its 955 controlled groups include one containing both labels. Resample whole groups. Keep NusaX descriptive: 33 controlled test groups, only three positive.

**Decision:** the observed coverage supports the [private Track B freeze](../scripts/README.md#review-and-freeze) from `public02` at the same revision. Expect 10,520 SmSA training and 1,252 validation IDs. Stage 4 remains open until the frozen IDs replay and both splits validate.

### P04e · Stage 4 closeout · 2026-12-16

**Pass.** The researcher reported `Verified frozen Track B IDs and both runs.` from the [server freeze and replay](../scripts/README.md#review-and-freeze). The verifier reproduced the reviewed [four-source audit](#p04e--public02-verified--2026-12-16) `public02` and `frozen01`, including the private SmSA supervision IDs. Revision `fe41a7c8a54092efda223d98a43b59d5914449bc`, `public-v2`, deterministic CPU, no sampling or seed.

| Validated split | Expected from public02 | Requested | Eligible | Excluded at validation |
| --- | ---: | ---: | ---: | ---: |
| `stage4-frozen01-controlled-smsa-train` | 10,520 | 10,520 | 10,520 | 0 |
| `stage4-frozen01-controlled-smsa-validation` | 1,252 | 1,252 | 1,252 | 0 |

Both counts matched the reviewed splits. Validation removed no further rows after overlap filtering. Use `frozen01` for Track B supervision and the four-source freeze for Stage 5 independence checks. Preserve both runs, the inputs and the evidence privately. The independent benchmark and training protocol have separate freeze requirements.

## P05a · Annotation guide trial · planned 2026-12-16

**Coordinator notes, not reviewer instructions.** Under [D12](decisions.md#2026-12-16--d12--evidence-constrained-pragmatic-interpretation), can two reviewers distinguish a status update from an implicit complaint using only the supplied wording? The researcher proposed these interpretations before independent review. Keep the examples out of both trial and benchmark.

| Discussion example | Preliminary interpretation | Evidence and competing reading |
| --- | --- | --- |
| Kak, pesanan saya belum dikirim. | Neutral | A status report. Dissatisfaction could be inferred from the situation alone. |
| Kak, pesanan saya kok belum dikirim? | Negative, trial-sensitive | Surprise at an unmet expectation may support mild dissatisfaction. It could also be a genuine inquiry. |
| Kak, pesanan saya belum dikirim juga sampai sekarang. | Negative | The combination of *belum*, *juga* and *sampai sekarang* emphasizes a continuing unmet expectation more strongly than the bare report. |

Expect the surprise-marker boundary to be less clear than the sustained-delay wording. A competing explanation is that reviewers infer complaint from the event or apply a keyword rule. Examine fresh contrasts and reviewers' quoted evidence, including cases of surprise without dissatisfaction. The [60-comment trial](../docs/stages/05-independent-benchmark.md#independent-guide-trial) assesses agreement under one guide. It cannot establish that this guide outperforms another.

**Preparation · 2026-12-16.** The researcher reported laboratory approval for the guide trial and acceptance by two annotators. The researcher will serve as adjudicator and will not provide either initial annotation.

**Packets prepared · 2026-12-16.** Both offline forms embed [guide v0.1](../docs/stages/05-annotation-id.md) at `54beac1`. The private `private/prep-p05a/manifest.json` records the synthetic inventory fingerprint, opaque IDs, scenario families, seeds, presentation orders and file checksums. Each reviewer receives only their assigned HTML file. Archive the manifest privately on the server before distribution. Browser checks with synthetic answers verified both 60-item exports, draft recovery, evidence validation and rejection of the other packet's draft. No human responses or agreement results are recorded.

Preserve both original submissions and calculate agreement on all 60 paired responses before adjudication. The researcher knows the predictions above. For each disagreement, record a separate decision, textual evidence and rationale under the guide, retaining unresolved cases. Report ambiguity, evidence quality, timing, exclusions and revisions after the trial.

**Annotation in progress · 2026-12-16.** The researcher reported that independent annotation is underway. The [analysis workflow](../scripts/README.md#stage-5-guide-trial-analysis) checks both final submissions against the distributed guide and packet identities. Preserve all 60 paired decisions, including `indeterminate`, for the pre-adjudication matrix and unweighted kappa. Keep the separate adjudication worksheet private. No human responses or estimates have been analyzed here.

**Provisional snapshot · 2026-12-19.** The coordinator created and verified
`private/prep-p05a/provisional-v1/` under [D18](decisions.md#2026-12-19--d18--provisional-p05a-labels-with-one-human-reviewer)
from the original manifest, B's final submission and both previously frozen
AI exports. The [offline check](../scripts/README.md#provisional-p05a-freeze-while-a-is-pending)
verified coverage of all 60 trial IDs. Coverage includes unresolved items.
No agreement results were displayed. Human adjudication and F2 remain pending;
the snapshot is ineligible for F5.

Working tree based on `d080d837c810502d50971be52f4fd4cfc3dd265e`. Git blob IDs at freeze:

| File under `src/sentbench/` | `git hash-object` |
| --- | --- |
| `trial_provisional.py` | `0dd3d36c489a86777e188732526ed1bb9bee5aea` |
| `trial_ai.py` | `9337f486d578e0c53a9dee0582aaf4fa2f8606c7` |
| `trial.py` | `ead15df3ced315e4ec3004b998b901ed8aa2c953` |
| `cli.py` | `64b76d628802a825cf55e033a0aef0a52980c0df` |

**F2 preparation · 2026-12-20.** After the public Track A and B analyses,
reviewed [guide v0.1](../docs/stages/05-annotation-id.md) and prepared the
[coordinator checklist](../docs/stages/05-f2-review.md). No human answers,
provisional labels or AI votes were opened for this preparation. The handout
still matches `54beac1`. The request rule may obscure an evaluation in a
genuine question. Review both directions of the neutral–negative boundary
and separate missing context from equally supported interpretations.
These are concerns about wording, not observed annotation errors.

The [offline workflow](../scripts/README.md#stage-5-guide-trial-analysis)
now records directional counts, separates agreed and adjudicated unresolved
cases, and checks implicit evidence and explicitness notes independently
of the sentiment worksheet. Tested with invented submissions only. Keep
both human exports and the pre-adjudication results intact. Guide changes,
any necessary fresh retest and the F2 decision remain pending.

### P05a · F2 closeout · 2026-12-22

Both final human exports validated against the original manifest and guide
v0.1. The [offline analysis](../scripts/README.md#stage-5-guide-trial-analysis)
at `71c41b42f3bba50563faac8229e71dce536fdc2e` (analyzer Git blob
`9e747fa9e3f5e54df16c2009042474cca6298abf`) preserved all 60 paired
judgments, including `indeterminate`, before adjudication. The researcher
adjudicated disagreements with reviewer answers hidden until decisions
were locked. The researcher knew the original trial expectations.

Both verified worksheets reconciled with the original report: all label
disagreements, implicit judgments including agreements, and differences in
explicitness were covered. No issue code recurred across distinct scenarios
and no evidence issue was flagged on matching labels. This check does not
establish how often these issues occur in natural comments. The private
analysis retains the agreement table, times, adjudication and evidence
records. The provisional AI snapshot played no role in this decision.

[D21](decisions.md#2026-12-22--d21--indonesian-guide-approval) records
human approval and staffing. Keep trial examples and related scenarios
outside the benchmark. Main-round hours and allocation remain open.

### P05a · F3 staffing evidence · 2026-12-22

After human verification, an offline exploratory comparison checked the two
frozen AI exports against the adjudicated responses. The two judges agreed
on nearly all items, including shared errors. Disagreement between the models
failed to identify the human disagreements. A retrospective shortcut that
skipped the second reader on three-way agreement depended on which human
read first. The trial cannot establish the risk of that shortcut on natural
comments. The researcher retained two independent human readings for F3.
No projected AI savings enter the capacity model.

The [workload configuration](../configs/simulations/capacity-f3.yaml) replaces
the single-timer sensitivity calculation in P05c for planning. It uses
the original two form timers and the separate evidence and adjudication
timers. These describe the constructed guide trial. The evidence timer
covers both implicit judgments and explicitness notes. Treat it as a rough
lower-cost scenario and check the heavier assumptions separately.

## P05b · Public natural-source screen · 2026-12-16

The [eligibility matrix](../docs/stages/05-source-eligibility.md) records a documentation review under [D15](decisions.md#2026-12-16--d15--stage-5-methodology) after Stage 4 closeout at `d080d83`. No source qualified for the C1 draw. The buyer-interaction deposits need evidence that they preserve individual exchanges. The product portion of the mixed-domain ASTE release explicitly derives from PRDECT-ID.

No comments, submissions or item matches were examined. The [four-source freeze](#p04e--stage-4-closeout--2026-12-16) remains the reference for later authorized checks. F2 awaits both final exports, agreement before adjudication and guide review. F3 awaits authorized frames, precision and capacity. No allocation or protocol change.

**Buyer-interaction follow-up · 2026-12-19.** The [revised screen](../docs/stages/05-source-eligibility.md#buyer-interactions)
keeps both Zenodo deposits pending. Their metadata leaves the message unit and
conversation keys unresolved. The Berrybenka study documents a relevant channel
but does not establish a reusable original export. Exclude the generated MINT-E
dialogues and the translated Indonesian MICCS test sets from C1. The coordinator
has a draft request for documentation. No contact, download or sampling occurred.

**Buyer and customer-service acquisition plan · 2026-12-20.** Under
[D19](decisions.md#2026-12-20--d19--additional-source-review), the
[ranked plan](../docs/stages/05-buyer-acquisition.md) puts Marketplace
Comment first among the deposits because it reports text. Discussion
coverage remains unknown. KASKUS has a possible partner licensing route.
For support conversations, the Berrybenka study documents Indonesian
chats before normalization. No reuse authorization for the original chats
was established. No contact, dataset download, or overlap check occurred.
F3 and C1 remain pending.

## P05c · First-pass workload sensitivity · 2026-12-19

Exploratory planning under [D18](decisions.md#2026-12-19--d18--provisional-p05a-labels-with-one-human-reviewer).
Use only B's recorded active time from the verified submission. No label analysis,
agreement estimate or model evaluation. The unit is person-hours per 100 submitted
texts, independent of how many survive review. Assume B's observed mean for one
reviewer. Before checking the timer, set the other reviewer's time per judgment
to 0.75, 1 or 1.5 times that mean. These are sensitivity assumptions, not observed
bounds. The trial mix and timer behavior may differ from future fieldwork.

Run `uv run --offline --no-sync python scripts/trial_workload.py` locally.
Script blob `9be0e541e53b13a697d65e775c2a71b550602992`. Deterministic arithmetic,
no sampling. Keep F3 open until reviewer capacity and statistical support are known.

The form recorded 27.93 active minutes for 60 judgments, or 27.93 seconds per
judgment. The timer stops on pause and when the tab is hidden. It can include
idle time while visible. It does not measure effort per comment or time spent
outside the form.

| Assumed time per judgment for reviewer two relative to B | Combined first-pass person-hours per 100 texts |
| --- | ---: |
| 0.75 times | 1.36 |
| Same | 1.55 |
| 1.5 times | 1.94 |

These scenarios cover two independent human readings per text. They exclude
authoring, breaks, evidence review, adjudication and construction checks.
Confirm available hours and task-specific timing before setting an allocation.
No votes, model agreement or provisional labels entered the calculation.

## P05d · Matched diagnostic rehearsal · 2026-12-19

Exploratory construction check for [C2 and C3](../docs/research/hypotheses.md#matched-register-design-for-c2-and-c3).
The coordinator recorded the event, target, outcome, facts, context and positive
alternative for each scenario in `private/prep-p05d/scenarios.json` before drafting
variants. Exclude all AI-written rehearsal material, including controls and related
rewrites, from the benchmark. No trial answers or model predictions inform the drafts.

Check that each scenario supplies the same six negative cells for both contrasts.
Keep praise separate. Informal wording may shorten explicit complaints more than
it shortens implied ones. A competing possibility is that all conditions shorten
similarly. Count whitespace-delimited words, compare paired lengths and inspect
punctuation and changes in meaning. These checks flag writing issues only. No
sampling, inference, acceptance threshold or model scoring.

**Rehearsal result.** The [offline check](../scripts/README.md#check-the-p05d-writing-rehearsal)
(`scripts/check_diagnostics.py`, Git blob `5dc03eff7fdd76a08706a3e08ce375ea39799276`)
found four complete draft families in `P05d-rehearsal-v1`. They contain 24
complaints and eight separate praise controls. The following counts describe
the draft wording, before any human review.

| Intended condition | Informal shorter / pairs | Same length / pairs | Question marks, formal / texts | Question marks, informal / texts |
| --- | ---: | ---: | ---: | ---: |
| Explicit complaint | 2/4 | 2/4 | 0/4 | 0/4 |
| Sarcastic complaint | 4/4 | 0/4 | 0/4 | 0/4 |
| Implicit complaint | 4/4 | 0/4 | 2/4 | 2/4 |
| Genuine praise | 1/4 | 3/4 | 0/4 | 0/4 |

The informal challenge texts shortened more consistently than the explicit
baselines. Question marks appeared only in implicit complaints, equally often
in both registers. That pattern can signal condition but gives no evidence
of a register effect. A wording review also flagged a possible shift from
evaluating the result to blaming the person responsible, and a rhetorical
question that could sound sarcastic. Private notes are in `private/prep-p05d/review.md`.

The [author worksheet](../docs/stages/05-diagnostic-author-id.md) asks speakers
to check these cues on fresh material. Keep the F1 contrasts unchanged. No
rehearsal family has been independently validated or admitted to the benchmark.

## P05e · Available-size precision check · 2026-12-19

The researcher requested a first benchmark with existing resources. Use the
Stage 4 reference splits, described by `configs/benchmarks/reference-v0.yaml`
(blob `5489efd4025c0c8f57b57314da939e5ac8d519ef`). No new collection, training,
model run, or admission to the independent benchmark. The guide trial and
rehearsal determine **sizes only**. No observed predictions, agreement or
class counts enter the C1–C3 simulation.

**Before simulation.** Expect the available-size designs to miss the proposed
precision or power targets, particularly with cluster losses. Strongly paired
errors could instead narrow the differences. Simulate separate hypothetical
studies with four independent six-cell families plus eight controls, or 12
natural comments per domain. Neither population exists as validated gold.
The trial timer supplies only a first-pass workload assumption.

Run `sentbench simulate-stage5 --config stage5-smoke` for wiring, then
`sentbench simulate-stage5 --config stage5-v0` on synthetic CPU arrays.
Use 100 studies per scenario for the exploratory v0 check, 10,000 shared
bootstrap draws per supported study, generator seed `20261222` and bootstrap
seed `20261215`. Withhold recommendations from this small run. Treat 0.02
and 0.05 as hypothetical effects and separately proposed half-widths for C1
and C2/C3. Check power at 80%, support plus precision at 90%, unsupported
studies at most 5%, and null family-wise rejection at most 5%. Withhold
degenerate intervals and studies with more than 5% invalid draws. Review
coverage and Monte Carlo uncertainty before considering any F3 decision.

| Input | Git blob |
| --- | --- |
| `configs/simulations/stage5-smoke.yaml` | `ebc3f47df826518b08360fdf644673de0119532d` |
| `configs/simulations/stage5-v0.yaml` | `fe7152f37598a287d105e1a3c070d603ee5daa9f` |
| `src/sentbench/evaluation/contrasts.py` | `aae34c6f4be7c82b6644629717c68cbfce699a43` |
| `src/sentbench/planning.py` | `89db1117034bc07275056cec849745e0397cda32` |

**Numerical check and replay decision.** The initial four-family null simulation
rejected at least one true null in 31 of 100 studies. Enumerating the 256 ordered
resamples for each of the same studies gave 30 of 100. With so few families,
the distribution is discrete. Repeat the same seeded check using integer
totals for diagnostic tail comparisons to preserve ties. Enumeration uses
exact bootstrap mass, whereas the simulation uses the registered Monte Carlo
correction. Preserve the original protocol. After seeing the first run, add a
90% conditional coverage screen for future exploratory recommendations. This
screen is provisional and cannot qualify the design for confirmatory use.

Replay blobs: `contrasts.py` `a9e946f48f3cf9d8d5adfd4aabcdfa97b02d8102`,
`planning.py` `162cc8330218241429e8caa79a37a7c2f3fe5f11`,
`scripts/check_stage5_null.py` `44612c59abe3276cec3d0468705dd11c5813d680`.

**Replay result.** [Offline report](../docs/stages/05-precision.html), NumPy 2.5.5,
[reproduction](../scripts/README.md#stage-5e-precision-study). The corrected null
check and enumeration both rejected at least one diagnostic null in 30/100
studies (Monte Carlo Wilson interval 21.9–39.6%). This exceeds the 5% target.
Four hypothetical families support a workflow demonstration only.

| Hypothetical design and effect | Mean 95% half-width | Support and desired precision | Rejected after Holm |
| --- | ---: | ---: | ---: |
| 60 natural comments, C1 +0.02 | 0.0778 | 0/100 | 8/100 |
| Four families, C2 +0.05 | 0.1718 | 3/100 | 8/100 |
| Four families, C3 +0.05 | 0.1679 | 5/100 | 13/100 |

The candidate scenarios missed the proposed precision targets. Poor null
calibration prevents interpreting the diagnostic rejection rates as reliable
power. The C1 null rejected in 3/100 studies, with substantial uncertainty.
These are design simulations only. No independent benchmark size was selected.
The larger natural and diagnostic grids remain unrun. No public test predictions
were made. Continue with the descriptive reference suite while F2–F5 stay open.

### Reference v0 · Server verification passed · 2026-12-19

The researcher applied `benchmark-v0.patch` and returned aggregate stdout from
`uv run --offline --no-sync sentbench benchmark-v0 --verify`. The server reported
`verified: true` for `nuansa_base`, `mdhugol` and `cardiff`. The eight split
counts matched the [Stage 4 audit](#p04e--public02-verified--2026-12-16):

| Test population | Official | Controlled | Scoring |
| --- | ---: | ---: | --- |
| SmSA | 500 | 492 | Three classes |
| NusaX | 4,800 | 396 | Three classes |
| IndoLEM fold 0 | 1,011 | 963 | Unrestricted binary |
| PRDECT-ID full corpus | 5,400 | 5,333 | Unrestricted binary |

The [suite](../configs/benchmarks/reference-v0.yaml) pins the `frozen01`
manifest revision `fe41a7c8a54092efda223d98a43b59d5914449bc`. Verification
was deterministic, with no inference, sampling or performance metrics.

**Controlled SmSA preflight · 2026-12-19.** The follow-up server output confirmed
HEAD `fe41a7c8a54092efda223d98a43b59d5914449bc` with `benchmark-v0.patch`
SHA-256 `01f0fb6111b3fd0c3a075dc6826bc6a0a24f703e71b074e99d986401b1d3061a`,
matching the local patch. `uv run --offline --no-sync sentbench validate
--experiment reference-v0-controlled-smsa --tokenizers` reported 492 requested,
492 eligible and zero excluded. Nuansa Base `66f8673` and mdhugol `80ccb4c`
loaded BertTokenizerFast. Cardiff `f2f1202` loaded XLMRobertaTokenizerFast.
At 20:14:17 server time, `nvidia-smi` showed both RTX 3060 devices idle
(1 of 12,288 MiB in use each), `free -h` reported 57 GiB available, and
`df -h .` reported 622 GiB available. Recheck the device before inference.
Model weights and scores remain unverified for this run.

**Before inference · `reference-v0-controlled-smsa`.** The researcher predicts
Nuansa Base will lead mdhugol and Cardiff on three-class macro-F1. No effect
size or mechanism was specified. Compare the observed ordering and paired
differences with 95% group bootstrap intervals (10,000 draws, seed `20261215`).
Incomplete coverage withholds the affected comparisons. Report truncation and
failures. Nuansa reports SmSA training exposure, so this descriptive public
comparison cannot establish independent transfer.

Approved budget: one sequential pass per classifier on one free GPU, seed 42,
batch size 8, maximum length 128, float32. No tuning or other splits.
Run `sentbench predict --experiment reference-v0-controlled-smsa` followed by
`sentbench report --run reference-v0-controlled-smsa`. Keep the run directory
private and return aggregate metrics only.

### Reference v0 · Controlled SmSA results · 2026-12-19

The researcher ran the registered commands on GPU 0 and supplied the aggregate
report from `results/reference-v0-controlled-smsa/report.md`. Each classifier
scored all 492 eligible comments with no failures, exclusions or cache hits.
The `torch_dtype` deprecation warning did not interrupt inference.

| System | Macro-F1 | Accuracy | Negative recall | Negative FPR | Truncated | Macro-F1 on 486 common untruncated texts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Nuansa Base | 0.9249 | 0.9451 | 0.9951 | 0.0417 | 6 | 0.9233 |
| mdhugol | 0.8878 | 0.9207 | 0.9902 | 0.0556 | 0 | 0.8852 |
| Cardiff | 0.8505 | 0.8943 | 0.9657 | 0.0660 | 1 | 0.8510 |

| Paired macro-F1 difference | Estimate | Descriptive 95% interval |
| --- | ---: | ---: |
| Nuansa Base minus mdhugol | 0.0371 | [0.0039, 0.0719] |
| Nuansa Base minus Cardiff | 0.0744 | [0.0345, 0.1172] |
| mdhugol minus Cardiff | 0.0373 | [−0.0026, 0.0782] |

All 10,000 paired draws across 492 groups were valid (seed `20261215`).
Nuansa Base led as predicted. Both of its pairwise intervals exclude zero,
although the lower bound against mdhugol is close to zero. The mdhugol–Cardiff
gap is indistinguishable from sampling noise. These are individual descriptive
intervals without multiplicity adjustment. The ordering persisted on the common
untruncated subset. No paired intervals were reported for that subset.

Retain this public reference result. The [exposure record](../docs/stages/04-public-datasets.md#released-system-exposure)
documents Nuansa's reported SmSA training exposure. The controlled split cannot
rule out prior exposure by released systems. No inference about C1–C3 follows.
The one-pass budget is complete. Use saved aggregate class metrics for further
inspection before considering additional inference.

**Exploratory class breakdown.** The researcher recalled expecting the largest
Nuansa advantage on neutral after sharing the class results. Only the overall
winner prediction was recorded before inference. The first pasted block lacked
a heading. Its confusion matrix reproduced mdhugol's reported macro-F1,
accuracy and negative recall. The researcher supplied Cardiff's aggregate
breakdown separately and recalled expecting neutral to be its weakest class.

| Class | Nuansa Base F1 | mdhugol F1 | Cardiff F1 |
| --- | ---: | ---: | ---: |
| Negative | 0.9690 | 0.9573 | 0.9381 |
| Neutral | 0.8514 | 0.7761 | 0.6944 |
| Positive | 0.9544 | 0.9299 | 0.9190 |

Source: `results/reference-v0-controlled-smsa/metrics.json`, `per_class` and
`confusion`, same run as above. Using unrounded F1 values, the neutral
difference divided by three accounts for 2.51 of the 3.71 macro-F1 points
(67.5%). On 80 gold neutral texts, the counts predicted negative, neutral and
positive were 9/52/19 for mdhugol and 7/63/10 for Nuansa. Neutral recall rose
from 65.00% to 78.75% while precision fell from 96.30% to 92.65%. Of the 12
net additional correct decisions, 11 came from neutral and one from negative.
The aggregate tables cannot identify individual corrections or establish a
paired class-specific confidence interval.

Cardiff's matrix reproduced its 0.8505 macro-F1 and 440 correct decisions
out of 492. It classified 50 of 80 neutral texts correctly, assigned 13 to
negative and 17 to positive. It also classified five negative and nine positive
texts as neutral. Its neutral precision was 78.13% and recall was 62.50%.
All three systems had their lowest F1 on neutral. Gold neutral texts accounted
for 17 of Nuansa's 27 errors, 28 of mdhugol's 39 and 30 of Cardiff's 52.
Neutral F1 accounted for 70.3% of Nuansa's macro-F1 advantage over Cardiff.
The matrices alone cannot identify the linguistic causes of the errors.

### Reference v0 · Seven remaining splits approved · 2026-12-19

**Before inference.** The researcher approved one sequential pass per classifier
on one free server GPU for all seven remaining splits. The [RQ3 analysis plan](reference_v0.md)
records the evidence already seen, exploratory predictions, counterexamples,
source exposure, selection caveats and [execution order](../scripts/README.md#complete-reference-v0).
Controlled SmSA is replay-only. No independent benchmark or C1–C3 change.

Start with controlled and official NusaX, then both protocols for IndoLEM fold 0
and PRDECT-ID, then official SmSA. Limit: 21 classifier passes, 55,209 example
predictions, no tuning or automatic reruns. Same `frozen01`, three pinned models,
inference seed 42, float32, batch 8, length 128. Use 10,000 paired connected-group
draws with seed `20261215` for descriptive gaps. Report both binary decisions
from one set of probabilities.

Reproduce on the [controlled SmSA server base](#reference-v0--server-verification-passed--2026-12-19)
with the additional `reference-v0-remaining.patch` (SHA-256
`91252920ddb829d655217136a0dfa3bc8fe29ba830b4dd027a3f70968a546c3b`,
plan Git blob `6a5386a521dedb685bd3f1483e4498f903ef3807`). Use
`uv run --offline --no-sync python -m sentbench.reference_v0 check`, then
`run` with the selected GPU. `replay` only reads saved runs and configuration.
**Server preflight · 2026-12-19.** `bash scripts/remote.sh status` confirmed
`fe41a7c8a54092efda223d98a43b59d5914449bc`, 57 GiB available RAM, 622 GiB
free disk and two idle RTX 3060s with 11,909 MiB free each. No compute
processes were listed. Both patch digests and the runner and suite blobs
matched. Kept the patched checkout and pinned environment: Python 3.13.13,
PyTorch 2.15.0, CUDA 13.2, Transformers 4.57.6, Tokenizers 0.22.2, NumPy
2.5.5 and Polars 1.44.2, matching the saved controlled SmSA manifest.

`check` verified controlled SmSA for replay and seven pending splits with
the expected sizes. All three tokenizers loaded for controlled NusaX, with
396/396 rows eligible. The offline Transformers Mistral regex warning on
Cardiff was reviewed: `XLMRobertaTokenizerFast` uses Unigram with Metaspace.
No tokenizer override was applied. Started at 22:59 WIB with:

```bash
bash scripts/remote.sh start ref-v0-seven-01 env CUDA_VISIBLE_DEVICES=0 HF_HUB_OFFLINE=1 uv run --offline --no-sync python -m sentbench.reference_v0 run
```

### Reference v0 · Public results · 2026-12-19

**Complete.** `ref-v0-seven-01` exited 0 at 23:01 WIB. All 55,209 new
predictions succeeded across 21 passes with zero missing, failed or cached
predictions. Controlled SmSA was replayed only. The `torch_dtype` deprecation
and the Cardiff warning documented above did not interrupt inference. The
approved budget is spent. No model, tokenizer, threshold or split changed.

[Full aggregate tables](reference_v0_tables.md) · [Analysis plan](reference_v0.md) ·
[Replay instructions](../scripts/README.md#complete-reference-v0)

**Checks.** All 12 scoring reports matched the expected row counts. Recomputing
accuracy and macro-F1 from the confusion matrices reproduced the scores.
Language matrices summed to pooled NusaX counts; the shared untruncated subset
and its complement reconciled for every system. Both binary rules used identical
prediction and gold fingerprints within each run. The controlled SmSA replay
matched the earlier scores. Reported intervals are individual descriptive
95% paired connected-group intervals without multiplicity adjustment.

**Offline reproduction.** Job `ref-v0-replay-01` ran `replay` with GPUs hidden
and Hugging Face offline, exiting 0. The initial and replayed
`results/reference-v0-summary.txt` had identical SHA-256
`e86423f56b6450de8fb932943011c768cfeb8a6a74a0134ffaabe42fdb5b50c8`.
The [table renderer](../scripts/reference_tables.py) (Git blob
`c6786e1a2bb608020234a479b81c460476db8201`) regenerated the aggregate tables
byte for byte, SHA-256 `41351449aab16558a86a3e3b6bb1869794c884b01f2777112e1fa2a965dd0509`.
Gold, individual predictions, caches and job logs stayed on the server.

#### RQ3: rankings across sources and languages

Nuansa Base had the highest pooled macro-F1 in each source, protocol and
scoring rule. No pair reversed its pooled ordering between controlled and
official results within a source and rule. The uncertainty differs substantially:

| Population | Nuansa Base | mdhugol | Cardiff | Nuansa minus nearest competitor [95% interval] |
| --- | ---: | ---: | ---: | --- |
| SmSA controlled | 0.9249 | 0.8878 | 0.8505 | 0.0371 [0.0039, 0.0719] |
| SmSA official | 0.9236 | 0.8889 | 0.8504 | 0.0347 [0.0028, 0.0675] |
| NusaX controlled | 0.6260 | 0.5887 | 0.5373 | 0.0373 [−0.0358, 0.1173] |
| NusaX official | 0.7596 | 0.7123 | 0.6536 | 0.0473 [0.0293, 0.0656] |
| IndoLEM controlled, unrestricted | 0.6938 | 0.5784 | 0.6772 | 0.0166 [−0.0162, 0.0499] |
| IndoLEM official, unrestricted | 0.6782 | 0.5638 | 0.6699 | 0.0083 [−0.0235, 0.0408] |
| PRDECT-ID controlled, unrestricted | 0.9764 | 0.9367 | 0.9321 | 0.0397 [0.0341, 0.0456] |
| PRDECT-ID official, unrestricted | 0.9767 | 0.9375 | 0.9327 | 0.0392 [0.0336, 0.0448] |

On official NusaX, Nuansa led in 10 of 12 languages by point estimate.
Only Javanese, Ngaju and Sundanese had both of its pairwise intervals above
zero. mdhugol led both competitors in Indonesian and Buginese, with individual
intervals excluding zero. The other seven leads were indistinguishable from
noise against at least one competitor. Equal-language macro-F1 was 0.7592,
0.7050 and 0.6507 for Nuansa, mdhugol and Cardiff, respectively.

On controlled NusaX, the same three language means were 0.5915, 0.5589 and
0.5275. Nuansa led in four languages, mdhugol in six and Cardiff in two.
The point leader changed across protocols for `bjn`, `eng`, `mad`, `min`,
`nij` and `bbc`. All three controlled pooled gaps were indistinguishable
from sampling noise. Only 9,594 of 10,000 draws retained all gold classes,
versus all draws on official NusaX. There were 33 controlled groups, including
three positive, versus 399 official groups. Languages share source texts.
Treat these changes as descriptive. The overlapping populations and the shift
from 24% to 60.6% neutral prevent isolating a causal effect of overlap filtering.

#### Class contributions and shared errors

Neutral had the lowest pooled F1 for all three classifiers on both SmSA splits
and official NusaX. On official NusaX it was strictly lowest in 9, 8 and 10
languages for Nuansa, mdhugol and Cardiff. On controlled NusaX it was strictly
lowest in **zero** languages for every classifier. Positive had the lowest
pooled F1 there (0.3607, 0.3333 and 0.3721). The small positive support makes
these estimates sensitive to individual groups.

Neutral contributed 0.0251 of the 0.0371 Nuansa–mdhugol gap on controlled
SmSA and 0.0227 of 0.0347 on official SmSA. On official NusaX it contributed
only 0.0130 of 0.0473. The SmSA observation therefore explains less of the
official NusaX gap. All three systems missed 471 official NusaX rows, assigning
the same wrong label on 297. Gold labels among the 471 were 169 negative,
148 neutral and 154 positive. On controlled NusaX, 17 of 38 shared errors were
positive and seven were neutral. These are row counts, including translations.

#### Binary decisions and sensitivity

On unrestricted IndoLEM fold 0, the Nuansa–Cardiff gaps were within sampling
noise on both protocols. Official neutral output rates were 34.62%, 37.39%
and 28.78%. With polarity-only scoring, official macro-F1 was 0.8946, 0.7736
and 0.8132. The Nuansa–Cardiff gap rose to 0.0814 [0.0543, 0.1095].
All-three errors fell from 247 to 33. These are two decisions on identical
probabilities. Keep unrestricted scoring as the reference.

On official PRDECT-ID, polarity-only scores were 0.9870, 0.9616 and 0.9617.
The mdhugol–Cardiff ordering changed with the scoring rule, but their gaps
were within noise for both rules and protocols. Nuansa reports training on
the source. This full-corpus evaluation cannot establish unseen-domain transfer.

Nuansa retained the highest pooled point estimate on every common untruncated
subset. On official NusaX, truncation affected 257, 51 and 54 rows respectively;
the 4,543 shared untruncated rows scored 0.7667, 0.7141 and 0.6653. No paired
intervals were computed for these subsets.

**Decision:** retain this descriptive RQ3 comparison. Report the language
exceptions, exposure and class support alongside pooled rankings. Keep C1–C3
and independent annotation unchanged. No new inference is authorized.

### Layers A and B · Automatic replay · 2026-12-20

**Complete, exploratory (RQ3/RQ4).** The researcher ran
`uv run --offline --no-sync sentbench public-layers --run layers-v1`
in the server worktree `~/nlp-layers-v1` at `9a3f7a3c3cb238cdf8bb965d5544a0809bd3561f`.
The [replay](../src/sentbench/public_layers.py) used the [reference suite](../configs/benchmarks/reference-v0.yaml),
`frozen01`, and [marker rules v1](../configs/benchmarks/public-layers.yaml).
Python 3.13.13, NumPy 2.5.5, Polars 1.44.2, Unicode 15.1.0. No new inference
or human review. The researcher expected a Nuansa lead, lower scores on
challenging subsets and possible length-dependent rankings, with little
confidence in a Cardiff advantage on mixed wording. These expectations came
after replay and before discussing the subset scores.

**Checks.** The canonical JSON digest of `private/layers/layers-v1/auto/scores.json`
matched the printed `54d6e9fd878975799de1cb508173face3f0b7c4855b8e214a90cdc58fa323599`.
Across eight runs, all 12 Layer A reports matched the prior aggregate JSON
with expected coverage, zero failures and no change in pooled macro-F1.
For each marker, the two confusion matrices summed to the corresponding
Layer A matrix for every model, language and rule. The direct short/long
contrast omits intermediate lengths.

**Official PRDECT-ID, unrestricted macro-F1.** The full corpus includes
training exposure. Scores are point estimates. Rows overlap across contrasts.

| Subset | Rows | Nuansa Base | mdhugol | Cardiff |
| --- | ---: | ---: | ---: | ---: |
| Full corpus | 5,400 | 0.9767 | 0.9375 | 0.9327 |
| Short (≤4 tokens) | 708 | 0.9658 | 0.9562 | 0.8960 |
| Long (≥12 tokens) | 2,753 | 0.9799 | 0.9295 | 0.9404 |
| Indonesian and English anchors | 336 | 0.9846 | 0.9328 | 0.9609 |
| Without both anchors | 5,064 | 0.9758 | 0.9365 | 0.9300 |
| Contrast marker | 984 | 0.9360 | 0.8616 | 0.8603 |
| No contrast marker | 4,416 | 0.9815 | 0.9474 | 0.9407 |
| Slang marker | 1,597 | 0.9854 | 0.9502 | 0.9542 |
| Negation marker | 2,103 | 0.9780 | 0.9133 | 0.9246 |

**Changes in pairwise gaps.** The [group bootstrap](../src/sentbench/evaluation/slice_gaps.py)
used seed `20261215`, with all 10,000 draws valid for the following contrasts.
Intervals are individual descriptive 95% intervals for the change in the gap,
without multiplicity adjustment. They do not test either subset lead alone.

- The mdhugol minus Cardiff gap went from +0.0602 on short reviews to −0.0109
  on long reviews. Short minus long was +0.0711 [0.0498, 0.0935]. The change
  persisted under polarity-only scoring (+0.0478 [0.0261, 0.0697]) and on the
  overlapping controlled split (unrestricted +0.0692 [0.0467, 0.0920]).
- With both language anchors, Cardiff gained relative to mdhugol (+0.0347
  [0.0057, 0.0665] versus the complement). The polarity-only change was within
  noise (+0.0172 [−0.0073, 0.0442]). The marked subset had 256 positive reviews
  out of 336 versus 2,323 out of 5,064 elsewhere. Code-switching remains unverified.
- With contrast markers, Nuansa's gap widened against mdhugol by 0.0404
  [0.0159, 0.0649] and Cardiff by 0.0349 [0.0105, 0.0604]. Negative gold was
  more common (735/984 versus 2,086/4,416). The subsets cannot isolate wording.

**Other official sources.** Nuansa had the highest point score on SmSA slang
and negation markers. Both changes in its gaps against the other systems were
within noise for each marker. On Indonesian NusaX with negation markers,
mdhugol scored 0.8919, Cardiff 0.8463 and Nuansa 0.7996. On 182 IndoLEM rows
with a question mark, Nuansa predicted neutral 62.64% of the time. Its macro-F1
was 0.4836 unrestricted and 0.8503 polarity-only. The corresponding scores
without a question mark were 0.7189 and 0.9035. The original probabilities
were identical across rules. A punctuation marker alone cannot identify intent.

**Decision:** retain length and contrast as exploratory findings. Interpret
mixed wording cautiously. Keep the original binary rule, independent review
and C1–C3 unchanged. No inference or expansion follows from this analysis.

### Two-stage replay · 2026-12-20

**Verified, exploratory (RQ3/RQ4).** The staged tree
`717324a3c7416b43139a5286381a9375ce132d66` was identical locally and in
`~/nlp-questions-v1` on the server, then committed as `cf91ce0`.
The [two-stage workflow](../docs/stages/04-two-stage.md) used `questions-v1`,
the unchanged [v0 suite](../configs/benchmarks/reference-v0.yaml), the
[Layer B markers](../configs/benchmarks/public-layers.yaml), 10,000 bootstrap
draws and seed `20261215`. Python 3.13.13, NumPy 2.5.5, Polars 1.44.2.
CUDA hidden, Hub offline, no inference or independent judgments.

Ran `uv run --offline --no-sync sentbench two-stage --run questions-v1 --step prepare`,
then `--step score` twice. The private specification digest was
`882305ce138f1c8f23c8850a09ff4aac6ac0ebbdffad0aa7a9368d3068ae42f8`.
The aggregate JSON digest was
`8f146f0239e3945b7b665a4f14447752268c4141835a09d7d9b205d878fd9b91`.
The second replay reproduced both report files byte for byte.

Against the verified `layers-v1` digest above, all eight runs, 12 original
reports and 46 marker comparisons matched. For all 48 binary model/subset
cells, the correct and wrong forced decisions summed to the original neutral
count. The increase in the confusion matrix diagonal equalled the correct
forced count. On the official IndoLEM `?` subset the correct/wrong counts
were 92/22 for Nuansa Base, 95/23 for mdhugol and 80/24 for Cardiff. These
are agreements with the binary labels. They cannot establish author intent.

### Track A admission checks · 2026-12-20

**Passed.** Server `~/nlp-questions-v1` at `1b870cf`, job `track-a-smoke-v1`,
RTX 3060 GPU 0, Python 3.13.13, Torch 2.15.0, CUDA 13.2, Transformers 4.57.6,
Tokenizers 0.22.2. The [predeclared checks](../docs/stages/06-released-systems.md#a02-and-a06-admission-check--2026-12-20)
used `track_a_smoke` and `track_a_smoke_shuffled` with the Hub offline.
Each classifier in each pass returned 98 eligible predictions, exactly the two
expected input errors, zero missing rows and zero cache hits.

The [offline verifier](../src/sentbench/release0.py) passed with
`--track-a --shuffled`. Neither model changed any label. Maximum absolute
probability changes were 1.0133e-6 for Nuansa Large and 2.5630e-6 for
Indonesian RoBERTa, within 1e-5. Two and one inputs respectively were clipped.
The `torch_dtype` deprecation warning did not change the float32 setting.
No benchmark ranking follows from synthetic inputs. These passes are spent.

### Public Track A v1 · 2026-12-20

**Complete, exploratory RQ3/RQ4.** The researcher selected full public Track A
after the GPU checks. The [plan](track_a_v1.md) and
[runner](../src/sentbench/track_a.py) were frozen at
`19e2b39439a8c3cc85d0ed7b72733feddf1b44f1`. The server worktree
`~/nlp-questions-v1` used the admission environment above and RTX 3060 GPU 0.
The original patched checkout and `frozen01` stayed unchanged.

**Execution.** With `HF_HUB_OFFLINE=1`, used `uv run --offline --no-sync
python -m sentbench.track_a` with `prepare`, `run`, then `score`. Only `run`
had CUDA visible. All eight prepared populations matched `questions-v1`,
including marker membership. Job `public-track-a-v1` used float32, seed 42,
batch size 8 and length 128. A02 and A06 returned 37,790 successful predictions
with zero failures, missing rows or cache hits. The only observed warning
concerned `torch_dtype` deprecation. A01, A04 and A05 came from v0. A03 used
the per-ID mean of aligned A01 and A02 probabilities. No other model ran.
The allowance is spent.

**Verification.** Private `private/evaluation/track-a-v1/` digests:

| Record | Canonical JSON SHA-256 |
|---|---|
| `prepared/spec.json` | `62783b0c8909b97d8e363e14aa6e59bca48faa6d42a4c5e7a9cd21f6270be91a` |
| `completed/components.json` | `75489c1b6836cde5b1268d88eef495010236f3f743d69af881c8f1196a2b674e` |
| `scored/scores.json` | `26740366439535b19c383baf32d94b6e9e5fb63423351a251340ec32296ee45e` |

The [offline replay](../scripts/README.md#public-track-a-replay) at `c55ace1`
matched the first JSON and Markdown reports byte for byte. All 12 original
pooled comparisons retained the three reference scores, as did their NusaX
language scores and 276 model-by-marker-side scores. The
[table generator](../scripts/track_a_tables.py) checked all 15 pairs per
pooled comparison, coverage and IndoLEM neutral transitions. See the
[aggregate tables](track_a_v1_tables.md). Intervals below are individual
95% paired connected-group bootstrap intervals, 10,000 draws, seed `20261215`,
without multiplicity adjustment.

**Model choice.** A Nuansa system had the highest pooled point estimate
under every scoring condition. Under the reference rules, the ensemble led
SmSA, NusaX and PRDECT-ID on both protocols. Its lead over the runner-up was
within sampling noise in each case. Nuansa Large led the ensemble on
unrestricted IndoLEM: official +0.0245 [0.0066, 0.0424], controlled +0.0199
[0.0014, 0.0382]. Under polarity-only scoring, the official ensemble lead
was within noise (+0.0020 [−0.0108, 0.0153]). The apparent change in leader
does not establish that the ensemble is better under forced polarity.

**Question marks.** On the 182 official marked rows, forcing polarity raised
Nuansa Large macro-F1 by 0.1886 versus 0.1645 on the 829 unmarked rows.
RoBERTa went against the expected pattern: +0.0672 versus +0.1188.
Of the neutral outputs, 56/69 and 26/43 respectively agreed with the binary
label after forcing polarity. These are descriptive changes.

For the exploratory Nuansa Large minus RoBERTa comparison, the unrestricted
gap was +0.0075 with `?` versus +0.1193 without. In `markers` →
`ind:question_mark` → `comparisons`, the marked-minus-unmarked change was
−0.1118 [−0.2057, −0.0150]. The polarity-only change was within noise
(−0.0360 [−0.1173, 0.0482]). All draws were valid for both comparisons.
These intervals describe changes across subsets within a scoring rule.
They do not test the difference between rules.

**Limits.** On pooled NusaX, RoBERTa changed order against both Nuansa
components across protocols. The controlled differences were within noise,
with only three positive groups and 9,594 valid pooled draws. Official and
controlled examples overlap. Nuansa reports exposure to all four sources,
and RoBERTa reports SmSA fine-tuning. Keep the reference scoring rule,
independent review of intent and the Stage 5 primary comparison unchanged.

### Track B development pilots · planned 2026-12-20

The [pilot protocol](../docs/stages/07-controlled-adaptation.md#development-pilots--2026-12-20)
and [settings](../configs/benchmarks/track-b-pilots.toml) precede training.
Can B02 and B06 learn on the same controlled SmSA supervision within one
RTX 3060 each? Expect both to fit, reduce loss and reload consistently;
IndoBERT may have a first-epoch advantage, although multilingual transfer
and tokenizer differences could change the outcome. Seed 42, one epoch
each. Development only. No changes to C1–C3 or the four-source freeze.

### Track B development pilots · results 2026-12-20

**Both pilots passed.** The [pre-run expectations](#track-b-development-pilots--planned-2026-12-20),
[configuration](../configs/benchmarks/track-b-pilots.toml) and
[training code](../src/sentbench/training/encoders.py) were committed at
`c08206d65451542502b2b604ca25a52245fb234b`. Both attempts are spent.
The full search and final seeds remain pending.

**Validation before training.** Verified the supervision evidence against the
frozen approval. The isolated server worktree `~/nlp-track-b-v1` linked to the
existing `frozen01` directory. Both split fingerprints, ordered ID inventories,
eligibility and group separation passed. The locked server environment passed
234 tests with CUDA hidden, including accumulation against a full batch and
strict checkpoint reload. CPU preparation verified all pinned files and found
no missing or mismatched weights. The unused BERT pooler warning was expected.
The synthetic GPU job `track-b-smoke-v1` overfit all six examples per encoder
and reproduced every probability after reload. No synthetic weights carried
over to the pilots.

**Execution.** Job `track-b-pilots-v1`, RTX 3060 GPU 0, CUDA 13.2, Python
3.13.13, Torch 2.15.0, Transformers 4.57.6, Tokenizers 0.22.2, safetensors
0.8.0, Hub offline, `OMP_NUM_THREADS=2`. Followed the
[development protocol](../docs/stages/07-controlled-adaptation.md#development-pilots--2026-12-20)
in order. Each encoder saw the same 10,520 training examples once, with 329
optimizer steps and seed 42. No retries. Both scored all 1,252 development
examples (392 negative, 127 neutral, 733 positive) with zero failures.

| Controlled SmSA validation | Macro-F1 | Accuracy | Negative F1 | Neutral F1 | Positive F1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| B02 IndoBERT | 0.9030 | 0.9345 | 0.9183 | 0.8305 | 0.9603 |
| B06 ModernBERT | 0.7210 | 0.7907 | 0.7079 | 0.5872 | 0.8679 |

| Encoder | Training / validation tokens | First → last loss | Peak pre-clip norm | Fit seconds | Examples/s | Fit GPU-hours | Peak allocated / reserved MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B02 | 401,166 / 46,960 | 0.6678 → 0.1457 | 15.97 | 55.97 | 187.96 | 0.01555 | 2,523 / 2,702 |
| B06 | 747,694 / 87,395 | 0.9425 → 0.5032 | 104.35 | 112.19 | 93.77 | 0.03116 | 3,679 / 3,856 |

Token counts include special tokens and exclude padding. Neither tokenizer
clipped any training or validation example. Loss averages cover the first
and last 32 optimizer windows. Examples/s divides training rows by synchronized
fit seconds, excluding tokenization, validation and checkpoint I/O. Peak
PyTorch memory includes validation and reload. Each timing is a single
observation. At the measured fit times, six five-epoch runs per encoder would
use about 0.47 and 0.93 GPU-hours respectively (30 × fit seconds / 3,600).
The other five packages, evaluation overhead and failed trials still need a
budget before a grid decision.

**Interpretation.** Both losses fell. IndoBERT had higher development macro-F1
after one epoch. ModernBERT used more tokens on the same sentences. The two
packages differ in pretraining, tokenization and architecture; these pilots
cannot isolate the cause, measure seed variation or establish transfer. No
test split was scored. C1–C3 and the independent study remain unchanged.

**Verification.** The reloaded checkpoints had zero maximum probability
difference. Checkpoint hashes matched the saved files. [Model-free replay](../scripts/README.md#track-b-development-replay)
reproduced every validation metric. The frozen inputs and approval digests
still matched after training. Canonical SHA-256 values under the private
`training/track-b-pilots-v1` directory:

| Record | Digest |
| --- | --- |
| `prepared.json` | `31c808b27c6b5eb61e35151170a100229786af25c2feac2c1231c5d10d1b9eba` |
| Both reports keyed by model ID (`completed.json` → `sha256`) | `6614687143dd1c2f69872472233d1f537f87f0807a709c72b92c66640e038a94` |

### Track B search readiness · planned 2026-12-20

Scope: verify the five remaining packages and measure synthetic compute for
all seven, without starting a search trial. Use [the fixed search settings](../configs/benchmarks/track-b-search.toml)
and the [pilot supervision and optimizer settings](../configs/benchmarks/track-b-pilots.toml).
Expect all packages to fit on one RTX 3060 at microbatch eight with BF16.
Large embedding tables, incompatible special tokens or optimizer memory may
block a package. Check weight provenance, tokenizer bounds, training-only
lengths, synthetic overfitting, finite gradients, strict reload and a full
256-token update. Use random synthetic IDs and labels for timing, seed 42.
Exclude warmup, measure five windows of six updates, report median and range.
Estimate five epochs per rate including validation and reload; add 25%
planning headroom. These estimates do not authorize the grid.

### Track B search readiness · results 2026-12-20

**All seven packages passed. Zero search trials started.** The [readiness
plan](#track-b-search-readiness--planned-2026-12-20) and [search
protocol](../docs/stages/07-controlled-adaptation.md#seven-encoder-search-protocol--2026-12-20)
were committed at `cb37bce153aa54fd1c6222c287bd8ac30c0dda52`. The isolated
`~/nlp-search-v1` checkout used the pilot software versions. All 238 server
tests passed with CUDA hidden, including a tiny synthetic five-epoch run,
replay, incomplete-history rejection and tie handling.

**Provenance.** Job `track-b-search-weights-v1` checked the five additional
Stage 1 revision IDs, file sizes, Hub LFS SHA-256 values and Git blob IDs.
The [file inventory](../manifests/public/track-b-search-files.json) records
SHA-256 for every additional input. The [loader](../src/sentbench/training/encoders.py)
verified the local copies with Hub access disabled. B03 and B07 used
weights-only PyTorch loading. B04, B05 and B08 used safetensors. No remote
code ran. All seven tokenizers matched the expected first token, padding
and embedding bounds. No encoder keys were missing or mismatched. The BERT
pooler warning was expected. Only the declared pooler and masked-language
model head keys were discarded.

**Synthetic GPU checks.** `track-b-preflight-v1-g0` checked B03, B04, B05,
B02 on GPU 0; `track-b-preflight-v1-g1` checked B07, B08, B06 on GPU 1.
Both used the RTX 3060, seed 42, `OMP_NUM_THREADS=2`, and BF16 training.
Every package learned all six invented examples, reduced loss and passed
the 256-token stress update. Maximum absolute probability change after both
reload checks was zero for every model. No training text or gold label
entered a forward or backward pass. Tokenization of the 10,520 training
rows supplied lengths only; none were clipped. B02 and B06 tokenization
fingerprints matched the pilots. Rechecking the controlled splits and
authorization digests after the jobs reproduced the original freeze.

| ID | Encoder | Training tokens | Peak reserved GiB | ms/update, median [min, max] | Projected GPU-hours for three rates |
| --- | --- | ---: | ---: | ---: | ---: |
| B02 | IndoBERT | 401,166 | 2.61 | 175.0 [170.8, 177.5] | 0.271 |
| B03 | IndoBERTweet | 407,149 | 2.37 | 172.9 [169.3, 175.1] | 0.271 |
| B04 | NusaBERT | 437,138 | 2.37 | 180.3 [172.0, 185.0] | 0.282 |
| B05 | XLM-R | 483,812 | 5.52 | 259.8 [257.3, 263.1] | 0.404 |
| B06 | ModernBERT | 747,694 | 3.46 | 323.5 [320.0, 327.8] | 0.531 |
| B07 | mmBERT | 446,064 | 6.10 | 335.5 [333.4, 373.6] | 0.578 |
| B08 | SEA-LION ModernBERT | 460,459 | 6.25 | 329.3 [328.4, 335.7] | 0.569 |

**Budget for the 21 search trials only.** The [estimator](../src/sentbench/training/preflight.py)
uses 192 synthetic sequences per encoder, sampling training lengths with
replacement. It excludes the first six updates, then times five synchronized
windows of six updates. Each projection includes setup, 329 updates per
epoch, five epochs and two validation passes plus checkpoint reload per
epoch, assuming every checkpoint improves. The summed median projection is
**2.91 GPU-hours**. Using the shortest and longest windows gives 2.87–2.99
GPU-hours. This range describes timing variation on the synthetic batches;
it is not a confidence interval. Projected fit time per epoch was 57.57 s
for B02 and 106.42 s for B06, versus 55.97 and 112.19 s in the pilots.

The suggested queues project 1.48 and 1.43 hours on continuously available
GPUs. Allow **3.8 GPU-hours** in total, rounding the high projection plus
25% up to the next tenth. Plan for about 15.52 GiB of retained checkpoint
files plus private reports and temporary storage. Process startup,
contention, actual batch lengths and filesystem costs can change elapsed
time. Failed attempts count toward the allowance; no retries are included.
The final-seed runs and test inference require separate approval.

[Offline budget replay](../scripts/README.md#track-b-search-readiness)
verified the two job logs against all seven private check digests. The
search and final-seed allowances remain unapproved.

| Canonical record | SHA-256 |
| --- | --- |
| Search settings, pins and environment lock | `89e97c6a4ba963d8e8a406bb594284058ffe87b813036d082933c20fc2cfa88f` |
| Seven readiness records | `47f88d2bdd1e32edd013f9003f907707678d1abfc15bb0f4da3c716aa94f6b7f` |
| Budget and suggested queues | `ea0130bef78c4377226d241cbac161781006acc686e79318d407cfdd8d453ee6` |

### Track B learning-rate search · authorized 2026-12-20

The researcher approved the [verified budget](#track-b-search-readiness--results-2026-12-20)
of 3.8 total GPU-hours for the 21 development trials only. No final seeds,
test inference or retries. Use the two suggested queues at the verified
revision `cb37bce` in `~/nlp-search-v1`. The [dispatcher](../scripts/track_b_dispatch.py)
sets a shared deadline of 6,830 seconds from simultaneous dispatch, leaving
ten seconds per GPU for shutdown. It includes process startup, training,
validation and replay. Halt new dispatch on failure.

Follow the [locked selection protocol](../docs/stages/07-controlled-adaptation.md#seven-encoder-search-protocol--2026-12-20).
Seed 42, five epochs per rate. Expect the preferred rate or epoch to vary
across packages because the tokenizers and pretrained weights differ.
The shared optimizer schedule might instead favor one setting consistently.
Use development scores only to select settings. Retain all 105 evaluations
and inspect no test outcomes. The registered hypotheses remain unchanged.

### Track B learning-rate search · results 2026-12-20

**Complete.** [All 105 validation scores](track_b_search_v1.md) passed
[offline verification](../scripts/README.md#track-b-search-verification).
The [authorized search](#track-b-learning-rate-search--authorized-2026-12-20)
ran in `~/nlp-search-v1` at `cb37bce` using dispatcher `3be6856` and job
`track-b-search-v1`. Both RTX 3060 GPUs used the readiness environment,
Hub offline, seed 42. GPU 0 completed 11 trials and GPU 1 completed 10.
Together they used 2.9791 of 3.8 GPU-hours in 89.69 minutes, including
startup and per-trial verification. No failures, interruptions or retries.
The three B02 runs reported the expected unused pooler weights.

Each trial completed 1,645 optimizer updates across five epochs. All
evaluations scored 1,252 validation examples without exclusions or failures.
All 72 new-best checkpoint reloads reproduced probabilities exactly.
With CUDA hidden, `python -m sentbench.training.search select` reproduced
metrics from saved probabilities. The [audit](../scripts/track_b_audit.py)
at `819dbf9` independently rebuilt all confusion matrices and macro-F1 scores,
checked all 21 retained checkpoint hashes, and confirmed the seven choices.
The aggregate table records the selection and trial report digests.

Six encoders selected 5e-5. XLM-R selected 2e-5. Selected epochs ranged
from two to five. IndoBERTweet had the highest selected validation score
(0.9344). These scores reflect selection on one seed. They cannot establish
seed stability, test rankings or independent generalization. Preserve the
five-epoch scheduler horizon for any later final runs. No final seeds or
test inference were run. The original freeze and C1–C3 remain unchanged.

### Track B final seeds · planned 2026-12-20

How stable are the selected settings across fresh seeds? Expect small
development gaps among the leading encoders to change order across seeds:
head initialization, dropout and training order all vary. Consistent
differences in pretraining or tokenization could instead preserve the
ordering. Describe each seed, mean and sample SD. Treat differences smaller
than measured seed variation as noise. Preserve C1–C3 and the four-source
freeze. No test inference or additional tuning.

Follow the [fixed endpoint protocol](../docs/stages/07-controlled-adaptation.md#final-seeds--2026-12-20)
and [pinned settings](../configs/benchmarks/track-b-final.toml). Exactly
seven encoders × seeds 13, 37 and 71; 72 total training epochs. The
search timings project 2.06 GPU-hours. The proposed separate ceiling is
2.8 GPU-hours. The prior search allowance is spent.

**Approved 2026-12-20.** The researcher authorized 2.8 GPU-hours for the
21 final runs and validation replay only. No retries or test inference.
Revision `9946c53494a458038ccc0705ccb84fb3bb44ab44` passed all 242 server
tests. The prepared record in `~/nlp-final-v1` has canonical SHA-256
`0e3f8549e69ffa7b25774360cfad36ae2f61a03a29764a26f9509a079ff37882`.
Job `track-b-final-v1` uses two queues with a shared 5,030-second deadline.

### Track B final seeds · results 2026-12-20

**All 21 fixed-endpoint runs completed.** The [authorized matrix](#track-b-final-seeds--planned-2026-12-20)
ran as `track-b-final-v1` at `9946c53` in `~/nlp-final-v1`. The two RTX 3060s
used the locked search environment with the Hub offline. GPU 0 completed
11 runs and GPU 1 completed 10. The [aggregate results](track_b_final_v1.md)
record 1.7771 of 2.8 approved GPU-hours and 54.15 minutes elapsed. No
failures, retries, test inference or further tuning. The allowance is spent.

The [runner](../src/sentbench/training/final.py) initialized a new head and
loaded the original pinned weights for each seed. Each run followed the
selected endpoint on the full 1,645-step schedule, including 165 warmup
updates. Training loss fell from the first to last 32 updates in all runs.
Peak reserved PyTorch memory reached 7.02 GiB. B02 emitted the expected
unused pooler warning. B06–B08 reported the Triton 3.9 default of enabled
floating-point fusion and a planned default change in 3.10. Keep the
locked environment for reproduction.

**Verification.** The 21 distinct checkpoints reloaded with zero change in
validation probabilities. Each run scored all 1,252 validation rows with
zero exclusions or failures. [Offline replay](../scripts/README.md#track-b-final-seeds)
matched the saved summary and verified the frozen supervision, selected
settings, seed, step counts, tokenization, checkpoint hashes and per-run
probability fingerprints. The [independent audit](../scripts/track_b_final_audit.py)
rebuilt confusion matrices, macro-F1 and the summaries from saved outputs.

**Interpretation.** As anticipated, the highest validation score changed
hands: IndoBERTweet for seed 13, NusaBERT for 37 and XLM-R for 71.
IndoBERTweet minus XLM-R averaged +0.0004 macro-F1 with a paired seed SD
of 0.0084. Treat the gap as noise. Only three seeds were measured, and this
validation split was used for tuning. Keep all checkpoints for the separate
evaluation. No independent generalization claim or change to C1–C3 follows.

### Track B public readiness · protocol 2026-12-20

Before any public inference, test whether a train-only lexical model improves
on the training prior on controlled SmSA validation. Repeated polarity terms
could favor the lexical model; sparsity and context-dependent labels could
limit its advantage. Use `frozen01`, the [public settings](../configs/benchmarks/track-b-public.toml)
and the committed `training.public_check` revision recorded by `fit`.
Fit B00 and B01 once using the 10,520 training examples. B00 returns training
class frequencies. B01 concatenates separate L2-normalized word (1–2) and
within-word character (3–5) TF-IDF features, lowercased, minimum DF two,
sublinear TF, smoothed IDF. Use unweighted multinomial logistic regression
with L2, LBFGS, seed 42, C in 0.1, 1, 10. Maximize validation macro-F1
on 1,252 examples; exact ties favor smaller C. Preserve the fitted weights.

Check all final seeds (13, 37, 71) against the saved validation probabilities,
decisions and metrics. Require identical decisions and absolute error ≤1e-6.
Time strict loading, full FP32 validation at batch eight and 32 warmed batches
of synthetic 256-token inputs per checkpoint. Balance two queues using the
slower per-row profile plus loading time. Add 25% to the longer queue and
ten seconds per device for shutdown; round up to tenths of a GPU-hour.
The estimate excludes CPU baseline work and offline scoring. No test
inference, model reselection or changes to C1–C3.

### Track B public readiness · results 2026-12-20

**Ready for a budget decision.** No public Track B predictions, scores or
execution reservation. Follow the [frozen protocol](track_b_public_v1.md)
and [operator instructions](../scripts/README.md#track-b-public-evaluation).
The server worktree `~/nlp-public-b-v1` is detached at
`31b2722fa46b50acc66ef61a9c2d560a34620ab2`. Preserve that revision for
the prepared comparison. The earlier training allowances are closed.

**Baselines.** Under the [readiness protocol](#track-b-public-readiness--protocol-2026-12-20),
`python -m sentbench.training.public_check fit` ran at `3997d2f` with CUDA
hidden. The isolated environment added the [four pinned dependencies](../scripts/track-b-classical.txt)
to the frozen HF environment, keeping the root lock unchanged. The 84,501
features came from training alone. All three fits converged. Selection
used unrounded validation macro-F1. B01 improved over the class prior as
expected. The best C was at the grid boundary; retain it without extending
the search. Reloading the numeric state reproduced both probability
matrices exactly. Fitting, selection and reload took 8.01 seconds on CPU.

| Model | C | LBFGS iterations | SmSA validation macro-F1 |
| --- | ---: | ---: | ---: |
| B00 majority | — | — | 0.2462 |
| B01 TF-IDF | 0.1 | 28 | 0.7268 |
| B01 TF-IDF | 1 | 62 | 0.8371 |
| B01 TF-IDF | **10** | 66 | **0.8477** |

**Encoders.** At `3997d2f` job `track-b-public-check-v1` ran
`python -m sentbench.training.public_check validate` on RTX 3060 GPU 0,
Hub offline, two OpenMP threads. The 21 distinct checkpoints matched
the final reports. Across 26,292 validation predictions the maximum
absolute probability change was zero. All decisions and metrics matched.
Peak reserved PyTorch memory in the validation and synthetic profiles
was 1.27 GiB.

**Preparation.** At `31b2722` all 247 server tests passed. Synthetic tests
exercised both queues, replay, missing or changed records, budget checks
and the paired bootstrap against direct group resampling. With CUDA hidden,
the updated scorer also reproduced the prior Track A aggregate digest
`26740366439535b19c383baf32d94b6e9e5fb63423351a251340ec32296ee45e`
and identical Markdown from saved predictions. `sentbench.track_b prepare`
matched all eight `questions-v1` populations and their scoring and marker
fingerprints. All 7,184 controlled inputs matched official source, ID and
text. Score all 434,585 entries using 269,353 physical predictions, of
which 245,931 require a GPU. No independent interpretation or test results
enter preparation.

**Cost projection.** The [audit](../scripts/track_b_public_audit.py)
independently reproduced the unspent matrix and estimates. Using validation
timings gives 0.2419 GPU-hours (437.87 and 433.06 seconds per queue).
Using the slower of validation and synthetic full-length rates per fit
gives 0.6306 GPU-hours (1,114.75 and 1,155.40 seconds). Recommend **0.9
aggregate GPU-hours** for both GPUs, with a shared 1,610-second deadline
before shutdown. Actual token lengths, startup, competing resources and
output writes may change elapsed time. No allowance has been spent on
public inference.

| Private record | Canonical SHA-256 |
| --- | --- |
| `checks/completed.json` | `8e7a79e64cbd94ac3f9b931baecc7c6f9b391d46f9a68c9fb41e6ebcda094611` |
| `prepared/spec.json` | `5f01b5bbc729758de24dd230ccf78a1c60fbdd9f02b5f5c8b2b5bda92c7b2dca` |

### Track B public evaluation · authorization 2026-12-20

The researcher approved **0.9 aggregate GPU-hours** for one execution
of [the prepared comparison](#track-b-public-readiness--results-2026-12-20),
followed by offline scoring, verification and aggregate reporting. Use
`track-b-public-v1` at `31b2722` in `~/nlp-public-b-v1` with specification
`5f01b5bbc729758de24dd230ccf78a1c60fbdd9f02b5f5c8b2b5bda92c7b2dca`.
Both RTX 3060s share a 1,610-second deadline. No retries. Preserve the
[frozen analysis](track_b_public_v1.md), including all seeds and both scoring
rules. No changes to supervision, independent evaluation or C1–C3.

### Track B public evaluation · results 2026-12-20

**Complete.** [Aggregate tables](track_b_public_v1_tables.md) ·
[Frozen protocol](track_b_public_v1.md) · [Offline verification](../scripts/README.md#track-b-public-evaluation).
The strongest observed change in model choice came from the treatment of
neutral predictions on IndoLEM. The same saved probabilities favored
NusaBERT under the primary rule and IndoBERTweet under forced polarity.
These public comparisons are exploratory. The Track A results were known
when this protocol was written.

**Execution and cost.** Job `track-b-public-v1` used the authorized
specification at `31b2722fa46b50acc66ef61a9c2d560a34620ab2` in the
isolated server checkout `~/nlp-public-b-v1`. After the prepared audit,
the remote helper launched `uv run --offline --no-sync python -m
sentbench.track_b run --approved-spec 5f01b5bbc729758de24dd230ccf78a1c60fbdd9f02b5f5c8b2b5bda92c7b2dca
--hours 0.9` there with the Hub offline, CUDA hidden in the parent,
one OpenBLAS thread and two OpenMP threads. The CPU baselines ran first.
GPU 0 ran ten checkpoints and GPU 1 ran eleven. Both used FP32, batch
eight, length 256 and the original tokenizers. Seeds were 13, 37 and 71.
No refitting or retries. **The one-run allowance is closed.**

The two RTX 3060 workers finished after 415.21 and 410.03 seconds from
the common start. The sum was **0.2292 of 0.9 GPU-hours**, close to the
0.2419 validation projection. The 6.92 minutes of GPU elapsed time include
worker startup and writing outputs. CPU baselines and offline statistics
are separate. The log showed three expected unused BERT pooler notices
during initialization and two Triton 3.9 fusion default warnings. Strict
restoration of the hashed final checkpoints passed. Preserve this environment.

**Verification.** Inference and `track-b-public-replay-v1` both exited 0.
All 92 model–source files passed ID, fingerprint, probability, argmax,
token count and truncation checks. All 269,353 requested predictions
succeeded, with zero missing or failed. The 23 fits covered all eight
populations (184 combinations). Exact input reuse yielded 434,585 scored
entries under the primary rules. Controlled rows retain their own labels
and connected groups. The protocols overlap.

With CUDA hidden, `score` followed by `verify` reproduced the private JSON
and Markdown byte for byte. The [independent audit](../scripts/track_b_public_audit.py)
recomputed pooled confusion matrices, macro-F1 and seed summaries from
saved predictions for all primary and polarity-only panels. Each NusaX
confusion matrix equaled the sum across languages. The
[table script](../scripts/track_b_public_tables.py) reconciled paired
differences and neutral transitions. Separate exports reproduced the
Track A and Track B tables byte for byte. Only aggregates leave the server.

| Private record | Canonical SHA-256 |
| --- | --- |
| `completed/summary.json` | `c2aa75073a8984020cf8cd2ee999ee22ee61db875cf226068c0916f348f2fb65` |
| `scored/scores.json` | `612d613daa8b011b2bf32a0beb336de6d0e72981d1b8075665d8a78933cb51de` |

#### Model choice across sources

The highest mean changed across sources as expected. The same encoder
led both protocols within each source. Scores are mean macro-F1 across
three seeds; TF-IDF has a single fit. Each row uses the source's primary rule.

| Source | Highest observed mean | Official | Controlled | TF-IDF official | TF-IDF controlled |
| --- | --- | ---: | ---: | ---: | ---: |
| SmSA | IndoBERTweet | 0.9120 | 0.9116 | 0.7429 | 0.7457 |
| NusaX pooled | XLM-R | 0.7372 | 0.6584 | 0.6953 | 0.5336 |
| IndoLEM fold 0 | NusaBERT | 0.6089 | 0.6206 | 0.5858 | 0.5939 |
| PRDECT-ID full corpus | NusaBERT | 0.9482 | 0.9478 | 0.8315 | 0.8308 |

On official SmSA, NusaX, IndoLEM and PRDECT-ID, the same three encoders
occupied the top three by mean: IndoBERTweet, NusaBERT and XLM-R.
Controlled NusaX replaced NusaBERT with SEA-LION. Four of 21 pairwise
orders reversed on NusaX after filtering; none reversed elsewhere.
ModernBERT ranked seventh by mean in every population and trailed TF-IDF
on all eight. TF-IDF nearly matched IndoBERTweet on official IndoLEM
(0.5858 versus 0.5859). The public results give no basis for selecting
one package across all tasks.

The [leading gaps](track_b_public_v1_tables.md#observed-first-and-second-encoders)
on SmSA and PRDECT-ID are noise under the frozen rules. XLM-R ranked
first on NusaX in every seed, but its official lead over NusaBERT
(+0.0190) was smaller than the paired seed SD (0.0205), despite a
positive group interval. Treat this lead as noise too. All intervals
use paired connected-group resampling with seed `20261215`, conditional
on the observed fits, without adjustment for selection or multiple tests.

#### Binary rules and question form

On official IndoLEM, the [IndoBERTweet minus NusaBERT gap](track_b_public_v1_tables.md#exploratory-binary-gaps-indobertweet-minus-nusabert)
was −0.0231 (95% interval −0.0440 to −0.0027; paired seed SD 0.0026)
under unrestricted scoring and +0.0501 (+0.0316 to +0.0693; SD 0.0389)
under polarity-only scoring. The sign flipped for each seed under both
protocols. This pair was selected after observing the ranks. The intervals
estimate the gap within each rule; they do not test the change between rules.

IndoBERTweet returned neutral more often (36.56% versus 31.06%). When
forced to choose between negative and positive, it recovered 837 decisions
and missed 272 across the three fits. NusaBERT recovered 639 and missed
303. This explains why their macro-F1 values moved from 0.5859 and
0.6089 to 0.7811 and 0.7310, respectively. Keep unrestricted scoring
primary. PRDECT-ID showed no comparable reversal.

The [surface cues](track_b_public_v1_tables.md#indonesian-surface-cues)
partly matched the expectation. Averaging seven encoders on official
IndoLEM, inputs with `?` drew 47.72% neutral versus 31.19% without.
Their macro-F1 was 0.4255 versus 0.5822. Forced polarity narrowed the
gap (0.6273 versus 0.7076). The IndoBERTweet minus NusaBERT gap was
0.0719 lower with `?` under unrestricted scoring; under forced polarity
the difference of −0.0039 was noise. The gold mix also differed: 56.04%
negative with `?` versus 73.70% without. Indonesian question words
showed the opposite neutral pattern (27.78% versus 34.52%), as did
question marks on official PRDECT-ID (3.09% versus 6.09%).
These associations cannot identify intent or isolate a punctuation effect.
No NusaX language met both display thresholds for the question-mark split.

The exploratory contrast markers also varied by source. Official IndoLEM
macro-F1 was higher with these markers (0.6561 versus 0.5284), while
PRDECT-ID showed lower scores (0.8449 versus 0.8991). On PRDECT-ID the
short–long difference persisted among rows untruncated for every model
(0.8588 versus 0.9065). Class composition and topic remain alternatives.
The [display limits](../scripts/README.md#track-b-public-tables) apply only
to the export. Small diagnostic cells remain private.

#### RQ3 and limits

The three planned [NusaX comparisons](track_b_public_v1_tables.md#nusax-contrasts-gap-95-interval--paired-seed-sd)
gave mixed evidence. On official pooled NusaX, NusaBERT exceeded IndoBERT
by 0.0634, mmBERT trailed XLM-R by 0.0423, and SEA-LION trailed
IndoBERTweet by 0.0547 (paired SD 0.0515). NusaBERT's gap over IndoBERT
was +0.1844 in Buginese and −0.0040 in Indonesian, the latter consistent
with noise. XLM-R also had the highest equal-language mean (0.7324).
The controlled comparison retained 33 groups including three positive
groups. Only 9,594 of 10,000 draws supported macro-F1, and all three pooled
contrast intervals covered zero. Filtering changes the mix of linked
content. Shared translations cannot establish performance on natural
code mixing or attribute differences to pretraining alone.

**Decision.** Retain all fits, both rules and the separate Track A
report. No further tuning on these public results. C1 still requires
independently sampled three-class comments; C2 and C3 require matched,
speaker-validated families. All three remain untested. Any confirmatory
claim about the observed reversal or question intent needs a fresh
authorized holdout, a prespecified comparison and independent judgments.

## P05f · Joint sampling design screen · 2026-12-22

The [pre-run plan](f3_plan.md) has Git blob
`ee30faa2794f12d0b18348c0a1158d6ac1aaf69a`. It records the predictions,
alternatives, design grid, precision screens, workload assumptions, seeds
and input revisions. The guide trial contributes timing and effort inputs
only. No participant budget or annotation inventory has been approved.

**Workload check.** The trial-paced estimates for the three options are
36.9, 252.1 and 530.7 person-hours. The [hours by role](../docs/stages/05-f3-design.md#hours-to-confirm)
include an independent writer. Each mean in both workload scenarios was
within 0.1 person-hour of its analytical expectation, computed by replacing
the two binomial counts with `2T × evidence_fraction` and
`T × adjudication_fraction` for `T` submissions. The overhead assumptions
still need field validation.

**Joint screen.** All 12 cells completed with NumPy 2.5.5. The
[bootstrap report](../docs/stages/05-f3-precision.html) covers 100 studies
per cell with 10,000 group draws per study. The 600-text pilot had
10%, 20% and 17% power in the reference effect scenario. The 5,600-text
design had 97%, 94% and 94%, respectively. As predicted, C1 was sensitive
to linked groups and losses. In the adverse scenario its power fell to 32%
and only 1% achieved support with the target precision. The larger design
raised adverse C1 power to 85% but produced six family-wise false rejections
in 100 adverse null studies. The 95% Wilson interval of 2.8% to 12.5%
includes the 5% target. No option cleared every screen. Aggregate digest
`bda617bd280e05f2901927cdbad71a18e9502cfe292a862fa07ad67968fec642`
from `assess-capacity`. No draw or protocol change.

## P05g · Lower-cost reference candidate · 2026-12-22

**Exploratory follow-up after P05f, before this run.** Can a smaller
candidate approach 80% power under the reference assumptions? Use the
5,600-text design's mean half-widths in `reference_effect` to size a
single follow-up. With standard normal quantiles `z`, take the target
half-width `h = z(.975) × effect / (z(1 − .05/6) + z(.80))`. This uses
the strict first Holm cutoff for planning. Scale the current per-domain
or scenario count by `(mean_half_width / h)²`. Round natural submissions
up to the next multiple of 50 per domain. Take the larger C2/C3 scenario
count and round up to tens. Keep one control per scenario. These operations
yield 550 per domain, 240 attempts and 240 controls, or 4,430 submissions.

Expect this option to meet the reference precision targets while remaining
vulnerable to C1 under adverse assumptions. Discreteness, attrition or
departures from square-root scaling could make it inadequate even under
reference assumptions. Use the [follow-up config](../configs/simulations/stage5-f3-minimum.yaml)
at Git blob `bfa06bd46cbf81b9cc3c4e100e49edf1864f521a`, generator seed
`20261227`, four single-threaded CPU workers and a 15-minute limit.
Keep P05f's four scenarios, middle support floors, bootstrap,
replicate count, effort model and thresholds. No automatic selection or
further tuning from this screen.

**Result.** All four cells completed with NumPy 2.5.5. The
[follow-up tables](../docs/stages/05-f3-minimum.html) show 88%, 86% and
87% reference power, consistent with the prediction. All three comparisons
met the proposed precision limits in every reference effect study. Power
under adverse assumptions was 29%, 83% and 73%. The loss of C3 power
adds a second concern alongside C1. Seven of 100 adverse null studies had
at least one false rejection. The Wilson interval was 3.4% to 13.7%.
The trial-paced mean was 201.0 person-hours. The heavier mean was 588.5.
Aggregate digest `9958fa22b4b624f2823bff56e945ff5f45ca40e0ab4ecb25bdd19357c7a90b52`.

Use the [5,600-text option for conditional budgeting](../docs/stages/05-f3-design.md).
Neither screen establishes a statistical minimum. No automatic selection,
source approval, F3 freeze or human assignment followed. Reproduce both
with the [same calculator](../scripts/README.md#reproduce-the-f3-design-screen)
and report generator `791867defa63606fa192e22090ac6b8cd2bdab79`.

## Before the run

```text
Date, run ID, stage, and owner:
Research question and hypothesis:
Confirmatory or exploratory:
Prediction, reasoning, and competing explanation:
Evidence that would contradict the prediction:
Metric, comparison unit, and practical effect size:
Protocol, code, configuration, and manifest revisions:
Seeds, command, environment, and compute budget:
```

## After the run

```text
Completion status, coverage, failures, and deviations:
Artifact references and reproduction command:
Metrics, uncertainty, and measured noise:
Comparison with the prediction:
Interpretation and remaining confounders:
Decision and next discriminating experiment:
```
