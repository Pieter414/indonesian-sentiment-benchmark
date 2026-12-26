"""Command interface for benchmark runs and offline reports."""

import json
from typing import Annotated

import typer
import yaml
from polars.exceptions import PolarsError

from . import evaluation, reporting
from .artifacts import run_dir
from .datasets.loaders import prepare
from .fieldwork import Collection, Step
from .public_layers import Step as LayerStep
from .registry import load_config, resolve
from .schemas import Dataset, ReleasedModel
from .two_stage import Step as EvaluationStep

app = typer.Typer(
    no_args_is_help=True,
    pretty_exceptions_enable=False,
    help="Validate, predict, and replay sentiment evaluations.",
)


@app.command()
def setup_public(
    check: Annotated[
        bool, typer.Option("--check", help="Verify existing records without prompting or writing.")
    ] = False,
):
    """Record the maintainer's Stage 4 decisions privately and check the staged fold hashes."""
    from .datasets.public_setup import setup

    setup(check=check)
    typer.echo("Verified both private records, evidence digests and three IndoLEM fold 0 hashes.")


@app.command()
def audit_public(
    run: Annotated[str, typer.Option(help="New private run name.")],
    source: Annotated[list[str] | None, typer.Option(help="Repeat per authorized source.")] = None,
    demo: Annotated[bool, typer.Option(help="Use only synthetic examples.")] = False,
    fetch: Annotated[bool, typer.Option(help="Fetch missing pinned public files.")] = False,
    review: Annotated[
        str | None, typer.Option(help="Prior run with edited decisions.json.")
    ] = None,
    freeze: Annotated[
        bool, typer.Option(help="Seal reviewed Track B training and development IDs.")
    ] = False,
):
    """Compare source and controlled splits and export a Stage 4 summary."""
    from .datasets.stage4 import build, folder

    report = build(run, source or [], demo=demo, fetch=fetch, review=review, freeze=freeze)
    typer.echo("Synthetic demo" if demo else "Public audit")
    for entry in report["splits"]:
        typer.echo(
            f"{entry['source']} {entry['split']}: {entry['official']['rows']} -> "
            f"{entry['controlled']['rows']} valid rows, {sum(entry['invalid'].values())} invalid"
        )
    typer.echo(report["audit"])
    if report["blockers"]:
        typer.echo("Blocked: " + "; ".join(report["blockers"]))
    typer.echo(folder(run) / "summary.json")


@app.command(context_settings={"allow_extra_args": True, "ignore_unknown_options": True})
def audit_igar(
    ctx: typer.Context,
    demo: Annotated[
        bool, typer.Option("--demo", help="Use only the built-in synthetic ZIP.")
    ] = False,
    run: Annotated[
        str | None, typer.Option(help="Save or verify a named synthetic replay.")
    ] = None,
):
    """Audit app coverage, dates and repeated wording on invented IGAR examples."""
    from .datasets import igar

    if not demo or ctx.args:
        raise typer.BadParameter("Use --demo with optional --run. Real IGAR input is disabled.")
    try:
        report = igar.demo(run)
    except ValueError as exc:
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(code=1) from None
    typer.echo(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))


@app.command()
def prepare_public(run: Annotated[str, typer.Option(help="New or existing preparation run.")]):
    """Prepare or replay only the three cached public01 sources, without a Track B freeze."""
    from .datasets.stage4 import folder, prepare_public

    report = prepare_public(run)
    typer.echo(json.dumps(report, indent=2, sort_keys=True))
    typer.echo("Verified public01 inputs and both three-source manifests. Track B remains blocked.")
    typer.echo(folder(run) / "summary.json")


@app.command()
def verify_public(
    run: Annotated[str, typer.Option(help="Complete public-v2 run to verify offline.")],
    frozen_from: Annotated[
        str | None, typer.Option(help="For a freeze, the reviewed run that supplied the IDs.")
    ] = None,
    prepared_from: Annotated[
        str | None,
        typer.Option(help="Replay a three-source preparation and report IndoLEM impact."),
    ] = None,
):
    """Check both manifests, split files, exclusions and any frozen supervision against replay."""
    from .datasets.stage4 import verify_public as verify

    report = verify(run, frozen_from, prepared_from=prepared_from)
    typer.echo(json.dumps(report, indent=2, sort_keys=True))
    typer.echo(
        "Verified frozen Track B IDs and both runs."
        if report["frozen"]
        else "Verified both protocols."
    )


@app.command()
def explain_public(run: Annotated[str, typer.Option(help="Existing Stage 4 run.")]):
    """Explain NusaX linkage and SmSA transfer counts offline without modifying a run."""
    from .datasets.stage4 import explain_public as explain

    typer.echo(json.dumps(explain(run), indent=2, sort_keys=True))


