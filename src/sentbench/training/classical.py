"""Select a lexical baseline using only the frozen development split."""

from importlib.metadata import version
from pathlib import Path
from time import perf_counter

import numpy as np

from ..adapters.sklearn_classifier import Classical, features, vectorizers
from ..artifacts import digest, write_json
from ..schemas import LABELS
from . import pilots


def environment():
    pins = Path("scripts/track-b-classical.txt").read_text().splitlines()
    if any(version(pkg) != expected for pkg, expected in (p.split("==") for p in pins)):
        raise ValueError("Use the pinned Track B classical dependencies")
    return [*pins, f"numpy=={np.__version__}"]


def fit(folder, settings, train, dev):
    from sklearn.linear_model import LogisticRegression
    from threadpoolctl import threadpool_limits

    start = perf_counter()
    texts = [r.text for r in train[0]]
    labels = [LABELS.index(g.label) for g in train[1]]
    vectors = vectorizers(settings)
    state = {"labels": LABELS, "prior": np.bincount(labels, minlength=3) / len(labels)}
    for kind, v in vectors.items():
        v.fit(texts)
        state[kind] = v.get_feature_names_out().astype(str)
        state[f"{kind}_idf"] = v.idf_
    x = features(vectors, texts)
    val = features(vectors, [r.text for r in dev[0]])
    trials = []
    best = None
    with threadpool_limits(limits=1):
        for c in settings["strengths"]:
            model = LogisticRegression(
                C=c, solver="lbfgs", max_iter=settings["max_iter"], random_state=settings["seed"]
            ).fit(x, labels)
            if model.classes_.tolist() != [0, 1, 2] or max(model.n_iter_) >= settings["max_iter"]:
                raise ValueError("Incomplete or unconverged lexical fit")
            rows = {
                r.example_id: p
                for r, p in zip(dev[0], model.predict_proba(val).tolist(), strict=True)
            }
            score = pilots.score(dev[1], rows)["macro_f1"]
            trials.append({"C": c, "iterations": int(max(model.n_iter_)), "macro_f1": score})
            if best is None or (score, -c) > best:
                best = (score, -c)
                state.update(coef=model.coef_, intercept=model.intercept_)
                selected = rows
    path = folder / "classical.npz"
    np.savez_compressed(path, **state)
    metrics = {}
    for code in ("B00", "B01"):
        pred = Classical(path, settings, code).predict(dev[0])
        rows = {key: p.probabilities for key, p in pred.items()}
        original = selected if code == "B01" else dict.fromkeys(rows, state["prior"].tolist())
        actual, expected = np.array(list(rows.values())), np.array(list(original.values()))
        np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-12)
        np.testing.assert_array_equal(actual.argmax(1), expected.argmax(1))
        write_json(folder / f"{code}.json", rows)
        metrics[code] = {
            "metrics": pilots.score(dev[1], rows),
            "predictions": digest(rows),
            "reload_delta": float(abs(actual - expected).max()),
        }
    return {
        "trials": trials,
        "selected_C": -best[1],
        "models": metrics,
        "features": x.shape[1],
        "sha256": pilots.sha256(path),
        "seconds": perf_counter() - start,
    }
