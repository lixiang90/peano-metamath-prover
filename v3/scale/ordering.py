"""Permute sibling subtrees using the public rule schema only."""


def binding_order(rule):
    """Bind hidden arguments as early as possible, preferring structured hypotheses."""
    known = {n.op for n in rule.conclusion.walk()} & rule.variable_types.keys()
    candidates = {}
    for i, h in enumerate(rule.hypotheses):
        words = [n.op for n in h.expr.args[0].walk()]
        names = set(words) & rule.variable_types.keys()
        candidates[i] = (
            names,
            sum(w not in rule.variable_types for w in words),
            len(words),
        )
    result = []
    while candidates:

        def score(i):
            names, constants, size = candidates[i]
            return (len(names - known), constants, len(names & known), size, -i)

        slot = max(candidates, key=score)
        result.append(slot)
        known.update(candidates.pop(slot)[0])
    return tuple(result)


def rearrange(program, orders, *, inverse=False):
    steps = iter(program)

    def visit():
        head = next(steps)
        if head.startswith("@"):
            return [head]
        perm = orders[head]
        sub = [visit() for _ in perm]
        if inverse:
            perm = sorted(range(len(perm)), key=perm.__getitem__)
        return [head, *(a for j in perm for a in sub[j])]

    tree = visit()
    if next(steps, None) is not None:
        raise ValueError("trailing proof")
    return tree
