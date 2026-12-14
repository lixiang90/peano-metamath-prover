from pathlib import Path

import pytest

from v3.generic.study import save
from v3.reuse.assets import checksum
from v3.scale import repeat
from v3.scale.experiment import rewrites, scale
from v3.scale.select_policy import select
from v3.scale.trial import driver, jobs


def test_declared_roles_and_tie_break(tmp_path):
    (tmp_path / "overlapInstances.json").write_text("{}")
    tree = scale(tmp_path, dict(model="instancesA/best", blend=0.3, confidence=False))
    arithmetic = rewrites(
        dict(model="longWalk/last", index=7), dict(model="broadB/last")
    )
    for spec in [tree, arithmetic]:
        for j in jobs(spec):
            assert j["split"] in ("test", "history") or j["split"].endswith("Test")
            if j["role"].startswith("hand"):
                assert j["kind"] == "hand" and not j["blend"]
            elif j["role"] == "model" and spec is tree:
                assert j["blend"] == 0.3
            elif j["role"] == "adaptive":
                assert j["kind"] == "planned" and j["cap"] == 128
            elif j["role"] == "counts":
                assert j["kind"] == "frequency" and not j["blend"]
            driver(tmp_path, j, spec, Path("mm"), 4)
    a = select(
        [
            dict(index=i, runs=[dict(wins=n, n=d) for n, d in cells])
            for i, cells in enumerate(
                [[(1, 2), (4, 4)], [(1, 1), (1, 2)], [(0, 100), (1, 1)]]
            )
        ]
    )
    assert a["selection"]["index"] == 0


def test_repeat_schedule_is_only_a_seed_change(tmp_path, monkeypatch):
    base = tmp_path / "scale"
    base.mkdir()
    monkeypatch.setattr(repeat, "HERE", base)
    parent = tmp_path / "models" / "costTree" / "best.pt"
    parent.parent.mkdir(parents=True)
    parent.write_bytes(b"initial")
    model = tmp_path / "models" / "compactTree" / "best.pt"
    model.parent.mkdir()
    model.write_bytes(b"chosen")
    meta = dict(
        config=dict(width=384, heads=6, encoder=6, decoder=5, dropout=0.15),
        initial=checksum(parent),
        weights={"best": checksum(model)},
        train={"warm": "w"},
        development={"pilot": "p"},
        epochs=7,
        batch=320,
        steps=9555,
        lr=0.00016,
        warmup=470,
        horizon=0.12,
        online=True,
        shuffle_dev=True,
    )
    save(model.parent / "results.json", meta)
    save(
        base / "selection.json",
        dict(
            main=dict(
                selection=dict(
                    model="compactTree/best",
                    sha256=checksum(model),
                    blend=0.5,
                    confidence=True,
                )
            )
        ),
    )
    spec = repeat.schedule(tmp_path, "scale", 41321)
    assert spec["match"]["initial"] == checksum(parent)
    assert all("--confidence" in j["prediction"] for j in spec["checks"])
    assert all(
        j["split"] in {"shuffled", "instanceDev", "composedDev", "frontierDev"}
        for j in spec["checks"]
    )
    with pytest.raises(ValueError):
        repeat.schedule(tmp_path, "scale", 100)
    parent.write_bytes(b"other parent")
    with pytest.raises(ValueError, match="initialization"):
        repeat.schedule(tmp_path, "scale", 41322)
