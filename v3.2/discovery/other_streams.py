"""Out-of-mechanism typed mutations, without a behavior table or oracle."""

from dataclasses import asdict

from .cascade import expose
from .core import Claim, size
from .mutate import Sampler
from .records import check_time

MODES = ("grammar", "shuffle", "mutation", "wiring", "independent", "graft")


def sample_cases(ag, a, seed):
    if a.generator == "shuffled":
        from .behavior import sample

        a.shuffle_pairs = True
        details, rows = sample(ag, a, seed)
        rows.sort(key=lambda row: Claim.read(row["q"]).words())
        return details, rows
    if a.generator != "mixed":
        raise ValueError("unknown mechanism")
    sampler = Sampler(ag.tools, seed, max(a.width, 19))
    valid = {}
    for j, item in sampler.sample(a.samples, MODES):
        check_time()
        if size(item.value) > a.width:
            continue
        result = expose(ag, item)
        if not result:
            continue
        q = result[0]
        k = q.identity()
        valid.setdefault(k, dict(seed=seed, index=j, id=k, q=q.public(), source=asdict(item)))
        if len(valid) >= a.limit:
            break
    rows = list(valid.values())
    if hasattr(a, "proposal"):
        # In an exploration arm the reference policy is a short-first prefix.
        # The external panel shuffles its stream instead.
        rows.sort(key=lambda row: Claim.read(row["q"]).words())
    return [dict(sampler.stats, visible=len(rows))], rows
