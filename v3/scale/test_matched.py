import pytest

torch = pytest.importorskip("torch")


def test_paired_padding_shuffle_and_seeds():
    from v3.scale.matched import LoggedShuffle, joint_packs

    x = [(1, 0, 0, 0), (3, 1, 0, 0), (9, 1, 0, 1)]
    original = x + [(10, 2, 0, 1), (11, 3, 0, 1)]
    extended = x + [(4, 1, 0, j + 2) for j in range(34)] + original[-2:]
    programs = [[2, 3, 2, 3] for _ in range(17)]
    rows = list(joint_packs((original, extended, y) for y in programs))
    assert len(rows) == 1
    _, a, b, y = rows[0]
    assert a.shape == b.shape == (17, 64, 4)
    assert y.shape == (17, 17)
    hashes = []
    for seed, data in [(900, a), (900, b), (901, b)]:
        torch.manual_seed(seed)
        shuffle = LoggedShuffle({f"v{i}": i + 10 for i in range(32)}, "cpu")
        shuffle(torch.from_numpy(data), torch.from_numpy(y))
        hashes.append(shuffle.order.hexdigest())
    assert hashes[0] == hashes[1] and hashes[1] != hashes[2]


def test_no_held_out_evaluation_or_changed_schedule():
    from v3.scale.matched_eval import same_budget, spec
    from v3.scale.trial import jobs

    config = spec()
    assert config["development"]
    assert len(list(jobs(config))) == 24
    for j in jobs(config):
        assert j["split"].endswith("Dev") or j["split"] == "shuffled"
        assert j["methods"] == ["reserve10"] and not j["blend"]
    a = dict(
        seed=1,
        params=500,
        batch=320,
        lr=0.001,
        warmup=75,
        steps=403,
        initial="m",
        data="d",
        permuted_targets="xyz",
        train=dict(tokens=20, examples=6),
    )
    assert same_budget(a, a)
    assert not same_budget(a, dict(a, permuted_targets="modified"))
    assert not same_budget(a, dict(a, train=dict(tokens=21, examples=6)))
