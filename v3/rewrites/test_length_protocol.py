from v3.rewrites.extend_trial import ARMS, PARAMS, design as continuation
from v3.rewrites.longer import design as challenge
from v3.scale.trial import jobs


def test_length_conditions_and_controls():
    original = challenge()
    new = continuation()
    assert original["policy_model"] == "random"
    assert new["policy_model"] == "paired"
    assert new["weights"]["parent"] == original["weights"]["random"]
    assert "one" in ARMS and "paired" in ARMS and PARAMS["updates"] == 4000
    for spec in [original, new]:
        methods = set()
        for job in jobs(spec):
            assert job["cap"] == 128
            if job["kind"] == "hand":
                methods.update(job["methods"])
            else:
                assert job["methods"] == ["parts"]
        assert len(methods) == 19
    assert {j["split"] for j in jobs(original)} == {"longerTest"}
    assert {j["split"] for j in jobs(new)} == {"extendedTest"}
    assert original["prefix"] != new["prefix"]


def test_larger_search_changes_only_the_cap_and_drops_secondary_models():
    from v3.generic.transfer import read
    from v3.rewrites.effort import BASE, EXTRA, design

    a = read(BASE)
    b = read(EXTRA)
    assert design() == b["spec"]
    for key in ["inputs", "library", "verifier", "source"]:
        assert a[key] == b[key]
    assert b["weights"] == {"paired": a["weights"]["paired"]}
    old = a["spec"]["panels"]["primary"]
    new = b["spec"]["panels"]["primary"]
    assert new["cap"] == 4 * old["cap"]
    assert new["split"] == old["split"]
    assert len(new["runs"]) == 5
    assert all(old["runs"][k] == v for k, v in new["runs"].items())
