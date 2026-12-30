"""Controls independent of any scored benchmark."""

from collections import Counter
from dataclasses import replace
from types import SimpleNamespace

import pytest

from discovery.balance import locate
from discovery.compass import priority, utility
from discovery.contest import make_jobs
from discovery.horizon import World, rank, select
from discovery.records import checksum, dump, write
from discovery.panels import exposure
from discovery.surface import undirected
from discovery.trajectory_audit import amounts, counting
from discovery.truncation import choices, prefix_stats
from discovery.core import Claim


def row(n):
    v = "x"
    t = v
    for _ in range(n):
        t = ("f", t)
    q = Claim(("R", t, ("g", v)), (), ((v, "K"),)).canonical()[0]
    return dict(id=q.identity(), q=q.public(), steps=["p"], mode="structural")


def test_coverage_and_reversal_are_parameter_free():
    r = [row(i) for i in range(4)]
    src = Claim.read(r[0]["q"])
    lhs = replace(src, goal=(src.goal[0], src.goal[2], src.goal[1])).canonical()[0]
    assert undirected(lhs) == undirected(src)
    reverse = dict(r[0], q=lhs.public(), id=lhs.identity())
    items = [r[0], reverse, *r[1:]]
    w = World("check", 3500000, budget=3, proposal="reverse")
    assert not w.needs_model()
    assert select([items], w, w.seed, {}) == r[:3]
    v = replace(w, proposal="coverage", screening="coverage")
    scores = {z["id"]: k / 5 for k, z in enumerate(items)}
    assert not v.needs_model()
    assert select([items], v, w.seed, scores) == r[1:][::-1]
    assert rank(r, v, w.seed, scores) == ["closed." + u["id"] for u in r[::-1]]
    with pytest.raises(ValueError):
        replace(v, config="forbidden", proposal="needed")


def test_proposal_and_admission_use_different_conditional_values():
    pred = [0.25, 0.9, 0.7, 0.3, 0.8, 0.2, 0.6, 0.5, 0.1, 0.5]
    assert utility(pred, "cited") == pytest.approx(0.8)
    assert priority(row(2), pred, "cited", True) == pytest.approx(0.2)
    assert priority(row(2), pred, "cited", False) == pytest.approx(0.8)
    assert priority(row(2), pred, "coverage", True) == pred
    assert priority(row(2), pred, "immediate", True) == 0.25


def test_grouped_budgets_only_allow_registered_sensitivity(tmp_path, monkeypatch):
    from discovery import contest

    a = SimpleNamespace(
        runs=[tmp_path], arms=None, paired=True, wide_arm="wide", generations=None, no_origin=False
    )
    base = World(
        "f00_short", 3700000, generations=1, budget=36, search_limit=12000, screen_limit=600
    )
    bigger = replace(base, name="f00_wide", budget=54, search_limit=18000, screen_limit=900)
    pool = {}
    for spec in (base, bigger):
        f = tmp_path / spec.name
        f.mkdir()
        (f / "world.json").touch()
        pool[f] = dict(spec=spec.public(), origin="pa", rounds=[dict(output="start")])
    monkeypatch.setattr(contest, "read_world", lambda folder: pool[folder])
    args = (a, dict(origin="pa"), [dict(group=0)])
    assert len(make_jobs(*args)) == 3
    pool[tmp_path / bigger.name]["spec"]["search_limit"] = 18003
    with pytest.raises(ValueError, match="unequal"):
        make_jobs(*args)
    pool[tmp_path / bigger.name]["spec"]["search_limit"] = 18000
    pool[tmp_path / bigger.name]["spec"]["proposal"] = "random"
    with pytest.raises(ValueError, match="heuristic"):
        make_jobs(*args)


