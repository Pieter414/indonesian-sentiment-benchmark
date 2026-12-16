"""Hugging Face sequence classifier loading and label alignment."""

from ..schemas import InferenceSettings, ModelInput, ReleasedModel
from .base import Output


def load_tokenizer(spec: ReleasedModel, settings: InferenceSettings):
    try:
        from transformers import AutoTokenizer
    except ImportError as exc:
        raise RuntimeError(
            "Install the remote inference environment with uv sync --extra hf"
        ) from exc

    tokenizer = AutoTokenizer.from_pretrained(
        spec.tokenizer_id,
        revision=spec.tokenizer_revision,
        trust_remote_code=False,
    )
    if tokenizer.model_max_length < settings.max_length:
        raise ValueError("Requested maximum length exceeds tokenizer capacity")
    return tokenizer


def verify_head(spec: ReleasedModel, config, loading_info: dict) -> None:
    if not any(a.endswith("ForSequenceClassification") for a in config.architectures or []):
        raise ValueError("Checkpoint does not declare a sequence classification head")
    if any(loading_info.get(key) for key in ("missing_keys", "mismatched_keys", "error_msgs")):
        raise ValueError("Incomplete checkpoint: refusing newly initialized or mismatched weights")
    if config.num_labels != len(spec.output_index_to_label):
        raise ValueError("Checkpoint head width does not match the label map")
    for i, label in spec.output_index_to_label.items():
        # A generic LABEL_n needs independent evidence in the manifest.
        if config.id2label[i].lower() not in {label, f"label_{i}"}:
            raise ValueError("Checkpoint id2label contradicts the manifest")


class HFClassifier:
    def __init__(self, spec: ReleasedModel, settings: InferenceSettings):
        try:
            import torch
            from transformers import AutoModelForSequenceClassification
        except ImportError as exc:
            raise RuntimeError(
                "Install the remote inference environment with uv sync --extra hf"
            ) from exc

        self.settings = settings
        self.tokenizer = load_tokenizer(spec, settings)
        torch.manual_seed(settings.seed)
        model, info = AutoModelForSequenceClassification.from_pretrained(
            spec.model_id,
            revision=spec.revision,
            output_loading_info=True,
            torch_dtype=getattr(torch, settings.precision),
            trust_remote_code=False,
        )
        verify_head(spec, model.config, info)
        self.model = model.to(settings.device).eval()

    def predict(self, inputs: list[ModelInput]) -> dict[str, Output]:
        import torch

        texts = [item.text for item in inputs]
        counts = [len(ids) for ids in self.tokenizer(texts, truncation=False)["input_ids"]]
        batch = self.tokenizer(
            texts,
            padding=True,
            truncation=True,
            max_length=self.settings.max_length,
            return_tensors="pt",
        ).to(self.settings.device)
        with torch.inference_mode():
            logits = self.model(**batch).logits
            probabilities = logits.float().softmax(dim=-1).cpu().tolist()
        return {
            item.example_id: Output(probs, count, count > self.settings.max_length)
            for item, probs, count in zip(inputs, probabilities, counts, strict=True)
        }
