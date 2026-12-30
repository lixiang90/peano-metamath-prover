"""Random typed substitutions, local permutations and subtree replacement.

There are no mathematical constants, operation names or statement skeletons
in the proposal distribution. All constructors are read from the input grammar.
"""

from collections import Counter, defaultdict
from dataclasses import dataclass
from random import Random

from .core import Claim, rename, size, tokens
from .frame import constructors, type_of


@dataclass(frozen=True)
class Proposal:
    source: str
    slot: str
    binds: str
    value: object
    fields: tuple
    origin: str
    mode: str

    def expand(self, lib):
        s = lib.rules_as_claims[self.source]
        m = {self.slot: self.value}
        fields = tuple((n, t) for n, t in s.types if n != self.slot)
        extra = tuple((n, t) for n, t in self.fields if n in set(tokens(self.value)))
        # Allocate one fresh external per possible target sort.
        out = tuple(
            (f"free{i}", out)
            for i, (out, old) in enumerate(lib.casts)
            if old == dict(s.types)[self.binds]
        )
        variables = (*fields, *extra, *out)
        # All parameters not exposed by the final theorem may act as local dummies.
        d = tuple(
            sorted(
                tuple(sorted((x, y)))
                for i, (x, t) in enumerate(fields)
                for y, b in variables[i + 1 :]
            )
        )
        return Claim(rename(s.goal, m), rename(s.facts, m), variables, d), out