def test_cut_prefix_respects_admission_and_completed_generation():
    def gen(j, n, c):
        return dict(
            generation=j,
            kept=[str(i) for i in range(n)],
            seconds=dict(
                cpu_infer=0, cpu_generate=0, cpu_solve=c, cpu_screen=0, cpu_without_checks=c
            ),
        )

    sh = prefix_stats([gen(1, 2, 5), gen(2, 1, 4), gen(3, 0, 6)])
    model = prefix_stats([gen(1, 4, 12), gen(2, 1, 4), gen(3, 2, 2)])
    cuts = choices(dict(short=sh, value=model))
    assert (cuts["max_count"], cuts["max_cpu"]) == (3, 15)
    assert cuts["decisions"]["value"]["cpu"] == dict(count=4, generation=1, cpu=12)
    assert cuts["decisions"]["short"]["cpu"] == dict(count=3, generation=3, cpu=15)
    assert cuts["decisions"]["value"]["count"] == dict(count=3, generation=1, cpu=12)
    assert choices(dict(short=sh[:1], value=model))["decisions"]["value"]["cpu"] == model[0]
    broken = gen(1, 3, 5)
    broken["seconds"]["cpu_screen"] = 2
    with pytest.raises(ValueError):
        prefix_stats([broken])


def test_goal_filter_never_uses_private_oracle_and_rejects_modified_sources(tmp_path):
    source = tmp_path / "exposed"
    source.mkdir()
    q = row(2)
    dump(source / "stream.jsonl.gz", [q])
    write(source / "draw.json", dict(stream=checksum(source / "stream.jsonl.gz")))
    write(source / "witnesses.jsonl.gz", dict(not_a_public_record=True))
    seen, _ = exposure([source])
    assert seen == {undirected(Claim.read(q["q"]))}
    dump(source / "stream.jsonl.gz", [row(3)])
    with pytest.raises(ValueError, match="altered"):
        exposure([source])


def test_budget_records_real_draws_and_rejects_overrun():
    s = World("a", 3700000, generator="mixed", samples=4800, search_limit=7, screen_limit=5)
    x = dict(
        search={"queries": 4, "pops": 2, "finite_nodes": 1},
        screening={"queries": 1, "finite_nodes": 3, "charts": 3},
        reports=[[{"attempts": 214}]],
        kept=[],
        committed=3,
        attempted=2,
        search_cut=True,
        outcomes={"budget": 1},
        solved=0,
        trials=3,
        hypotheses=12,
        added_bytes=0,
        screen_cut=False,
        seconds=dict(verify_proposals=0, verify_snapshot_and_log=0),
    )
    c = Counter()
    amounts(x, s, c)
    assert (c["search"], c["screen"], c["draws"], c["draw_cap"], c["finished"]) == (
        7,
        4,
        214,
        4800,
        1,
    )
    with pytest.raises(ValueError, match="limit"):
        amounts(x, replace(s, search_limit=6), Counter())
    with pytest.raises(ValueError, match="budget"):
        amounts(x, replace(s, generator="behavior"), Counter())


def test_data_relocation_does_not_read_original_root(tmp_path):
    assert (
        locate({"world": r"outputs\x\main0\f01_short"}, tmp_path)
        == tmp_path / "main0" / "f01_short"
    )
    with pytest.raises(ValueError):
        locate({"world": "../../outside"}, tmp_path)


def test_class_concentration():
    empty = counting(Counter())
    assert empty["unique"] == 0 and empty["effective"] == 0
    uniform = counting(Counter(a=5, b=5))
    assert uniform["inverse"] == 2
    assert uniform["effective"] == pytest.approx(2)
    assert counting(Counter(a=9, b=1))["effective"] < 2


def test_budget_exhaustion_is_not_a_negative_label_or_reuse_opportunity():
    from discovery.delayed import credit
    from discovery.time_data import returns

    a, b, c = row(1), row(2), row(3)
    n = "closed." + a["id"]
    b.update(mode="budget", steps=[], admitted=False, mature=False, returns=None)
    c.update(steps=[n])
    turns = [
        dict(seed=3500000, generation=1, records=[a], kept=[n]),
        dict(seed=3500001, generation=2, records=[b, c], kept=[]),
        dict(seed=3500002, generation=3, records=[], kept=[]),
    ]
    _, _, future, _, _ = credit(turns, 2)
    assert future[n][0]["opportunities"] == 1
    y, _ = returns(b, None)
    assert all(v < 0 for v in y)


