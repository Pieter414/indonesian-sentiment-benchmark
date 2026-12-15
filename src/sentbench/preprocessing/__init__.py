"""Versioned input transformations for documented and common-input conditions."""

from ..schemas import Preprocessing


def preprocess(text: str, spec: Preprocessing) -> str:
    if spec.profile == "casefold":
        return text.casefold()
    if spec.profile == "twitter":
        words = text.split(" ")
        for i, word in enumerate(words):
            if word.startswith("@") and len(word) > 1:
                words[i] = "@user"
            elif word.startswith("http"):
                words[i] = "http"
        return " ".join(words)
    return text