@app.command()
def map_nusax(
    run: Annotated[str, typer.Option(help="Existing Stage 4 run.")],
    verify: Annotated[
        bool, typer.Option(help="Check an exported review.json against replay.")
    ] = False,
):
    """Rank SmSA candidates for no_smsa_match families without changing the audit."""
    from .datasets.linkage import map_nusax as map_families

    path, summary = map_families(run, verify)
    typer.echo(json.dumps(summary, indent=2, sort_keys=True))
    typer.echo(path)


@app.command()
def validate_nusax(
    run: Annotated[str, typer.Option(help="Stage 4 run with the original 40-family pilot.")],
    verify: Annotated[
        bool, typer.Option(help="Score the complete blinded top1-review.json.")
    ] = False,
):
    """Prepare or verify the one-time NusaX top-1 validation sample."""
    from .datasets.top1 import validate_top1

    path, summary = validate_top1(run, verify)
    typer.echo(json.dumps(summary, indent=2, sort_keys=True))
    typer.echo(path)


@app.command()
def analyze_trial(
    verify: Annotated[
        bool, typer.Option(help="Check the separate adjudication after agreement is recorded.")
    ] = False,
):
    """Compare the two complete private P05a submissions and print aggregate results."""
    from .trial import analyze_trial as analyze

    typer.echo(json.dumps(analyze(verify=verify), indent=2, sort_keys=True))


@app.command()
def verify_trial_review():
    """Check the separate P05a evidence review after human adjudication."""
    from .trial import verify_trial_review as verify

    typer.echo(json.dumps(verify(), indent=2, sort_keys=True))


@app.command()
def prepare_trial_ai():
    """Prepare private packets for two separate OpenCode chats without human answers."""
    from .trial_ai import prepare

    typer.echo(json.dumps(prepare(), indent=2))


@app.command()
def freeze_trial_ai():
    """Validate and fingerprint both OpenCode exports without revealing predictions."""
    from .trial_ai import freeze_exports

    freeze_exports()
    typer.echo("Both AI exports verified and frozen.")


@app.command()
def freeze_trial_provisional(
    verify: Annotated[bool, typer.Option(help="Check an existing freeze without writing.")] = False,
):
    """Freeze private P05a working labels from B, Astra and Sol without revealing votes."""
    from .trial_provisional import freeze_provisional

    typer.echo(json.dumps(freeze_provisional(verify=verify), indent=2))


@app.command()
def annotate_trial_ai():
    """Validate the two OpenCode exports and print aggregate P05a comparisons offline."""
    from .trial_ai import compare

    typer.echo(json.dumps(compare(), indent=2, sort_keys=True))


@app.command()
def stage5(
    run: Annotated[str, typer.Option(help="Coordinator folder under private/stage5.")],
    step: Annotated[Step, typer.Option(help="Prepare or replay this step.")],
    collection: Annotated[Collection, typer.Option()] = "natural",
):
    """Prepare private natural or diagnostic fieldwork without freezing a benchmark."""
    from .fieldwork import run as prepare_stage5

    typer.echo(json.dumps(prepare_stage5(run, step, collection), indent=2))


@app.command()
def stage5_schemas():
    """Print JSON schemas for the coordinator's private input files."""
    from pydantic import TypeAdapter

    from .fieldwork import INPUTS

    typer.echo(json.dumps({k: TypeAdapter(v).json_schema() for k, v in INPUTS.items()}, indent=2))


@app.command()
def simulate_stage5(
    config: Annotated[str, typer.Option(help="Versioned plan in configs/simulations.")],
):
    """Print a reproducible synthetic precision study as aggregate JSON."""
    from .planning import Plan, run

    plan = load_config("simulations", config, Plan)
    typer.echo(json.dumps(run(plan), indent=2, allow_nan=False))


@app.command()
def assess_capacity(
    config: Annotated[
        str, typer.Option(help="Staffing assumptions in configs/simulations.")
    ] = "capacity",
):
    """Read a simulate-stage5 aggregate on stdin and compare staffing budgets."""
    import sys

    from .capacity import Capacity, assess
    from .fieldwork import unique

    assumptions = load_config("simulations", config, Capacity)
    report = assess(assumptions, json.load(sys.stdin, object_pairs_hook=unique))
    typer.echo(json.dumps(report, indent=2, allow_nan=False))


@app.command()
def benchmark_v0(
    verify: Annotated[bool, typer.Option(help="Read and validate all server test splits.")] = False,
):
    """List existing public reference experiments. No model inference."""
    from .benchmark import experiments, suite

    spec = suite()
    rows = []
    for name, config in experiments(spec).items():
        _, _, protocol, source = name.split("-")
        if verify:
            _, dataset, _ = resolve(name)
            prepare(dataset)
        rows.append(
            {
                "experiment": name,
                "dataset": config.dataset,
                "expected_rows": getattr(spec.sources[source], protocol),
                "binary_rule": config.scoring.binary_rule,
            }
        )
    typer.echo(json.dumps({"verified": verify, "models": spec.models, "splits": rows}, indent=2))


@app.command()
def model_roster():
    """List pinned Track A and B candidates offline, without admitting or loading models."""
    from .roster import catalog

    typer.echo(json.dumps(catalog(), indent=2))


