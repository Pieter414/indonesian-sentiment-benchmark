# Configuration layout

The [runtime schemas](../src/sentbench/schemas.py) validate YAML files. Use file names of the form `<name>.yaml` with a matching `name` field. The CLI resolves references relative to the project root.

| Directory | Owns |
| --- | --- |
| `models/` | Model IDs, adapters, label maps, revision requirements, and head evidence |
| `datasets/` | Dataset source, task, split policy, license, and grouping rules |
| `preprocessing/` | Reserved for external profiles. Current profiles are inline in model manifests. |
| `training/` | Reserved for adaptation recipes in Stage 7 |
| `experiments/` | References to one dataset, one or more compatible models, and inference and scoring settings |
| `simulations/` | [F3 joint precision scenarios](simulations/stage5-f3.yaml) and [two-reader workload assumptions](simulations/capacity-f3.yaml) |

## Register an experiment

1. Copy [smoke.yaml](datasets/smoke.yaml) for synthetic cases. Assign stable IDs and group related source variants together. A `pair_id` requires exactly two rows with the same source group. Sharing a thread, pair, or source across splits fails validation. The selected split must have eligible gold labels.
2. Choose a [synthetic classifier](models/lexical.yaml) or copy the [released classifier manifest](models/cardiff.yaml). For a released classifier, pin the model and tokenizer to full commit hashes. Verify the trained head and native output indices from release evidence before declaring `head_status: verified`. A `LABEL_n` config alone does not establish meaning.
3. Choose preprocessing version `"1"`: `raw` preserves text, `casefold` normalizes case, `twitter` replaces mentions and links, and `nuansa` expands emoji and platform tags and shortens long comments. See the [processor evidence](../docs/stages/03-correctness.md#pinned-classifier-inputs).
4. Copy [the experiment](experiments/smoke.yaml). Use the same track and output task for all selected models. `ensemble_name` optionally averages all selected systems' probabilities after alignment. Omit it for a single model.
5. Run `uv run sentbench validate --experiment NAME` with the new name. This checks declarations and split groups without loading weights.

The two supported tasks are `sentiment_3class` and `sentiment_binary`. To apply a three-class model to binary gold, explicitly set `scoring.binary_rule` to `unrestricted` or `polarity_only`. Changing this decision at replay time requires no new predictions.

Keep real examples, private annotations, credentials, and machine-specific paths out of tracked YAML. The bundled fixtures are hand-written for the pipeline. Public dataset integration is scheduled for Stage 4.

Only synthetic manifests may specify `expected_errors`, keyed by excluded example ID. The [Release 0 suite](datasets/release0.yaml) declares two such cases. Expectations stay outside adapter inputs. `inference.shuffle_seed` changes batch order without changing the stable ID join. Set `retry_individually: false` to expose batch failures during correctness checks.
