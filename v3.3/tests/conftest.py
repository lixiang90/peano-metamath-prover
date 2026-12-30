"""The tests use the repository's formal inputs, with no experimental data needed."""

import sys
from pathlib import Path

import pytest

base = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(base), str(base.parent / "src")]

from evolution.grammar import Grammar  # noqa: E402
from evolution.ingest import SOURCES, export  # noqa: E402


@pytest.fixture(scope="session")
def pa(tmp_path_factory):
    path = tmp_path_factory.mktemp("plain") / "theory"
    export(SOURCES["pa"], path)
    return path, Grammar.load(path)


@pytest.fixture(scope="session")
def trim(tmp_path_factory):
    path = tmp_path_factory.mktemp("trim") / "theory"
    export(SOURCES["pa"], path, exclude=("=",))
    return path, Grammar.load(path)
