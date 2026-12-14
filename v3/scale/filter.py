"""Reduce the neural observation while preserving every public premise for the kernel."""

from dataclasses import replace
from functools import lru_cache

from .hand import Buckets
from .permutation import permute


@lru_cache(maxsize=4)
def index(lib):
    return Buckets(lib)


def prepare(q, problem):
    candidates = index(problem.lib)
    keep, hide = [], []
    probes = {"checks": 0, "instances": 0}
    for i, fact in enumerate(problem.facts):
        state = replace(problem.root, goals=(fact,))
        for label in candidates.matches(fact, closed=True):
            if problem.lib.rules[label].d_constraints:
                continue
            probes["checks"] += 1
            if problem.apply(state, label) is not None:
                probes["instances"] += 1
                hide.append(i)
                break
        else:
            keep.append(i)
    order = keep + hide
    # Renumber the variables jointly. Slots used only by hidden facts occur last.
    all_obs = permute(q["observation"], order)
    small = dict(all_obs, premises=all_obs["premises"][: len(keep)])
    return dict(q, observation=all_obs), dict(q, observation=small), order, probes


def restore(row, order, omitted):
    for record in row["results"].values():
        record["hidden"] = omitted
        record["program"] = [
            f"@{order[int(a[1:])]}" if a.startswith("@") else a
            for a in record["program"]
        ]
