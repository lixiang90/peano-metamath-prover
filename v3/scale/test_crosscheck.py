"""Keep successful replays and generous union comparisons auditable."""

import json
from unittest.mock import patch

import pytest

from v3.reuse.assets import checksum
from v3.scale.budgets import compare
from v3.scale.crosscheck import check_one


def test_different_verifier_and_unchanged_input(tmp_path):
    folder = tmp_path / "original"
    folder.mkdir()
    src = folder / "proofs.mm"
    src.write_bytes(b"original")
    log = folder / "verification-0.log"
    log.write_bytes(b"first")
    summary = dict(
        verifier="one", sha256=checksum(src), logs=[[log.name, checksum(log), True]]
    )
    (folder / "verified.json").write_text(json.dumps(dict(verification=summary)))
    copy = tmp_path / "copy.mm"
    with patch(
        "v3.scale.crosscheck.verify",
        return_value=dict(sha256=checksum(src), verifier="two", log="verified"),
    ):
        assert check_one(folder, copy, "one", None, False)["second_log"] == "verified"
        assert src.read_bytes() == copy.read_bytes()
        with pytest.raises(FileExistsError):
            check_one(folder, copy, "one", None, False)
    with patch(
        "v3.scale.crosscheck.verify",
        return_value=dict(sha256=checksum(src), verifier="one", log="identical"),
    ):
        with pytest.raises(ValueError):
            check_one(folder, tmp_path / "other.mm", "one", None, False)
    log.write_bytes(b"changed")
    with pytest.raises(ValueError):
        check_one(folder, tmp_path / "changed.mm", "one", None, False)


def test_control_union_and_overflow():
    rows = [dict(seed=i) for i in range(4)]
    yes, no, over = dict(proof="ok"), {}, dict(overflow=True)
    model = [yes, yes, yes, no]
    controls = dict(a=[yes, no, over, no], b=[no, yes, no, no])
    config = dict(bootstrap_seed=13, bootstrap_replicates=50)
    scores = compare(rows, model, controls, config)
    assert scores["individual"]["vs_best"]["wins"] == 1
    assert scores["union"]["wins"] == 2
    assert scores["optimistic"]["wins"] == 3
    with pytest.raises(ValueError):
        compare(rows, model[:-1], controls, config)
