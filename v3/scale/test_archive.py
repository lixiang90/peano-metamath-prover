"""A receipt validates member bytes as well as the outer ZIP."""

from copy import deepcopy
from zipfile import ZipFile

import pytest

from v3.scale.archive import add_checked, export, verify


def test_offline_receipt(tmp_path):
    files = {}
    f = tmp_path / "proof.mm"
    f.write_bytes(b"example")
    add_checked(files, f)
    out = tmp_path / "checked.zip"
    receipt = export(tmp_path, out, files)
    verify(out, receipt)
    assert ZipFile(out).read("proof.mm") == f.read_bytes()
    for corrupt in ({"proof.mm": "0" * 64}, {"proof.mm": "bad", "another": "bad"}, {}):
        broken = deepcopy(receipt)
        broken["files"] = corrupt
        with pytest.raises(ValueError):
            verify(out, broken)
    with pytest.raises(FileExistsError):
        export(tmp_path, out, files)
    with pytest.raises(ValueError):
        export(tmp_path, tmp_path / "other.zip", {f: "bad"})
    with pytest.raises(ValueError):
        export(tmp_path, tmp_path / "bad.zip", {tmp_path / "tool.exe": None})
    with pytest.raises(ValueError):
        export(
            tmp_path, tmp_path / "outside.zip", {tmp_path.parent / "outside.json": None}
        )
    out.write_bytes(out.read_bytes() + b"tail")
    with pytest.raises(ValueError):
        verify(out, receipt)
