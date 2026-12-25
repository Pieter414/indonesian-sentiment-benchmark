"""Majority-class and TF-IDF classification baselines."""

import numpy as np

from ..schemas import LABELS, ModelInput
from .base import Output


def vectorizers(settings):
    from sklearn.feature_extraction.text import TfidfVectorizer

    return {
        kind: TfidfVectorizer(
            analyzer=kind,
            ngram_range=tuple(settings[kind]),
            min_df=settings["min_df"],
            norm="l2",
            sublinear_tf=True,
        )
        for kind in ("word", "char_wb")
    }


def features(vectors, texts):
    from scipy.sparse import hstack

    return hstack([v.transform(texts) for v in vectors.values()], format="csr")


class Classical:
    """Load numeric weights and vocabulary only; no executable serialized estimator."""

    def __init__(self, path, settings, code):
        self.vectors = {}
        with np.load(path, allow_pickle=False) as state:
            if state["labels"].tolist() != list(LABELS):
                raise ValueError("Changed lexical output order")
            if code == "B00":
                self.prior = state["prior"]
            elif code == "B01":
                self.vectors = vectorizers(settings)
                for kind, v in self.vectors.items():
                    v.set_params(vocabulary=state[kind].tolist())
                    v.idf_ = state[f"{kind}_idf"]
                self.coef = state["coef"]
                self.intercept = state["intercept"]
            else:
                raise ValueError("Unknown classical baseline")

    def predict(self, inputs: list[ModelInput]) -> dict[str, Output]:
        if self.vectors:
            from scipy.special import softmax

            x = features(self.vectors, [r.text for r in inputs])
            probs = softmax(x @ self.coef.T + self.intercept, axis=1)
        else:
            probs = np.broadcast_to(self.prior, (len(inputs), len(LABELS)))
        return {
            r.example_id: Output(p.tolist(), len(r.text.split()), False)
            for r, p in zip(inputs, probs, strict=True)
        }
