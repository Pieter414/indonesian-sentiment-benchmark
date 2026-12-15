"""Prediction interface for adapters that receive only permitted inputs."""

from dataclasses import dataclass
from typing import Protocol

from ..schemas import InferenceSettings, Model, ModelInput, Prediction, SyntheticModel, labels_for


@dataclass(frozen=True)
class Output:
    probabilities: list[float]
    token_count: int
    truncated: bool


class Adapter(Protocol):
    def predict(self, inputs: list[ModelInput]) -> dict[str, Output]: ...


class SyntheticLexicon:
    """A deterministic test double. Each matched token votes in native label order."""

    def __init__(self, model: SyntheticModel, settings: InferenceSettings):
        self.model = model
        self.limit = settings.max_length

    def predict(self, inputs: list[ModelInput]) -> dict[str, Output]:
        outputs = {}
        for item in inputs:
            words = item.text.split()
            votes = [self.model.lexicon.get(word) for word in words[: self.limit]]
            if not any(votes) and self.model.task == "sentiment_3class":
                votes.append("neutral")
            order = self.model.output_index_to_label
            weights = [1 + votes.count(order[i]) for i in range(len(order))]
            probabilities = [w / sum(weights) for w in weights]
            outputs[item.example_id] = Output(probabilities, len(words), len(words) > self.limit)
        return outputs


def load_adapter(model: Model, settings: InferenceSettings) -> Adapter:
    if isinstance(model, SyntheticModel):
        return SyntheticLexicon(model, settings)
    from .hf_classifier import HFClassifier

    return HFClassifier(model, settings)


def align(model: Model, example_id: str, output: Output) -> Prediction:
    labels = labels_for(model.task)
    native = model.output_index_to_label
    if len(output.probabilities) != len(native):
        raise ValueError("Output width differs from the declared mapping")
    scores = {native[i]: p for i, p in enumerate(output.probabilities)}
    return Prediction(
        example_id=example_id,
        model=model.name,
        status="ok",
        label=max(labels, key=scores.__getitem__),
        probabilities=tuple(scores[label] for label in labels),
        token_count=output.token_count,
        truncated=output.truncated,
    )
