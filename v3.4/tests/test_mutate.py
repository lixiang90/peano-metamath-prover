"""Compare the witness exclusion with exhaustive independent premise replacement."""

from itertools import product
from random import Random

import pytest

from evolution.ledger import read
from evolution.proof import Derivation, replay
from evolution.synthesis import Frontier, Limits
from reuse.common import HERE, PREV, load_base, raw
from reuse.mutate import propose
from reuse.scrub import inherited


def brute(g, q, path):
    options = range(-len(q.premises), 0)
    for values in product(options, repeat=sum(i < 0 for i in path)):
        leaves = iter(values)
        candidate = tuple(i if i >= 0 else next(leaves) for i in path)
        try:
            replay(g, g.blueprints, Derivation(q, candidate))
        except ValueError:
            continue
        return True
    return False


@pytest.mark.parametrize("name", ["pa", "trim-hol", "set", "ql", "nf", "hol"])
def test_resampling_exhaustive(name):
    g = load_base(PREV, name)
    rng = Random(8550718)
    config = read(HERE / "plans/questions.json")
    stream = Frontier(g, raw(g), 8845110, Limits(), "pool")
    original = stream.run(650, 135)
    count = changed = 0
    for d in original:
        if sum(i < 0 for i in d.path) > 4 or len(d.q.premises) > 4:
            continue
        assert inherited(g, d.q, d.path, 1024)
        for method, query in propose(g, d.q, config, rng):
            assert query.tag() != d.q.tag()
            observed = inherited(g, query, d.path, 1024)
            assert observed == brute(g, query, d.path)
            if any(i < 0 for i in d.path) and query.premises:
                if observed:
                    assert inherited(g, query, d.path, 0) is None
            count += 1
            changed += int(not observed)
            break
    assert count >= 10 and changed >= 5