@app.command()
def two_stage(
    run: Annotated[str, typer.Option(help="Private evaluation under private/evaluation.")],
    step: Annotated[
        EvaluationStep, typer.Option(help="Freeze inputs or replay saved predictions.")
    ],
    review: Annotated[
        bool, typer.Option("--review", help="Require independent question judgments.")
    ] = False,
):
    """Prepare question diagnostics before scoring, then compare label spaces offline."""
    from .two_stage import run as evaluate

    typer.echo(json.dumps(evaluate(run, step, review=review), indent=2))


@app.command()
def public_layers(
    run: Annotated[str, typer.Option(help="Private run name under private/layers.")],
    step: Annotated[
        LayerStep, typer.Option(help="Replay or prepare optional blinded review.")
    ] = "auto",
):
    """Replay Layer A and exploratory Layer B from frozen01 and saved predictions only."""
    from .public_layers import run as replay_layers

    typer.echo(json.dumps(replay_layers(run, step), indent=2))


@app.command()
def validate(
    dataset: Annotated[str | None, typer.Option()] = None,
    experiment: Annotated[str | None, typer.Option()] = None,
    tokenizers: Annotated[
        bool, typer.Option(help="Load and test the experiment's pinned HF tokenizers.")
    ] = False,
):
    """Validate one dataset or an entire experiment without loading weights."""
    if (dataset is None) == (experiment is None):
        raise typer.BadParameter("Choose exactly one of --dataset or --experiment")
    if experiment is not None:
        config, source, models = resolve(experiment)
        typer.echo(f"{experiment}: {len(models)} configured adapters")
    else:
        if tokenizers:
            raise typer.BadParameter("--tokenizers requires --experiment")
        source = load_config("datasets", dataset, Dataset)
    inputs, gold = prepare(source)
    eligible = sum(row.annotation_status == "eligible" for row in gold)
    typer.echo(
        f"{source.manifest.name}: {source.manifest.task}, split={source.manifest.split}, "
        f"{len(inputs)} requested, {eligible} eligible, {len(inputs) - eligible} excluded"
    )
    if tokenizers:
        from .adapters.hf_classifier import load_tokenizer

        for model in models:
            if not isinstance(model, ReleasedModel):
                raise typer.BadParameter("--tokenizers requires a Hugging Face experiment")
            typer.echo(f"{model.name} @ {model.tokenizer_revision[:7]}: loading tokenizer")
            tokenizer = load_tokenizer(model, config.inference)
            tokenizer(
                ["Bagus", "Barang sudah sampai."],
                padding=True,
                truncation=True,
                max_length=config.inference.max_length,
            )
            typer.echo(f"{model.name}: {type(tokenizer).__name__} OK")


@app.command()
def predict(
    experiment: Annotated[str, typer.Option()],
    run: Annotated[
        str | None, typer.Option(help="Output name; defaults to the experiment name.")
    ] = None,
):
    """Run adapters or resume matching cached batches."""
    from .inference import predict as run_prediction

    manifest = run_prediction(experiment, run or experiment)
    for name, counts in manifest.counts.items():
        typer.echo(
            f"{name}: {counts['successful']}/{counts['requested']} successful, "
            f"{counts['failed']} failed, {counts['cached']} cached"
        )
    typer.echo(run_dir(manifest.run_id) / "predictions.parquet")


Run = Annotated[str, typer.Option("--run", "--experiment", help="Saved run name.")]
Draws = Annotated[int | None, typer.Option("--draws", min=0)]
Slices = Annotated[list[str] | None, typer.Option("--slice", help="Repeat to select slice fields.")]
Rule = Annotated[str | None, typer.Option("--binary-rule", help="unrestricted or polarity_only")]


@app.command()
def score(run: Run, slices: Slices = None, binary_rule: Rule = None):
    """Recompute metrics and slices from a saved run, without loading models."""
    evaluation.evaluate(run, slices=slices, binary_rule=binary_rule)
    typer.echo(run_dir(run) / "metrics.json")


@app.command()
def compare(run: Run, draws: Draws = None, slices: Slices = None, binary_rule: Rule = None):
    """Replay scoring and compare systems with a paired group bootstrap."""
    evaluation.evaluate(
        run, comparisons=True, bootstrap_draws=draws, slices=slices, binary_rule=binary_rule
    )
    typer.echo(run_dir(run) / "comparisons.json")


@app.command()
def report(run: Run, draws: Draws = None, slices: Slices = None, binary_rule: Rule = None):
    """Rebuild the Markdown report, including metrics and comparisons."""
    result = evaluation.evaluate(
        run, comparisons=True, bootstrap_draws=draws, slices=slices, binary_rule=binary_rule
    )
    reporting.report(result)
    typer.echo(run_dir(run) / "report.md")


def main():
    try:
        app()
    except (OSError, ValueError, RuntimeError, yaml.YAMLError, PolarsError) as exc:
        typer.echo(f"Error: {exc}", err=True)
        raise SystemExit(1) from exc