def test_empirical_lookup_uses_only_training_events():
    import numpy as np
    from discovery.context_audit import empirical, concordance

    train = np.array([True, True, True, False, False])
    ids = np.array(["a", "b", "a", "b", "c"])
    t = np.array([0.0, 0.0, 1.0, 1.0, 0.0])
    p = empirical(ids, t, train)
    assert p[3] == pytest.approx(1 / 6)
    assert p[4] == pytest.approx(1 / 3)
    assert np.array_equal(p, empirical(ids, np.where(train, t, 1 - t), train))
    groups = {"group": [0, 2]}
    result = concordance({"same": p}, t, groups, np.arange(len(p)), True)
    assert result["methods"]["same"]["ties"] == 1
    assert result["methods"]["same"]["accuracy"] == 0.5


def test_one_target_cannot_count_twice_when_two_proof_actions_are_needed(tmp_path):
    from discovery.postcredit import verify_lag
    from discovery.delayed import credit

    a, b, c = row(1), row(2), row(3)
    names = ["closed." + x["id"] for x in (a, b)]
    c["steps"] = names
    turns = [
        dict(seed=3500000, generation=1, records=[a, b], kept=names),
        dict(seed=3500001, generation=2, records=[c], kept=[]),
        dict(seed=3500002, generation=3, records=[], kept=[]),
    ]
    _, flags, _, _, _ = credit(turns, 2)
    for g in turns:
        for u in g["records"]:
            u.update(flags[g["generation"], u["id"]])
    ledger = [
        dict(g=2, hidden=n, target=c["id"], lag=1, cited=True, audit=False, original=2, steps=[])
        for n in names
    ]
    file = tmp_path / "without.jsonl.gz"
    dump(file, ledger)
    counts, critical, touched, proved = verify_lag(turns, tmp_path)
    assert critical == touched == {(2, c["id"])}
    assert proved == {(1, a["id"]), (1, b["id"]), (2, c["id"])}
    assert sum(v[0]["needed"] for v in counts.values()) == 2
    dump(file, ledger[:1])
    with pytest.raises(ValueError, match="all observed"):
        verify_lag(turns, tmp_path)


def test_symbol_and_shape_novelty_are_independent_and_keep_the_primary_denominator():
    from discovery.transfer_audit import classify, grammar
    from discovery.time_data import skeleton

    q = Claim.read(row(1)["q"])
    other = replace(q, goal=("T", *q.goal[1:]))
    known = grammar(q)
    shapes = {skeleton(q)}
    assert classify(q, known, shapes) == ("seen_vocabulary", "seen_shape")
    assert classify(other, known, shapes) == ("new_vocabulary", "seen_shape")
    assert classify(Claim.read(row(3)["q"]), known, shapes) == ("seen_vocabulary", "new_shape")


def test_case_selection_preserves_both_directions():
    from discovery.casebook import pick

    sample = dict(
        arm="value",
        seed=3,
        mechanism="mixed",
        initial=False,
        depth=2,
        new_formula=False,
        words=4,
        steps=8,
        id="x",
    )
    examples = [sample, dict(sample, arm="short"), dict(sample, id="y", depth=3)]
    result = dict(pick(examples))
    assert result["mixed", "short"]["id"] == "x"
    assert result["mixed", "value"]["id"] == "y"


def test_identity_average_uses_only_observed_fit_targets():
    import numpy as np
    from discovery.lookup import column

    ids = np.array(["a", "a", "b", "b", "c", "held"])
    mask = np.array([True, True, True, True, True, False])
    labels = np.array([0, 1, 1, -1, -1, 0.9])
    result = column(labels, ids, mask)
    assert result["count"] == 3
    assert result["mean"] == pytest.approx(2 / 3)
    assert result["rates"] == pytest.approx({"a": 5 / 9, "b": 5 / 6})
    labels[-1] = 0.0
    assert column(labels, ids, mask) == result
    with pytest.raises(ValueError):
        column(np.full(6, -1), ids, mask)
    with pytest.raises(ValueError):
        column(labels, ids[:-1], mask)


def test_history_lookup_recognizes_swapped_goals_and_unknowns(tmp_path):
    from discovery.lookup import Table

    q = Claim.read(row(1)["q"])
    reverse = replace(q, goal=("R", q.goal[2], q.goal[1])).canonical()[0]
    claim = dict(id=reverse.identity(), q=reverse.public())
    file = tmp_path / "averages.json"
    write(
        file,
        dict(
            source="fit",
            targets=["structural", "cited", "usage"],
            stats=[dict(mean=0.2, rates={undirected(q): p}) for p in (0.4, 0.6, 0.9)],
        ),
    )
    write(tmp_path / "model.json", dict(kind="empirical", training="fit", sha=checksum(file)))
    result = Table(tmp_path).score(None, [claim, row(4)])
    assert result[claim["id"]][:3] == [0.4, 0.6, 0.9]
    assert result[row(4)["id"]][:3] == [0.2] * 3
    write(file, {})
    with pytest.raises(ValueError):
        Table(tmp_path)


