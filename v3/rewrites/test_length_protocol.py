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
