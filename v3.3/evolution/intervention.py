"""Exact randomized-slate measurements with no human theorem targets.

Every local comparison enumerates a power set, including both extremes.
Success, work, interference, and interactions are measured after searching
from the public target. No action from the generated witness is passed in.
"""

from collections import Counter
from dataclasses import asdict
from math import comb
from time import process_time

from .decks import Design, public_trace, restore, trajectories
from .ledger import key, stop
from .proof import Derivation, Packet, extra
from .search import Budget, Solver


def game(utilities):
    """Exact Shapley values and pairwise Shapley interaction indices."""
    n = len(utilities)
    k = n.bit_length() - 1
    if 2**k != n or k < 1:
        raise ValueError("need a full powerset")
    value = []
    pair = []
    for i in range(k):
        left = 1 << i
        value.append(
            sum(
                (utilities[s | left] - utilities[s]) / (k * comb(k - 1, s.bit_count()))
                for s in range(n)
                if not s & left
            )
        )
        for j in range(i + 1, k):
            right = 1 << j
            both = left | right
            pair.append(
                sum(
                    (utilities[s | both] - utilities[s | left] - utilities[s | right] + utilities[s])
                    / ((k - 1) * comb(k - 2, s.bit_count()))
                    for s in range(n)
                    if not s & both
                )
            )
    if abs(sum(value) - utilities[-1] + utilities[0]) > 1e-7:
        raise ValueError("bad allocation")
    return value, pair


def policy_budget(cfg):
    return Budget(cfg.expansions, cfg.tests, cfg.width)


def play(solver, query, prior, k, budget, *, collapse=True):
    paths = {}
    answers = [None] * (1 << k)
    known = (1 << prior) - 1
    for group in range(1 << k):
        if answers[group] is not None:
            continue
        touched = [0]
        ans = solver.solve(query, budget, known | (group << prior), touched=touched)
        if ans.path:
            action = paths.setdefault(ans.path, len(paths))
            for idx in ans.path:
                if idx >= solver.n + prior and not group & (1 << (idx - solver.n - prior)):
                    raise ValueError("used a withdrawn item")
        else:
            action = -1
        outcome = (action, ans.expanded, ans.tested)
        answers[group] = outcome
        if collapse:
            # Every pending goal considered for expansion records all actions
            # compatible with the index, BEFORE masking. Subsets that agree
            # on every one of these choices have the identical deterministic
            # search trace, including costs and failure. No candidate scoring
            # or global statistic of active rules is used during collection.
            for other in range(group + 1, 1 << k):
                if not (other ^ group) & (touched[0] >> prior):
                    if answers[other] is not None and answers[other] != outcome:
                        raise ValueError("inconsistent equivalent trace")
                    answers[other] = outcome
    return dict(paths=list(paths), responses=answers)


def summarize_one(record):
    solved = [int(row[0] >= 0) for row in record["responses"]]
    n = len(solved)
    k = n.bit_length() - 1
    both = 0
    backups = 0
    at_least_two = 0
    if solved[-1] and not solved[0]:
        positives = sum(solved[1 << i] for i in range(k))
        at_least_two = int(positives == 0)
        for i in range(k):
            for j in range(i):
                a, b = 1 << i, 1 << j
                if solved[a | b] and not solved[a] and not solved[b]:
                    both += 1
                if solved[a | b] and solved[a] and solved[b]:
                    backups += 1
    v, pair = game(solved)
    return Counter(
        probes=1,
        queries=n,
        base=solved[0],
        all=solved[-1],
        gains=solved[-1] * (1 - solved[0]),
        losses=solved[0] * (1 - solved[-1]),
        changes=int(max(solved) != min(solved)),
        marginal=int(any(abs(x) > 1e-7 for x in v)),
        tested=sum(x[2] for x in record["responses"]),
        expanded=sum(x[1] for x in record["responses"]),
        interaction=int(any(abs(x) > 1e-7 for x in pair)),
        complement=int(both > 0),
        redundant=int(backups > 0),
        needs_multiple=at_least_two,
        successes=sum(solved),
        distinct=len(record["paths"]),
    )


