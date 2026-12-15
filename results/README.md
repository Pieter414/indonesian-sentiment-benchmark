# Run outputs

Use a separate private directory per run. The proposed layout supports [offline scoring](../docs/stages/02-harness.md) and [publication](../docs/stages/09-publication.md).

```text
<run-id>/
├── manifest.json
├── predictions.parquet
├── coverage.json
├── metrics.json
├── slices.parquet
├── comparisons.json
├── figures/
└── report.md
```

Keep row-level files on the authorized server. The project ignores generated outputs here. Review aggregate summaries for sensitive content before sharing. Save the reproduction command and artifact version in the [experiment log](../research/experiment_log.md).
