"""Canonical predictions from a strictly restored final Track B classifier."""

from ..schemas import LABELS, ModelInput, Prediction
from ..training.pilots import sha256
from .base import Output


def predict(name, adapter, inputs):
    outputs = adapter.predict(inputs)
    if len(outputs) != len(inputs) or outputs.keys() != {r.example_id for r in inputs}:
        raise ValueError("Incomplete or duplicate prediction IDs")
    result = {}
    for key, out in outputs.items():
        p = out.probabilities
        if len(p) != len(LABELS):
            raise ValueError("Expected three canonical scores")
        result[key] = Prediction(
            example_id=key,
            model=name,
            status="ok",
            label=LABELS[p.index(max(p))],
            probabilities=tuple(p),
            token_count=out.token_count,
            truncated=out.truncated,
        )
    return result


class Checkpoint:
    def __init__(self, code, seed, cfg, path, expected, device):
        from safetensors.torch import load_file

        from ..training.encoders import load

        if sha256(path) != expected:
            raise ValueError("Final checkpoint hash changed")
        self.tokenizer, model = load(code, {**cfg, "seed": seed})
        model.load_state_dict(load_file(path), strict=True)
        self.model = model.to(device).float().eval()
        self.device = device
        self.length = cfg["length"]
        self.micro = cfg["micro_batch"]

    def predict(self, inputs: list[ModelInput]) -> dict[str, Output]:
        from ..training.encoders import probabilities, tokenize

        ids, counts = tokenize(self.tokenizer, inputs, self.length)
        scores = probabilities(
            self.model, ids, self.tokenizer.pad_token_id, self.micro, self.device
        )
        return {
            r.example_id: Output(p, n, n > self.length)
            for r, p, n in zip(inputs, scores.tolist(), counts, strict=True)
        }
