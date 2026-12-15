"""Contracts for examples, permitted model inputs, predictions, and manifests."""

from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

Name = Annotated[str, Field(pattern=r"^[a-zA-Z0-9][a-zA-Z0-9_-]*$")]
Text = Annotated[str, Field(pattern=r"\S")]
Commit = Annotated[str, Field(pattern=r"^[0-9a-f]{40}$")]
Label = Literal["negative", "neutral", "positive"]
Task = Literal["sentiment_3class", "sentiment_binary"]
BinaryRule = Literal["unrestricted", "polarity_only"]
Slice = Literal["domain", "platform", "language", "phenomena"]
LABELS: tuple[Label, ...] = ("negative", "neutral", "positive")


def labels_for(task: Task) -> tuple[Label, ...]:
    return LABELS if task == "sentiment_3class" else ("negative", "positive")


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)


class ModelInput(Contract):
    example_id: Text
    text: str


class Gold(Contract):
    example_id: Text
    source_group: Text
    split: Name
    domain: Text
    platform: Text
    language: Text
    phenomena: tuple[Text, ...] = ()
    thread_id: Text | None = None
    pair_id: Text | None = None
    annotation_status: Literal["eligible", "excluded"] = "eligible"
    label: Label | None = None

    @model_validator(mode="after")
    def check_eligibility(self) -> Self:
        if self.annotation_status == "eligible" and self.label is None:
            raise ValueError("Eligible examples require a gold label")
        return self


class Example(Gold):
    text: str
    target: str | None = None
    context: str | None = None


class DatasetManifest(Contract):
    name: Name
    population: Literal["synthetic", "public", "natural", "diagnostic"]
    task: Task
    version: Text
    source: Text
    license: Text
    split: Name
    expected_errors: dict[Text, Literal["empty_input", "invalid_input"]] = Field(
        default_factory=dict
    )
    audit_version: Literal["source-thread-pair-v1"] = "source-thread-pair-v1"


class Dataset(Contract):
    manifest: DatasetManifest
    examples: list[Example] = Field(min_length=1)


class Preprocessing(Contract):
    profile: Literal["raw", "casefold", "twitter", "nuansa"]
    version: Literal["1"]


class ModelManifest(Contract):
    name: Name
    task: Task
    preprocessing: Preprocessing
    output_index_to_label: dict[int, Label]
    mapping_evidence: Text
    decision_rule: Literal["argmax"] = "argmax"

    @model_validator(mode="after")
    def check_mapping(self) -> Self:
        labels = labels_for(self.task)
        mapping = self.output_index_to_label
        if set(mapping) != set(range(len(labels))) or set(mapping.values()) != set(labels):
            raise ValueError(f"Output indices must map one-to-one onto {labels}")
        return self


class SyntheticModel(ModelManifest):
    adapter: Literal["synthetic_lexicon"]
    track: Literal["synthetic"]
    lexicon: dict[Text, Label] = Field(min_length=1)


class ReleasedModel(ModelManifest):
    adapter: Literal["hf_sequence_classifier"]
    track: Literal["released_classifier"]
    model_id: Text
    revision: Commit
    tokenizer_id: Text
    tokenizer_revision: Commit
    head_status: Literal["verified"]
    head_evidence: Text


Model = Annotated[SyntheticModel | ReleasedModel, Field(discriminator="adapter")]


class InferenceSettings(Contract):
    batch_size: int = Field(default=8, gt=0)
    retry_individually: bool = True
    shuffle_seed: int | None = Field(default=None, ge=0)
    max_length: int = Field(default=128, gt=0)
    device: Literal["cpu", "cuda"] = "cpu"
    precision: Literal["float32", "float16", "bfloat16"] = "float32"
    context_policy: Literal["text_only"] = "text_only"
    seed: int = Field(default=42, ge=0)


class ScoringSettings(Contract):
    slices: tuple[Slice, ...] = ("domain", "language", "phenomena")
    bootstrap_draws: int = Field(default=1000, ge=0)
    bootstrap_seed: int = Field(default=20261215, ge=0)
    binary_rule: BinaryRule | None = None


class ExperimentConfig(Contract):
    name: Name
    dataset: Name
    models: tuple[Name, ...] = Field(min_length=1)
    ensemble_name: Name | None = None
    inference: InferenceSettings = InferenceSettings()
    scoring: ScoringSettings = ScoringSettings()

    @model_validator(mode="after")
    def unique_models(self) -> Self:
        if len(set(self.models)) != len(self.models):
            raise ValueError("Model names must be unique")
        if self.ensemble_name and (len(self.models) < 2 or self.ensemble_name in self.models):
            raise ValueError("An ensemble requires two or more models and a distinct name")
        return self


class Prediction(Contract):
    example_id: Text
    model: Name
    status: Literal["ok", "failed"]
    label: Label | None = None
    probabilities: tuple[Annotated[float, Field(ge=0, le=1)], ...] | None = None
    token_count: int | None = Field(default=None, ge=0)
    truncated: bool | None = None
    error: Text | None = None

    @model_validator(mode="after")
    def check_result(self) -> Self:
        if self.status == "failed":
            if not self.error or self.probabilities is not None or self.label is not None:
                raise ValueError("Failed predictions require an error and no decision")
        elif (
            self.error
            or self.label is None
            or not self.probabilities
            or abs(sum(self.probabilities) - 1) > 1e-5
        ):
            raise ValueError("Successful predictions require a label and normalized probabilities")
        return self


class RunManifest(Contract):
    format_version: Literal[1] = 1
    run_id: Name
    experiment: ExperimentConfig
    dataset: DatasetManifest
    models: tuple[Model, ...] = Field(min_length=1)
    canonical_labels: tuple[Label, ...]
    environment: dict[str, str]
    input_fingerprint: str
    gold_fingerprint: str
    prediction_fingerprint: str
    cache_keys: dict[str, str]
    counts: dict[str, dict[str, int]]

    @model_validator(mode="after")
    def check_references(self) -> Self:
        if self.dataset.name != self.experiment.dataset:
            raise ValueError("Run dataset differs from experiment")
        if tuple(model.name for model in self.models) != self.experiment.models:
            raise ValueError("Run roster differs from experiment")
        if self.canonical_labels != labels_for(self.models[0].task):
            raise ValueError("Unexpected probability column order")
        return self
