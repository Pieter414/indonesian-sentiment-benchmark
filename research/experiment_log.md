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
