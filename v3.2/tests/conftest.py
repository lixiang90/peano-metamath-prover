"""Exercises use only the original axiom layer and published machine outputs."""

from pathlib import Path
import sys
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / p) for p in ("v3.2", ".", "src", "v2_1", "v2")]


@pytest.fixture(scope="session")
def evidence():
    return ROOT / "v3.2" / "evidence"


@pytest.fixture(scope="session")
def raw(tmp_path_factory):
    from discovery.bootstrap import inherited
    from discovery.core import Arena
    from discovery.records import write, checksum

    root = tmp_path_factory.mktemp("bare")
    db, _ = inherited()
    path = root / "base.mm"
    path.write_bytes(db.isolated_source().encode("utf8"))
    write(root / "base.json", dict(base=checksum(path), ignored=[]))
    # The tests construct an in-memory raw layer. It contains zero proofs.
    return Arena(root, strict=False)


@pytest.fixture(scope="session")
def study(evidence, tmp_path_factory):
    from discovery.bundle import unpack
    from tempfile import TemporaryDirectory

    with TemporaryDirectory(dir=tmp_path_factory.mktemp("archive")) as folder:
        path = Path(folder) / "study"
        unpack(evidence / "study.zip", path)
        yield path


@pytest.fixture(scope="session")
def relay(study):
    from discovery.core import Arena

    return Arena(study / "autoBasis", study / "autoBasis/relay.mm")
