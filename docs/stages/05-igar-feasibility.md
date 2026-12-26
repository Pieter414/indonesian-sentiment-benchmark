# IGAR feasibility audit: synthetic contract v1

[Source review](05-source-eligibility.md#igar-v3-review) · [D24](../../research/decisions.md#2026-12-26--d24--igar-authorization-and-archive-verification)

The audit asks which apps and months have records and how often wording repeats.
It uses invented examples only. The file roles, app codes and date format below
describe the demonstration. The IGAR v3 layout remains unverified.

## Run the demonstration

```sh
uv run --locked --offline sentbench audit-igar --demo
uv run --locked --offline pytest -q tests/test_igar.py
```

The command prints JSON without saving files. The [six invented rows](../../tests/test_igar.py)
include one blank review. Among the five nonblank rows, one repeats exactly
and three are excess rows after normalization. One normalized group spans
both observed apps.

Add `--run preview` to save `summary.json` and `receipt.json` under
`private/igar/preview/`. Repeat the same command to verify both records
without replacing them. If the input manifest, normalization policy, audit
version or summary changes, stop and investigate. The CLI accepts no archive
path or download option.

## Input

Verify the complete in-memory ZIP against an independent list of member names,
uncompressed sizes and SHA-256 digests. Check CRCs before parsing. Reject extra,
missing, duplicate, encrypted or non-regular members. Never extract files.

Read only `demo/a.csv` and `demo/b.csv` as UTF-8 CSV with the exact header
`app,date,text`. The other three members are for integrity checks only.
Reject unexpected columns, malformed records and unknown app codes. Keep
ratings, translated text, labels, identities and predictions out of the audit.
Use fixed app codes A through F. An empty assignment contributes to the overall
counts and `missing_app_rows`, never to a named app.

## Aggregate report

Report `population: synthetic`, the audit version, the absent app codes and the
following counts overall and for each observed app. Count every original row once.

| Field | Definition |
| --- | --- |
| `rows`, `blank_text_rows` | All records and the subset with empty or whitespace-only wording after normalization. |
| `dates` | Valid, missing and invalid calendar dates partition all rows. Accept only `YYYY-MM-DD`. Count valid dates before 2012, after March 2023 and after the reported retrieval on 15 September 2025. The last count is a subset of the preceding one. |
| `first_month`, `last_month`, `missing_months` | Earliest and latest valid month and the number of unobserved months inside that inclusive span. All three are `null` without valid dates. |
| `exact`, `normalized` | For nonblank texts, count distinct strings, groups of size at least two and excess rows. A group of size *n* contributes *n* minus one excess rows. Compare original strings and [Stage 4 normalized strings](04-public-datasets.md#audit-related-examples) separately. |
| `cross_app_groups` | Count each distinct string present in at least two named apps once, separately for exact and normalized wording. Recompute overall repeats across apps. |
| `limit_comparison` | For each named app, compare its row count with both published limits, 100,000 and 200,000. Equality cannot establish a stopping rule. |

Never include text, row keys, per-text hashes, exact timestamps or paths in
the report or diagnostics. Fail without a partial report on validation or
replay errors. Save only synthetic aggregates and a private replay receipt
when a run is requested.

## Interpretation

Identical wording may come from different people. An edit may change the wording.
The fixture has no source links. Leave grouping unresolved, independence
unverified and eligibility pending. Do not collapse reviews or produce a draw.
The audit cannot infer the reason for gaps, the effective collection limits,
language, representativeness or the number of independent reviews.

Before any real use, establish the original review fields, member roles, date
semantics, permitted private processing and reporting limits. A real run needs
its own reviewed plan and authorization. No study, scoring or annotation starts
here.
