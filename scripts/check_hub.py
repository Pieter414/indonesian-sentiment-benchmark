"""Probe the pinned Release 0 configs from the inference host without downloading weights."""

from huggingface_hub import constants, get_hf_file_metadata, hf_hub_url
from requests import RequestException

from sentbench.registry import resolve


def probe(url: str, revision: str, token: bool | None) -> str:
    try:
        metadata = get_hf_file_metadata(url, token=token, timeout=10)
    except RequestException as exc:
        if exc.response is not None:
            return f"HTTP {exc.response.status_code} ({type(exc).__name__})"
        return type(exc).__name__
    if metadata.commit_hash != revision:
        return "missing or mismatched revision header"
    return "OK"


def main() -> None:
    if constants.HF_HUB_OFFLINE:
        raise SystemExit(
            "Hub offline mode is enabled. Check HF_HUB_OFFLINE and TRANSFORMERS_OFFLINE."
        )
    if constants.ENDPOINT.rstrip("/") != "https://huggingface.co":
        print("Custom HF_ENDPOINT configured; checking that endpoint.")
    _, _, models = resolve("release0")
    failed = False
    for spec in models:
        url = hf_hub_url(spec.model_id, "config.json", revision=spec.revision)
        default = probe(url, spec.revision, None)
        anonymous = probe(url, spec.revision, False)
        print(f"{spec.name} @ {spec.revision[:7]}: default={default}, anonymous={anonymous}")
        failed |= anonymous != "OK"
    if failed:
        raise SystemExit(
            "Anonymous access failed. Stop before prediction and share the status lines."
        )


if __name__ == "__main__":
    main()
