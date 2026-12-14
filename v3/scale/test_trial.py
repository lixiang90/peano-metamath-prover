"""Regression tests for frozen drivers, matched budgets and certified metrics."""

from copy import deepcopy

import pytest

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum, write
from v3.scale.outcomes import results
from v3.scale.score import details, groups, metric, nonliteral, pair_views
from v3.scale.trial import (
    LEGACY,
    driver,
    expected_caps,
    freeze,
    jobs,
    load_lock,
    validate_plan,
)


def small(root):
    for name in ("warm", "data", "models/m", "runs"):
        (root / name).mkdir(parents=True)
    save(root / "warm/plan.json", dict(verifier="a"))
    cp = root / "models/m/best.pt"
    cp.write_bytes(b"example")
    save(cp.with_name("results.json"), dict(weights={"best": checksum(cp)}))
    entry = root / "data/test.public.jsonl"
    write(entry, [{"id": "X"}])
    save(root / "data/test.json", dict(public=checksum(entry), n=1))
    return dict(
        track="scale",
        prefix="sealed",
        weights={"model": "m/best"},
        policy_model="model",
        panels={
            "primary": dict(
                split="test",
                policy="pivot",
                cap=[24, 16000],
                batch=16,
                runs={"model": ["pivot"], "hand": ["order"], "legacy": LEGACY},
                double=True,
            ),
            "extra": dict(
                split="test",
                policy="pivot",
                cap=[48, 32000],
                batch=16,
                runs={"model": ["pivot"], "hand": ["order"]},
                legacy_from="primary",
            ),
        },
    )


def test_multiple_observations_must_be_declared(tmp_path):
    spec = small(tmp_path)
    spec["panels"]["primary"]["blends"] = {"model": 0.6}
    job, hand, *_ = list(jobs(spec))
    command = driver(tmp_path, job, spec, "mm", 4)
    assert command[command.index("--blend") + 1] == "0.6"
    assert "--blend" not in driver(tmp_path, hand, spec, "mm", 4)
    for invalid in ({"hand": 0.1}, {"model": 1.2}, {"unused": 0.8}):
        spec["panels"]["primary"]["blends"] = invalid
        with pytest.raises(ValueError, match="abstraction"):
            list(jobs(spec))


def test_lock_protects_public_data_weights_and_budgets(tmp_path):
    spec = small(tmp_path)
    lock = freeze(tmp_path, spec)
    save(tmp_path / "sealed.json", lock)
    assert load_lock(tmp_path, tmp_path / "sealed.json") == lock
    job, hand, legacy, *_ = list(jobs(spec))
    assert expected_caps(legacy)["automatic2"] == [48, 32000]
    assert "--double" in driver(tmp_path, legacy, spec, "mm", 4)
    assert "--weights" not in driver(tmp_path, hand, spec, "mm", 4)
    assert "--weights" in driver(tmp_path, job, spec, "mm", 4)
    config = deepcopy(spec)
    config["panels"]["extra"]["cap"] = [24, 16000]
    with pytest.raises(ValueError, match="doubled"):
        freeze(tmp_path, config)
    config = deepcopy(spec)
    config["development"] = True
    with pytest.raises(ValueError, match="separate"):
        freeze(tmp_path, config)
    path = tmp_path / "runs" / job["name"]
    path.mkdir()
    write(path / "predictions.jsonl", [dict(id="X")])
    plan = dict(
        split="test",
        public=lock["inputs"]["test"]["public"],
        caps=expected_caps(job),
        batch=16,
        predictions=checksum(path / "predictions.jsonl"),
        weights=lock["weights"]["model"]["sha256"],
    )
    save(path / "plan.json", plan)
    assert validate_plan(tmp_path, lock, job) == read(path / "plan.json")
    with pytest.raises(FileNotFoundError):
        results(tmp_path, lock, "primary", [dict(family="pa", id="X", observation={})])
    save(path / "plan.json", dict(plan, caps={"pivot": [25, 16000]}))
    with pytest.raises(ValueError, match="limits"):
        validate_plan(tmp_path, lock, job)
    (tmp_path / "models/m/best.pt").write_bytes(b"different")
    with pytest.raises(ValueError, match="checkpoint"):
        load_lock(tmp_path, tmp_path / "sealed.json")


