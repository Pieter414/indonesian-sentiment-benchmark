# Correctness tests

Run these checks from the repository root:

```bash
uv run --locked pytest -q
uv run --locked ruff check src/sentbench tests
uv run --locked ruff format --check src/sentbench tests
```

[Harness tests](test_harness.py) use temporary directories, synthetic cases, and known probability vectors. They reverse saved rows, remove configuration and cache access, and compare the regenerated metrics, comparisons, and report byte for byte. Other cases cover cache changes, split overlap, explicit failures, corrupted artifacts, ensemble alignment, binary decisions, and head verification.

Run the [Release 0 checkpoint checks](../docs/stages/03-correctness.md) separately on the remote server. Never include private test items in fixtures.
