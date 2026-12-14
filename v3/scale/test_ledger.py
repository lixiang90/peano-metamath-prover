import json
import pytest

from v3.reuse.assets import checksum
from v3.scale.ledger import inventory


def test_completed_updates_only(tmp_path):
    def add(name, data):
        f = tmp_path / "models" / name / "results.json"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(data), encoding="utf-8")
        return f.parent

    metadata = {
        "device": "NVIDIA fixture",
        "steps": 3,
        "seconds": 0.4,
        "trace": [{"steps": 3}],
    }
    add("cpu", dict(device="cpu"))
    add("bundle", {"base": "example"})
    folder = add("trained", metadata)
    file = folder / "last.pt"
    file.write_bytes(b"a")
    meta = dict(metadata, weights={"last": checksum(file)})
    add("trained", meta)
    assert inventory(tmp_path)["updates"] == 3
    add("trained", dict(meta, steps=4))
    with pytest.raises(ValueError):
        inventory(tmp_path)
    add("trained", meta)
    file.write_bytes(b"b")
    with pytest.raises(ValueError):
        inventory(tmp_path)