def test_backward_subsumption_follows_actual_admission_order():
    from discovery.backward_check import candidate_pairs

    q = Claim.read(row(1)["q"])
    v = q.types[0][0]
    general = replace(q, goal=("R", v, ("g", v)))
    special = replace(q, goal=("R", ("f", v), ("g", ("f", v))))
    old = ("a", 1, dict(q=special.public()))
    new = ("b", 1, dict(q=general.public()))
    inconsistent = ("c", 2, dict(q=q.public()))
    assert [t[:4] for t in candidate_pairs([old, new])] == [("a", 1, "b", 1)]
    assert not list(candidate_pairs([new, old]))
    assert not list(candidate_pairs([inconsistent, new]))


def test_continuation_changes_only_the_number_of_generations():
    from discovery.continuation import continuation

    a = World("parent_value", 3700100, generations=4, proposal="cited", config="value")
    b = replace(a, generations=6)
    assert continuation(a.public(), b.public()) == b
    for change in (
        dict(seed=a.seed + 2),
        dict(generations=7),
        dict(budget=a.budget + 1),
        dict(config="other"),
        dict(screening="cited"),
    ):
        with pytest.raises(ValueError):
            continuation(a.public(), replace(b, **change).public())


def test_delayed_censoring_and_early_prefix_do_not_change():
    from discovery.continuation import summarize

    seen = dict(
        name="x",
        generation=1,
        novel=False,
        family="x",
        late=False,
        returns=[dict(opportunities=3, cited=2, needed=2), {}],
    )
    new = dict(
        seen,
        name="y",
        generation=4,
        novel=True,
        family="y",
        late=True,
        returns=[dict(opportunities=2), dict(opportunities=3, cited=1, needed=1)],
    )

    def groups(**kwargs):
        return dict(worlds={k: {"1": kwargs} for k in ("short", "value")})

    rows = [
        dict(
            name=r["name"],
            statement=[],
            full_window=True,
            new_formula=r["novel"],
            generation=r["generation"],
        )
        for r in (seen, new)
    ]
    rows.append(dict(name="z", full_window=False))
    audit = dict(seeds=[1], **groups(discoveries=rows))
    original = groups(records=[seen])
    later = groups(records=[seen, new])
    stats = summarize(audit, later, original)["value"]
    assert stats["groups"]["all"]["admissions"] == 2
    assert stats["groups"]["next_unseen"]["needed"] == 1
    assert stats["groups"]["first"]["opportunities"] == 3
    assert stats["groups"]["all"]["families"] == 2
    assert len(stats["novel"]) == 1
    with pytest.raises(ValueError):
        summarize(audit, later, groups(records=[dict(seen, late=True)]))


def test_external_mask_counts_all_policies_and_original_library():
    from discovery.outside_credit import eligible, references

    one = {k: dict(direct=(k == "a")) for k in "abcd"}
    two = {k: dict(direct=(k == "b")) for k in "abcd"}
    anchor = {k: dict(direct=(k == "c")) for k in "abcd"}
    assert eligible(dict(short=one, value=one, extra=two), anchor) == ["d"]
    assert references(dict(steps=["old", "closed.a", "closed.a", "closed.b"])) == [
        "closed.a",
        "closed.b",
    ]
    with pytest.raises(ValueError):
        eligible(dict(short=one, value={}), anchor)


def test_replay_receipts_cannot_use_the_removed_action_or_skip_pairs():
    from discovery.outside_credit import verify_rows

    cases = [
        dict(
            target=dict(id="i", mechanism="mixed"),
            steps=["closed.a", "closed.b"],
            use=["closed.a", "closed.b"],
            exclusive=True,
        )
    ]
    a = dict(
        target="i",
        hidden="closed.a",
        mode="mixed",
        original=2,
        exclusive=True,
        steps=["base"],
        cert="p",
    )
    b = dict(a, hidden="closed.b")
    assert verify_rows(cases, [a, b]) == 1
    assert verify_rows(cases, [a, dict(b, steps=[], cert=None)]) == 1
    for records in (
        [a],
        [a, a],
        [a, dict(b, steps=["closed.b"])],
        [a, dict(b, steps=["other"])],
        [a, dict(b, exclusive=False)],
        [a, dict(b, steps=[])],
    ):
        with pytest.raises(ValueError):
            verify_rows(cases, records)