class Sampler:
    def __init__(self, tools, seed, max_size=19):
        self.lib = tools.lib
        self.rng = Random(seed)
        self.stats = Counter()
        self.max_size = max_size
        self.grammar = defaultdict(list)
        self.signatures = {}
        for symbol, t, args in constructors(self.lib):
            self.grammar[t].append((symbol, args))
            self.signatures[symbol, t] = args
        self.sources = defaultdict(list)
        for n in sorted(self.lib.labels, key=self.lib.ref.get):
            q = self.lib.rules_as_claims[n]
            if not q.facts and q.words() <= max_size:
                self.sources[type_of(self.lib, dict(q.types), q.goal)].append(n)
        self.repeated = defaultdict(list)
        for sort, items in self.sources.items():
            for name in items:
                q = self.lib.rules_as_claims[name]
                counts = Counter(tokens(q.goal))
                for x, t0 in q.types:
                    choices = sorted({t0, *(u for u, v in self.lib.casts if v == t0)})
                    for t in choices:
                        if counts[x] >= 2 and any(a and set(a) == {t} for _, a in self.grammar[t]):
                            self.repeated[sort].append((name, x, t))
        self.grafts = defaultdict(list)
        for sort, items in self.sources.items():
            for name in items:
                q = self.lib.rules_as_claims[name]
                public = dict(q.types)
                if not all(
                    t in self.grammar or t in {t0 for _, t0 in self.lib.casts}
                    for t in public.values()
                ):
                    continue
                sites = defaultdict(list)

                def scan(node, expected, path):
                    if not isinstance(node, tuple):
                        sites[expected].append((path, (), node))
                        return
                    op = node[0]
                    if op in public:
                        types = self.lib.operators[public[op]][1]
                    else:
                        types = self.signatures[op, expected]
                    sites[expected].append((path, types, node))
                    for j, (v, t) in enumerate(zip(node[1:], types, strict=True)):
                        scan(v, t, (*path, j + 1))

                scan(q.goal, sort, ())
                for typ, entries in sites.items():
                    if len(entries) > 1 and any(
                        typ in a and len(a) > 1 for op, a in self.grammar[typ]
                    ):
                        self.grafts[sort].append((name, typ, tuple(entries)))
        self.jobs = []
        for n, v, p in tools.jobs:
            q = self.lib.rules_as_claims[n]
            for b, t in q.types:
                if b == v or tuple(sorted((b, v))) in q.distinct:
                    continue
                casts = [s for s, u in self.lib.casts if u == t]
                if casts:
                    self.jobs.append((n, v, b, t, tuple(casts)))
        self.seen = set()

    def draw(self, mode):
        if not self.jobs:
            return None
        rng = self.rng
        n, v, b, t, casts = rng.choice(self.jobs)
        target = dict(self.lib.rules_as_claims[n].types)[v]
        extra = {}

        def variable(sort):
            if sort == t or sort in casts:
                if rng.random() < 0.55:
                    return b
            k = f"p{sort}{rng.randrange(3)}"
            extra[k] = sort
            return k

        def grow(sort, budget, top=False):
            rules = [p for p in self.grammar[sort] if len(p[1]) < budget]
            if not rules or (not top and rng.random() < 0.46):
                return variable(sort)
            # Balance arity classes before sampling a constructor uniformly.
            arity = rng.choice(sorted(set(len(a) for _, a in rules)))
            op, args = rng.choice([r for r in rules if len(r[1]) == arity])
            if not args:
                return op
            budgets = [1] * len(args)
            for _ in range(budget - 1 - len(args)):
                budgets[rng.randrange(arity)] += 1
            return (op, *(grow(s, k) for s, k in zip(args, budgets, strict=True)))

        if mode == "graft":
            # Create another free input shared by more than one site. A new
            # port either wraps the whole old subtree, or changes its arity.
            from .core import accepts

            choices = [row for row in self.grafts[target] if row[1] in casts]
            if not choices:
                return None
            weights = [
                self.lib.rules_as_claims[name].words() ** (-1.5) for name, kind, nodes in choices
            ]
            origin, kind, sites = rng.choices(choices, weights)[0]
            q = self.lib.rules_as_claims[origin]
            public = dict(q.types)
            params = {}
            for x, s in q.types:
                if s in self.lib.operators:
                    params[x] = rng.choice(self.lib.atoms[s])
                else:
                    params[x] = f"input{len(params)}"
                    extra[params[x]] = kind if s == t else s
            more = "graft"
            extra[more] = kind
            filling = [x for x, s in extra.items() if s == kind]
            bind = rng.choice(filling)
            swaps = {}
            for path, args, node in rng.sample(sites, 2):
                ports = []
                for op, types in self.grammar[kind]:
                    for i, sort in enumerate(types):
                        if sort != kind:
                            continue
                        others = types[:i] + types[i + 1 :]
                        if others == (kind,):
                            ports.append((True, op, i))
                        if args and others == args:
                            ports.append((False, op, i))
                if not ports:
                    return None
                swaps[path] = rng.choice(ports)

            def graft(node, path=()):
                if isinstance(node, tuple):
                    result = (
                        params.get(node[0], node[0]),
                        *(graft(c, (*path, j + 1)) for j, c in enumerate(node[1:])),
                    )
                else:
                    result = params.get(node, node)
                if path in swaps:
                    outer, op, i = swaps[path]
                    fields = [result] if outer else list(result[1:])
                    fields.insert(i, more)
                    result = (op, *fields)
                return result

            value = rename(graft(q.goal), {bind: b})
            if not accepts(
                self.lib, dict(self.lib.rules_as_claims[n].types) | extra, value, target
            ):
                return None
        elif mode in ("wiring", "independent"):
            novel = mode == "independent"
            eligible = (
                [p for p in self.repeated[target] if p[2] in casts]
                if novel
                else self.repeated[target]
            )
            if not eligible:
                return None
            weights = [
                self.lib.rules_as_claims[name].words() ** (-3 if novel else -2)
                for name, x, s in eligible
            ]
            origin, chosen, kind = rng.choices(eligible, weights)[0]
            q = self.lib.rules_as_claims[origin]
            tv = dict(q.types)
            nodes = [
                (op, len(args)) for op, args in self.grammar[kind] if args and set(args) == {kind}
            ]
            terminals = [op for op, args in self.grammar[kind] if not args]
            # Each occurrence gets the same vertices but independent edge wiring.
            occurs = sum(x == chosen for x in tokens(q.goal))
            available = 1 + (self.max_size - q.words()) // occurs
            operators = []
            room = available - 1
            for _ in range(rng.randint(1, 4)):
                possible = [item for item in nodes if item[1] <= room]
                if not possible:
                    break
                op, d = rng.choice(possible)
                operators.append((op, d))
                room -= d
            if not operators:
                return None
            leaves = [
                rng.choice(terminals) if terminals and rng.random() < 0.14 else variable(kind)
                for _ in range(1 + sum(d - 1 for op, d in operators))
            ]
            if kind == t or kind in casts:
                leaves[rng.randrange(len(leaves))] = b
            if novel:
                # Do not accidentally identify two leaves: all receive fresh
                # parameters. Let the edge sampler sometimes preserve their order.
                leaves = [f"fresh{j}" for j in range(len(leaves))]
                leaves[rng.randrange(len(leaves))] = b
                extra.update((x, kind) for x in leaves if x != b)
                preserve = rng.randrange(2)

            def rewire():
                items = leaves.copy()
                agenda = operators.copy()
                rng.shuffle(agenda)
                for op, d in agenda:
                    if novel and preserve:
                        begin = rng.randrange(len(items) - d + 1)
                        items[begin : begin + d] = [(op, *items[begin : begin + d])]
                        continue
                    rng.shuffle(items)
                    items.append((op, *(items.pop() for _ in range(d))))
                assert len(items) == 1
                return items[0]

            names = {}
            for x, typ in q.types:
                if x == chosen:
                    continue
                if typ in self.lib.operators:
                    names[x] = rng.choice(self.lib.atoms[typ])
                else:
                    names[x] = variable(typ)

            def wire(u):
                if isinstance(u, tuple):
                    return tuple(wire(j) for j in u)
                return rewire() if u == chosen else names.get(u, u)

            value = wire(q.goal)
            from .core import accepts

            public = dict(self.lib.rules_as_claims[n].types) | extra
            if not accepts(self.lib, public, value, target):
                return None
        elif mode == "grammar":
            origin = ""
            value = grow(target, rng.randint(3, self.max_size), True)
        elif mode in ("shuffle", "mutation"):
            if not self.sources[target]:
                return None
            origin = rng.choice(self.sources[target])
            q = self.lib.rules_as_claims[origin]
            tv = dict(q.types)
            names = {}

            def perturb(node, sort, top=False):
                if not top and mode == "mutation" and rng.random() < 0.17:
                    return grow(sort, rng.randint(1, 6))
                if not isinstance(node, tuple):
                    if node in tv:
                        typ = tv[node]
                        if node not in names:
                            names[node] = variable(typ)
                        return names[node]
                    return node
                op = node[0]
                if op in tv:
                    kind = tv[op]
                    if op not in names:
                        names[op] = rng.choice(self.lib.atoms[kind])
                    op = names[op]
                args = self.signatures[op, sort]
                args_by_type = defaultdict(list)
                for y, s in zip(node[1:], args, strict=True):
                    args_by_type[s].append(perturb(y, s))
                for options in args_by_type.values():
                    rng.shuffle(options)
                return (op, *(args_by_type[s].pop() for s in args))

            value = perturb(q.goal, target, True)
        else:
            raise ValueError("unknown sampling distribution")
        if b not in set(tokens(value)) or size(value) > self.max_size:
            return None
        return Proposal(n, v, b, value, tuple(sorted(extra.items())), origin, mode)

    def sample(self, attempts, modes):
        for i in range(attempts):
            m = self.rng.choice(modes)
            self.stats["attempts"] += 1
            self.stats[m + "_draw"] += 1
            proposal = self.draw(m)
            if proposal is None:
                self.stats["ineligible"] += 1
                continue
            self.stats["eligible"] += 1
            q, _ = proposal.expand(self.lib)
            h = q.canonical()[0]
            if h in self.seen:
                self.stats["repeat"] += 1
                continue
            self.seen.add(h)
            self.stats[m + "_unique"] += 1
            yield i, proposal
