from pathlib import Path
from shutil import copytree

import pytest


@pytest.fixture(autouse=True)
def workspace(tmp_path, monkeypatch):
    copytree(Path(__file__).resolve().parents[1] / "configs", tmp_path / "configs")
    monkeypatch.chdir(tmp_path)
