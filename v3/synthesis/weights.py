"""Allocate per-problem loss weights on the training split using only two margins."""

from collections import Counter


def joint_weights(cases, *, cap=1/3, floor=.5, ceiling=3.0):
    """Project unit weights onto the constraints via Dykstra's algorithm.

    Each (technique, goal) cell uses one weight, so the iterative part does not
    grow with the number of examples. Minimize squared weight changes at fixed
    total mass. Report an infeasible or unconverged run instead of relaxing caps.
    """
    if not (0 < floor <= 1 <= ceiling and 0 < cap <= 1):
        raise ValueError("invalid bounds")
    if any(r["split"] != "train" for r in cases):
        raise ValueError("weights must be fitted on train only")
    if not cases:
        return {}
    n = len(cases)
    cells = [(r["technique"], r["goal"]) for r in cases]
    counts = Counter(cells)
    keys = sorted(counts)
    # First the fixed total, then one half-space for each margin.
    groups = [keys]
    for axis in (0, 1):
        groups.extend([[k for k in keys if k[axis] == label] for label in sorted({k[axis] for k in keys})])
    sizes = [sum(counts[k] for k in g) for g in groups]
    shift = [0.0]*len(groups)
    clipped = dict.fromkeys(keys, 0.0)
    w = dict.fromkeys(keys, 1.0)
    for _ in range(3000):
        prev = w.copy()
        for i, g in enumerate(groups):
            total = sum(counts[k]*w[k] for k in g)
            projected = shift[i] + (total - (n*cap if i else n))/sizes[i]
            if i:
                projected = max(0.0, projected)
            for k in g:
                w[k] += shift[i] - projected
            shift[i] = projected
        for k in keys:
            before = w[k] + clipped[k]
            w[k] = min(ceiling, max(floor, before))
            clipped[k] = before - w[k]
        if max(abs(w[k]-prev[k]) for k in keys) < 1e-12:
            margins = [sum(counts[k]*w[k] for k in g) for g in groups]
            if abs(margins[0]-n) < 1e-8 and max(margins[1:]) <= cap*n + 1e-8:
                return {r["id"]: round(w[k], 10) for r, k in zip(cases, cells)}
    return None


def concentration(train, weights):
    if not train or not weights:
        return None
    mass = sum(weights.values())
    result = {"effective_cases": round(mass**2/sum(w*w for w in weights.values()), 2),
              "weight_range": [round(min(weights.values()), 4), round(max(weights.values()), 4)]}
    for key in ("technique", "goal"):
        counts = Counter()
        for r in train:
            counts[r[key]] += weights[r["id"]]
        result[key] = {k: round(v/mass, 5) for k, v in counts.items()}
    return result


def compare(train):
    counts = Counter(r["technique"] for r in train)
    by_method = {r["id"]: len(train)/(len(counts)*counts[r["technique"]]) for r in train}
    joint = joint_weights(train)
    return joint, {"train_cases": len(train), "equal": concentration(train, {r["id"]: 1 for r in train}),
                   "inverse_method": concentration(train, by_method), "joint": concentration(train, joint)}
