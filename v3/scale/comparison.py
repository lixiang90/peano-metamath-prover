"""Paired graph-seed inference for verified solutions. The resample unit is a
source seed, shared across libraries, kinds and arms, never a single proof.
"""

import numpy as np


def percentage(x):
    return round(100 * float(x), 5)


def paired(seeds, outcomes, policy, baselines, plan):
    """A fixed comparator, each individual comparison and the resampled best.

    Re-selecting the strongest control in each draw also addresses the case
    where two methods have almost the same measured accuracy. Exclude retry
    budgets, neural variants and per-question oracles from the control set.
    """
    if not baselines or policy in baselines or len(set(baselines)) != len(baselines):
        raise ValueError("need distinct, training-free controls")
    keys = [policy, *baselines]
    if not seeds or any(
        len(outcomes[k]) != len(seeds) or any(type(x) is not bool for x in outcomes[k])
        for k in keys
    ):
        raise ValueError("expected paired binary outcomes")
    flags = np.array([outcomes[k] for k in keys], dtype=np.int64).T
    clusters, membership = np.unique(seeds, return_inverse=True)
    g = len(clusters)
    if g < 2:
        raise ValueError("not enough seeds")
    summary = np.zeros((g, len(keys) + 1), dtype=np.int64)
    np.add.at(summary[:, 0], membership, 1)
    np.add.at(summary[:, 1:], membership, flags)
    rng = np.random.default_rng(plan["bootstrap_seed"])
    draws = plan["bootstrap_replicates"]
    sampled = []
    for i in range(0, draws, 256):
        idx = rng.integers(0, g, size=(min(256, draws - i), g))
        groups = summary[idx].sum(1)
        sampled.append(groups[:, 1:] / groups[:, :1])
    rates = np.vstack(sampled)
    delta = rates[:, 0:1] - rates[:, 1:]
    tail = (1 - plan.get("confidence", 0.95)) / 2

    def interval(x):
        return list(map(percentage, np.quantile(x, [tail, 1 - tail])))

    hits = flags.sum(0)
    result = {}
    for j, method in enumerate(baselines, 1):
        improve = int((flags[:, 0] > flags[:, j]).sum())
        regress = int((flags[:, 0] < flags[:, j]).sum())
        result[method] = {
            "wins": int(hits[j]),
            "policy_only": improve,
            "control_only": regress,
            "both": int(hits[0]) - improve,
            "neither": len(seeds) - int(hits[0]) - regress,
            "difference_pp": percentage((improve - regress) / len(seeds)),
            "ci_pp": interval(delta[:, j - 1]),
        }
    best = max(baselines, key=lambda k: result[k]["wins"])
    vs_best = interval(delta.min(1))
    return {
        "n": len(seeds),
        "clusters": g,
        "bootstrap_seed": plan["bootstrap_seed"],
        "replicates": draws,
        "policy": policy,
        "wins": int(hits[0]),
        "rate_pct": percentage(hits[0] / len(seeds)),
        "ci_pct": interval(rates[:, 0]),
        "best_fixed": best,
        "best_ties": [
            k for k in baselines if result[k]["wins"] == result[best]["wins"]
        ],
        "vs_best": result[best],
        "reselected_best_ci_pp": vs_best,
        "comparisons": result,
        "all_controls_union": int(flags[:, 1:].any(1).sum()),
        "policy_beyond_union": int((flags[:, 0] & ~flags[:, 1:].any(1)).sum()),
    }
