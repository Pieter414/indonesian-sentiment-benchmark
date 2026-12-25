# Stage 5 coordinator workflow

[Freeze sequence](05-independent-benchmark.md#freeze-sequence) · [Permissions](05-source-eligibility.md) · [Capacity](../../scripts/README.md#assess-staffing-and-precision-together)

**Fieldwork commands: synthetic verification only.** [F2 closed for Indonesian](../../research/decisions.md#2026-12-22--d21--indonesian-guide-approval). F3–F5 remain open. The commands prepare evidence for a coordinator. They cannot grant permission, establish reviewer independence, decide whether masking preserves meaning, or approve a freeze. Keep the [guide trial](../../scripts/README.md#stage-5-guide-trial-analysis) and writing rehearsal separate.

## Rehearse without private material

```bash
uv run --locked --offline pytest -q tests/test_extensions.py tests/test_fieldwork.py tests/test_diagnostic_review.py tests/test_capacity.py
uv run --locked --offline sentbench stage5-schemas
```

The tests create disposable synthetic runs. The second command prints a JSON schema for each input file stem. See the complete examples for [natural comments](../../tests/test_fieldwork.py) and [diagnostics](../../tests/test_diagnostic_review.py). Exclude all fixture wording and related scenarios from the benchmark.

## Private runs

After authorization, use the [remote workflow](../../scripts/README.md#remote-handoff) for real preparation. Use a restricted `private/stage5/RUN/` directory per collection and revision, with opaque codes and regular files. Disable syncing and keep original exports, evidence and responses private. Record the responsible role, decision, date, code revision, limits and predecessor at each freeze. Keep the identity key separate. Follow the approved access, withdrawal and deletion procedure for every copy, including downloads and drafts.

```bash
uv run --locked --offline sentbench stage5 --run RUN --collection natural --step register
```

Replace `RUN`, collection and step as appropriate. Every step rechecks its prerequisites. Once written, its outputs must reproduce on replay. Stop on drift, expired permission, or a late withdrawal. Preserve the old record subject to deletion obligations and follow the [amendment procedure](05-independent-benchmark.md#freeze-sequence). Never replace an example after seeing judgments.

## Natural comments

1. **`register`** reads `register.json` before opening texts. For each revision, document the [six eligibility checks](05-natural-acquisition.md#screen-a-corpus-revision), reviewer, dates, evidence references and restrictions. Only current `eligible` records can proceed. Review and retention deadlines are exclusive. Record collection permission before acquisition; complete the eligible-frame review before running this workflow. A metadata license alone is insufficient.
2. Prepare `exports.json` (source code → ordered comments) and `preparation.json`. Use stable opaque `id` values for repeated exports and shared, namespaced `links` for origins, threads and derivatives. Record every applicable `domains` code; precedence is `delivery`, `buyer`, `app`, `product`, `social`. Supply explicit language tags including mixed varieties. Keep ratings, previous labels and model outputs out. Source `input_sha256` uses [`artifacts.digest`](../../src/sentbench/artifacts.py) on the ordered list of `Comment.model_dump()` records, including defaults. Conflicting copies stop processing.
3. **Review privacy before screening.** In `preparation.json`, record the policy revision, holdout IDs, reference inventories and a privacy decision per unique ID. Use `digest(original_text)` and zero-based, half-open Unicode character spans in increasing order. [`redact`](../../src/sentbench/sampling.py) replaces only those spans. Review the resulting wording and enter `digest(masked_text)` as `approved_text_sha256` for safe items. The contact check catches some handles, long numbers and URLs. A human must check names, addresses, sensitive details, context and remaining risks. Exclude unsafe or meaning-altering cases. Only the approved wording reaches reviewers.
4. **`frame`** applies the [overlap review](#overlap-review). Inspect `frame/audit.json` for the fingerprint, connected groups, removals, duplicate exports and counts. Whole holdout groups stay outside the sample.
5. **`draw`** requires `design.json`: the F2 and F3 decision references, reviewer assignment, support floors, frame fingerprint, NumPy version, seed and `submit` and `reserve` limits for all five domains. PCG64 permutes sorted IDs within each domain in the fixed order above. `draw/selection.json` records the original draw and ordered reserves.
6. **`packets`** reads `withdrawn.json` (opaque ID → [pre-inventory reason](05-independent-benchmark.md#exclusion-record), or `{}`). It removes affected groups across domains and fills each vacancy from the same domain in order. Inspect `replacement/selection.json` for skipped IDs, ranks and shortfalls. A shortfall stops packet creation. Then follow [sentiment review](#sentiment-review).

## Overlap review

In `preparation.json` or `drafts.json`, specify `verification`, `references` and `decisions`. Supply nonempty `guide`, `discussion`, `trial`, `feasibility` and `diagnostic` inventories, including excluded rehearsals. Add other applicable prohibited inventories, including the other collection when available. Repeat the cross-collection check before F5. Missing comparisons leave independence pending. Use globally distinct row IDs and the same opaque linkage keys across inventories.

- **Synthetic tests:** set `verification` to `"synthetic"` and supply invented `smsa`, `nusax`, `prdect_id` and `indolem` references too. This mode cannot substantiate independence.
- **Authorized preparation:** set `verification` to the privately recorded `official`, `controlled` and `track_b` digests of the parsed JSON manifests from the verified `frozen01` run. Do not supply the four sources manually. The [reader](../../src/sentbench/datasets/screening.py) verifies the manifests against those digests and checks audit metadata, all official partitions and controlled SmSA membership. Reference entries use opaque example, group, thread and pair keys. No reference files are written.

Start `screen` with empty `decisions`. Inspect `screen/audit.json` privately. Matching uses the [Stage 4 rules](04-public-datasets.md#audit-related-examples) on original and masked text. `original-ID` identifies the unmasked counterpart. Enter `accept` for a shared origin and `reject` for a false match under the snapshot-specific pair key. Save reasons and reviewer codes privately. Run `frame` with the decisions. Unresolved pairs quarantine both components. A missing known link or undetected paraphrase can still compromise independence.

## Sentiment review

1. `packets` builds two independently ordered packets, separating related texts and replacing IDs with reviewer-specific codes. Require two qualified reviewers, a distinct adjudicator and language coverage. Verify the guide hash and `packets/inventory.json`. Complete F4 and record `approval.json` before distribution. Share only the assigned packet and the approved guide and form.
2. Open the [Indonesian form](05-review-id.html) offline. Disable browser translation, online spelling tools and synchronization. Load `packet-A.json` or `packet-B.json`. Save a private draft before leaving; reload it with the same packet. **Unduh jawaban** exports the completed submission. Timing measures visible-page time and can include idle time. Preserve both originals as `submission-A.json` and `submission-B.json`. Drafts cannot pass submission validation.
3. `compare` verifies both full submissions against their packets. Review `compare/report.json` and `compare/texts.json` privately. The four-outcome matrix, kappa, directional disagreements, explicitness and slices use every paired decision. An undefined statistic is `null`.
4. Copy `compare/worksheet.json` to `resolution.json`. Record time and inspect every implicit judgment, including agreements. Use `[]` for no issues or list the issue codes in the schema. Enter a separate decision for each flagged item, disagreement and newly identified evidence problem. Include a verbatim quote and rationale for every adjudication. Preserve unresolved cases.
5. `resolve` checks the submission lock, evidence coverage and decisions. Inspect `resolve/dispositions.json`. For natural comments, `support/natural.json` reconciles the flow by source and domain and checks achieved domain groups, class counts and class groups. A support check alone cannot establish C1 eligibility.

## Matched diagnostics

Use `--collection diagnostic` and a separate run. Follow the [author worksheet](05-diagnostic-author-id.md) and [independent validation rules](05-diagnostic-construction.md). `register` checks the authorization review date in `diagnostic-design.json`. Record the F2/F3 decisions, revision cap, minimum complete families and qualified assignment. Keep intended cells and writing notes private.

1. `screen` and `frame` use `drafts.json` containing the [inventory](../../src/sentbench/diagnostic.py) and [overlap inputs](#overlap-review). Write three formal/informal pairs per scenario and separate praise controls in both registers. Use fresh opaque IDs and one primary family per independent group. Resolve linked scenarios, missing cells and failed screens before proceeding.
2. Skip the natural draw. Run `packets`, `compare` and `resolve` as above. The individual sentiment decisions must be locked before construction checks.
3. `individual` produces separate `individual/packet-A.json` and `packet-B.json` with corresponding `worksheet-A.json` and `worksheet-B.json`. Give each validator a copy of only their own packet and blank worksheet. Collect `individual-A.json` and `individual-B.json` using the `IndividualSubmission` schema. Record perceived register, naturalness, irony, praise, stated failure, evaluation and rationale for every item.
4. `families` verifies both individual submissions before revealing bundles. Distribute the new packets and worksheets in the same way. Collect `family-A.json` and `family-B.json` using the `FamilySubmission` schema. Require reasons for every failed or uncertain equivalence check. These two construction steps use JSON worksheets, separate from the sentiment form.
5. `close` verifies both responses and records `close/result.json`. A failed cell removes the complete family from both contrasts. A failed control affects that control alone, subject to source restrictions. Review attempts, findings, reasons and remaining support by register. `supported` checks the family minimum only. Preserve rejected revisions and use fresh blinded reviewers for any approved revision.

No step writes a gold freeze or starts prediction. At F5 reconcile all exclusions, verify the independent comparison inventories and private fingerprints, and withhold unsupported contrasts.