def collect(g, seed, cfg, feedback=None):
    start = process_time()
    traces = list(trajectories(g, seed, cfg))
    if feedback is not None:
        feedback.prepare(g, traces, seed, cfg)
    generated = process_time() - start
    budget = policy_budget(cfg)
    totals = {"background": Counter(), "extension": Counter()}
    all_results = []
    for turn in traces:
        turn_results = []
        proposal = [turn["pool"][i] for i in turn["chosen"]]
        for w in turn["windows"]:
            prior = turn["history"] + w["common"]
            solver = (
                Solver(g, [x.q for x in prior + proposal])
                if feedback is None
                else feedback.solver(g, prior + proposal)
            )
            results = []
            for source, goal in w["batch"]:
                stop()
                row = play(solver, goal.q, len(prior), cfg.size, budget)
                totals[source].update(summarize_one(row))
                results.append(row)
            turn_results.append(results)
        all_results.append(turn_results)
    cpu = process_time() - start
    data = dict(
        seed=seed,
        config=asdict(cfg),
        base=g.info["sha"],
        trace=public_trace(traces),
        outcomes=all_results,
        totals=totals,
    )
    if feedback is not None:
        data["feedback"] = feedback.plan
    return data, dict(generation_cpu=generated, search_cpu=cpu - generated)


def proof_set(data, g, base):
    """Validate calls at their exact historical positions and emit once per distinct path."""
    cfg = Design(**data["config"])
    if data["base"] != g.info["sha"]:
        raise ValueError("wrong axioms")
    packet = Packet(base, g)
    totals = {"background": Counter(), "extension": Counter()}
    catalog = list(packet.db)
    count = 0
    for r, answers in zip(restore(data["trace"]), data["outcomes"], strict=True):
        stop()
        count += 1
        if len(r["chosen"]) != cfg.size or len(r["keep"]) != cfg.keep or len(answers) != cfg.future:
            raise ValueError("different cardinality")
        packet.db = catalog.copy()
        if len(packet.db) != len(g.blueprints) + len(r["history"]):
            raise ValueError("wrong generation")
        pool = []
        for item in r["pool"]:
            label = packet.append(item)
            pool.append(extra(item.q, label))
        blocked = {x.q.tag() for x in r["pool"]}
        if len(blocked) != len(pool):
            raise ValueError("candidate repeated")
        for w, batch in zip(r["windows"], answers, strict=True):
            packet.db = catalog.copy()
            for item in w["common"]:
                if item.q.tag() in blocked:
                    raise ValueError("leaked future rule")
                packet.append(item, True)
            boundary = len(packet.db)
            packet.db.extend(pool[i] for i in r["chosen"])
            for (source, witness), response in zip(w["batch"], batch, strict=True):
                tag = witness.q.tag()
                if tag in blocked:
                    raise ValueError("probe already public")
                blocked.add(tag)
                if (source == "extension") != any(i >= boundary for i in witness.path):
                    raise ValueError("different probe distribution")
                packet.append(witness)
                if len(response["responses"]) != 1 << cfg.size:
                    raise ValueError("incomplete intervention")
                paths = response["paths"]
                actual = set()
                for mask, (idx, exp, tries) in enumerate(response["responses"]):
                    if not (
                        -1 <= idx < len(paths) and 0 <= exp <= cfg.expansions and 0 <= tries <= cfg.tests
                    ):
                        raise ValueError("bad search receipt")
                    if idx >= 0:
                        actual.add(idx)
                        if any(i >= boundary and not (mask >> (i - boundary)) & 1 for i in paths[idx]):
                            raise ValueError("action absent from this subset")
                if actual != set(range(len(paths))):
                    raise ValueError("unused proof")
                for path in paths:
                    packet.append(Derivation(witness.q, tuple(path)))
                totals[source].update(summarize_one(response))
        catalog.extend(pool[i] for i in r["keep"])
    if totals != data["totals"] or count != cfg.rounds:
        raise ValueError("wrong summary")
    return packet


def identity(data):
    summary = (data["seed"], data["base"], data["config"])
    return key((*summary, data["feedback"])) if "feedback" in data else key(summary)
