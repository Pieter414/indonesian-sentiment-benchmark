# Correctness tests

Run these checks from the repository root:

```bash
uv run --locked pytest -q
uv run --locked ruff check src/sentbench tests
uv run --locked ruff format --check src/sentbench tests
```

[Harness tests](test_harness.py) use temporary directories, synthetic cases, and known probability vectors. They reverse saved rows, remove configuration and cache access, and compare the regenerated metrics, comparisons, and report byte for byte. Other cases cover cache changes, split overlap, explicit failures, corrupted artifacts, ensemble alignment, binary decisions, and head verification.

[Release 0 tests](test_release0.py) run the 100-case fixture through simulated heads. They check processor behavior, the hand-calculated confusion matrix, consistently wrong pairs, shuffled batches, tokenizer revision changes, expected errors and isolated report replay. They also verify that a stale report or a changed decision fails the check.

Run the [Release 0 checkpoint checks](../docs/stages/03-correctness.md) separately on the remote server. Never include private test items in fixtures.

[Stage 4 tests](test_stage4.py) use invented records to check source mappings, transitive exclusions, parallel families, the near-match threshold, legacy replay and the offline demo. The four-source fixture checks SmSA supervision and IndoLEM evidence before input access, changed permissions after review, fold mismatches, quarantine of pending endpoints and translations, both manifests, and exact frozen SmSA IDs. An IndoLEM test duplicate checks the loss of linked SmSA and NusaX training rows against an earlier preparation revision. These tests do not approve any real source.

[Top-1 validation tests](test_top1.py) reconstruct the pilot counts with synthetic texts. They check the minimum sample size, pilot exclusion, blinding, replay, incomplete reviews, disagreement rules and protection against regrading.

[P05a tests](test_trial.py) use invented packets in opposite orders. They check ID alignment, the four-outcome agreement matrix, hand-calculated and undefined kappa, evidence requirements, packet drift, and preservation of the original reviews through adjudication.
