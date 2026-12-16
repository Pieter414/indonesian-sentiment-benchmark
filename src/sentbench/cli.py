"""Command interface for benchmark runs and offline reports."""

from typing import Annotated

import typer
import yaml
from polars.exceptions import PolarsError

from . import evaluation, reporting
from .artifacts import run_dir
from .datasets.loaders import prepare
from .registry import load_config, resolve
from .schemas import Dataset, ReleasedModel

app = typer.Typer(
    no_args_is_help=True,
    pretty_exceptions_enable=False,
    help="Validate, predict, and replay sentiment evaluations.",
)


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