def test_posthoc_forecast_pairs_do_not_cross_arms_generations_or_seeds():
    from discovery.external_forecast import scoring

    a = dict(
        words=6,
        variables=2,
        steps=2,
        name="a",
        arm="short",
        family="a",
        seed=1,
        generation=2,
        counts={"needed": 1},
        scores={"value": 0.8, "memory": 0.2},
    )
    b = dict(a, words=5, name="b", family="b", counts={}, scores={"value": 0.3, "memory": 0.2})
    metrics = scoring(
        [a, b, dict(a, arm="value"), dict(a, generation=1), dict(b, seed=3)], "needed"
    )
    assert metrics["pairs"]["groups"] == 1
    assert metrics["pairs"]["pairs"] == 1
    checks = metrics["pairs"]["methods"]
    assert checks["value"]["accuracy"] == 1
    assert checks["memory"]["accuracy"] == 0.5
    assert checks["short"]["accuracy"] == 0
    assert scoring([b], "needed")["auc"]["value"] is None


def test_sort_erasure_separates_restriction_and_consistent_substitution():
    from discovery.familiarity import Archive, erased

    q = Claim(("R", ("f", "x"), ("g", "x")), (), (("x", "term"),))
    hidden = Claim(("R", ("g", "y"), ("f", "y")), (), (("y", "variable"),))
    assert undirected(q) != undirected(hidden)
    assert erased(q) == erased(hidden)
    a = Archive([q])
    assert a.classify(q)[0] == "seen"
    assert a.classify(hidden)[0] == "sort_only"
    example = Claim(("R", ("f", ("h", "z")), ("g", ("h", "z"))), (), (("z", "V"),))
    assert a.classify(example)[0] == "instance"
    assert a.classify(replace(example, goal=("R", ("f", "z"), ("g", ("h", "z")))))[0] == "new"
    assert a.classify(replace(example, facts=(("P", "z"),)))[0] == "conditional"


def test_syntactic_contraction_requires_reversal_and_a_proper_subterm():
    from discovery.contractions import Compress, symmetric_heads

    fields = (("x", "sort"), ("y", "sort"))
    rules = dict(
        a=Claim(("R", "x", "y"), (("R", "y", "x"),), fields),
        b=Claim(("T", "x", "y"), (("T", "x", "y"),), fields),
        c=Claim(("U", "x", "y"), (("U", "y", "x"),), fields, (("x", "y"),)),
    )
    lib = SimpleNamespace(labels=tuple(rules), rules_as_claims=rules)
    assert symmetric_heads(lib) == {"R"}
    f = Compress([("n", "R", ("f", "x"), "x", dict(x="V"))])
    q = Claim(("R", ("f", ("f", "a")), ("g", ("f", "a"))), (), (("a", "V"),))
    assert f(q) == Claim(("R", "a", ("g", "a")), (), q.types).canonical()[0]
    assert f(f(q)) == f(q)
    with pytest.raises(ValueError):
        Compress([("bad", "R", ("g", "x"), ("f", "x"), dict(x="V"))])


def test_parallel_wall_uses_all_phases_but_only_whole_generations():
    from discovery.elapsed import phases, limit, PHASES

    def g(i, n, c):
        return dict(generation=i, kept=list(range(n)), seconds={k: c for k in PHASES})

    pair = {"short": phases([g(1, 2, 2), g(2, 3, 1)]), "value": phases([g(1, 3, 1), g(2, 6, 3)])}
    cap, decision = limit(pair)
    assert cap == 18.0
    assert decision["short"] == dict(count=5, elapsed=18.0, generation=2)
    assert decision["value"] == dict(count=3, elapsed=6.0, generation=1)
    with pytest.raises(ValueError):
        phases([g(1, 1, -1)])
    with pytest.raises(ValueError):
        limit(dict(short=pair["short"]))
