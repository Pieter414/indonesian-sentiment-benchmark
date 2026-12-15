# Run outputs

The CLI writes private artifacts to `results/<run-id>/`. Use a distinct `--run` for each run you want to retain. Do not write to the same run concurrently.

```text
<run-id>/
├── manifest.json
├── gold.json
├── predictions.parquet
├── coverage.json
├── metrics.json
├── slices.parquet
├── comparisons.json
└── report.md
```

`predict` writes the run manifest, the private gold snapshot without text, probabilities in `manifest.canonical_labels` order, and counts in `coverage.json`. `results/.cache/` stores successful batches, keyed independently of gold labels and scoring settings. The ensemble is derived from component predictions.

To [replay offline](../docs/stages/02-harness.md), retain `manifest.json`, `gold.json`, and `predictions.parquet` under their original run ID. `score` rebuilds `metrics.json` and `slices.parquet`. `compare` also writes `comparisons.json`. `report` regenerates all of these plus `report.md`. Each command clears downstream reports it cannot refresh.

Keep real row-level files on the authorized server. The project ignores generated outputs here. Review aggregate summaries for sensitive content before sharing. Save the reproduction command and artifact version in the [experiment log](../research/experiment_log.md).
