import pytest

from sentbench import public_layers, reference_v0
from sentbench.registry import load_config
from sentbench.schemas import ModelInput


def test_markers_use_normalized_whole_tokens_and_emoji_presentation():
    rules = load_config("benchmarks", "public-layers", public_layers.Rules)
    inputs = {
        "mix": "ＢＡＧＵＳ, NgGa GOOD？ ❤️",
        "boundary": "tapioka diganti apakahpun 123 ©",
        "question": "Kenapa belum datang, tapi statusnya selesai",
        "keycap": "1️⃣",
        "flag": "🇮🇩",
        "length": "satu dua tiga empat lima enam tujuh delapan sembilan sepuluh sebelas duabelas",
    }
    flags = public_layers.markers(
        [ModelInput(example_id=k, text=v) for k, v in inputs.items()], rules
    )
    assert {key for key, hit in flags["mix"].items() if hit} == {
        "negation_marker",
        "slang_marker",
        "mixed_lexicon",
        "question_mark",
        "short",
        "emoji",
    }
    assert {key for key, hit in flags["boundary"].items() if hit} == {"short"}
    assert {key for key, hit in flags["question"].items() if hit} == {
        "question_marker",
        "negation_marker",
        "contrast_marker",
    }
    assert flags["keycap"]["emoji"] and flags["flag"]["emoji"]
    assert flags["length"]["long"] and not flags["length"]["short"]


def test_public_layers_requires_the_locked_suite_and_a_private_run(tmp_path):
    spec, models = reference_v0.locked_suite()
    assert spec.audit == "frozen01" and tuple(m.name for m in models) == spec.models
    base = tmp_path / "private/layers"
    base.mkdir(parents=True)
    (base / "linked").symlink_to(tmp_path)
    with pytest.raises(ValueError, match="symlinks"):
        public_layers.run("linked", "auto")
    with pytest.raises(ValueError):
        public_layers.run("../other", "auto")
    (tmp_path / "configs/benchmarks/reference-v0.yaml").write_text("edited")
    with pytest.raises(ValueError, match="approved budget"):
        public_layers.run("safe", "auto")
