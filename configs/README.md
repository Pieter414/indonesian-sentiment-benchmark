# Configuration layout

The [harness design](../docs/stages/02-harness.md) defines the planned configuration contracts. These directories reserve each type of configuration. No runnable experiments are registered yet.

| Directory | Owns |
| --- | --- |
| `models/` | Model IDs, adapters, label maps, revision requirements, and head evidence |
| `datasets/` | Dataset source, task, split policy, license, and grouping rules |
| `preprocessing/` | Versioned input transformations and dependencies |
| `training/` | Training recipes, search spaces, selection rules, and seeds |
| `experiments/` | References to the selected models, datasets, protocols, and budgets |

Keep machine-specific paths and secrets outside shared configuration. Save resolved versions in run manifests.