def test_count_only_verified_wins_and_compare_matching_views():
    obs = dict(goal="implies v10 v2", premises=["not v3"])
    assert nonliteral("v1", obs)
    assert not nonliteral("v10", obs)
    assert not nonliteral("not v3", obs)
    flags = dict(
        internal=False,
        used_context=False,
        goal_shape=False,
        shape=True,
        proof_shape=False,
    )
    items = [
        dict(
            id=i,
            panel="main",
            family="pa",
            observation=obs,
            seed=i % 2,
            overlap=dict(flags, internal=i == 0),
        )
        for i in range(4)
    ]
    win = dict(
        proof="valid",
        depth=4,
        middle=["v1"],
        program=["rule"],
        steps=["rule"],
        expanded=5,
        work=45,
    )
    loss = dict(proof=None, expanded=6, work=50)
    data = dict(
        model=[win, win, loss, win],
        simple=[win, loss, loss, loss],
        strong=[loss, win, win, loss],
    )
    main, _ = groups(items, False)
    assert main["clean_new_goal_shape"] == [1, 2, 3]
    assert not main["clean_new_shape"]
    summary = details(items, data["model"], False)
    assert (
        summary["with_nonliteral"] == 3 and summary["costs"]["expanded"]["total"] == 21
    )
    report = metric(
        items,
        data,
        main["all"],
        "model",
        ["simple", "strong"],
        dict(bootstrap_seed=1, bootstrap_replicates=50),
        True,
        False,
    )
    assert report["model_only_vs_all"] == 1
    assert report["paired"]["clusters"] == 2
    assert (
        report["best_fixed"] == "strong"
        and report["paired"]["vs_best"]["control_only"] == 1
    )
    before = list(zip(items, data["model"]))
    new = [(dict(items[0], parent=3), loss), (dict(items[1], parent=2), win)]
    paired = pair_views(before, new, False)
    assert paired["all"]["lost"] == 1 and paired["all"]["gained"] == 1
    with pytest.raises(ValueError, match="unpaired"):
        pair_views(before, new, True)


def test_additional_inference_modes(tmp_path):
    spec = small(tmp_path)
    primary = spec["panels"]["primary"]
    primary.update(blends=dict(model=0.5), confidence=["model"])
    job = next(jobs(spec))
    assert "--confidence" in driver(tmp_path, job, spec, "mm", 3)
    primary["confidence"] = ["hand"]
    with pytest.raises(ValueError, match="confidence"):
        list(jobs(spec))
    other = dict(
        track="rewrites",
        prefix="test",
        weights={"adaptive": "bundle/last"},
        panels={
            "flat": dict(
                runs=dict(adaptive=["planned"]), cap=128, batch=64, split="flatTest"
            )
        },
    )
    job = next(jobs(other))
    command = driver(tmp_path, job, other, "mm", 3)
    assert "v3.rewrites.planned" in command and "--budget" in command


def test_planner_charges_every_route_including_failures():
    sample = [dict(path=[0, 1])] * 3
    rows = [
        dict(proof="checked", path=[3], branch="stage", expanded=1, edges=2),
        dict(path=None, branch="factor", expanded=32, edges=11),
        dict(proof="other", path=[2, 3], branch="parts", expanded=4, edges=8),
    ]
    info = details(sample, rows, True)
    assert info["routes"] == {"stage": 1, "factor": 1, "parts": 1}
    assert info["routes_solved"] == {"stage": 1, "parts": 1}
    assert info["costs"]["expanded"]["total"] == 37
    assert info["costs"]["expanded"]["solved"] == 5


def test_planner_never_becomes_its_own_control():
    items = [dict(seed=k, kind="even") for k in range(3)]
    yes = dict(proof="ok", path=[2])
    no = dict(path=None)
    answers = {
        "model.parts": [no, yes, no],
        "adaptive.planned": [yes, yes, yes],
        "hand.similar": [yes, no, no],
    }
    for key, delta in (("model.parts", 0), ("adaptive.planned", 66.66667)):
        summary = metric(
            items,
            answers,
            range(3),
            key,
            ["hand.similar"],
            dict(bootstrap_seed=1, bootstrap_replicates=50),
            False,
            False,
        )
        assert summary["best_fixed"] == "hand.similar"
        assert summary["delta_pp"] == delta
