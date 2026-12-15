"""Versioned input transformations for documented and common-input conditions."""

from ..schemas import Preprocessing
from .nuansa import expand


def preprocess(text: str, spec: Preprocessing) -> tuple[str, bool]:
    """Return the model text and whether preprocessing clipped its context."""
    if spec.profile == "nuansa":
        return expand(text)
    if spec.profile == "casefold":
        return text.casefold(), False
    if spec.profile == "twitter":
        words = text.split(" ")
        for i, word in enumerate(words):
            if word.startswith("@") and len(word) > 1:
                words[i] = "@user"
            elif word.startswith("http"):
                words[i] = "http"
        return " ".join(words), False
    return text, False
