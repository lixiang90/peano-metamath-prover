"""Post hoc paired comparison with extra expansion budgets for all hand controls.

No new inference and no change to the primary success criterion. Each larger-
budget result must be from the same public input and the same frozen trial.
"""

import argparse
from pathlib import Path
from v3.generic.study import save
from v3.generic.transfer import read

from .comparison import paired
from .outcomes import results, source
from .trial import HERE, fingerprint, load_lock


def compare(rows, model, controls, config):
    if len(model) != len(rows) or any(
        len(arm) != len(rows) for arm in controls.values()
    ):
        raise ValueError("incomplete paired outcomes")
    seeds = [r["seed"] for r in rows]
    successes = {"model": [bool(m.get("proof")) for m in model]}
    for name, arm in controls.items():
        successes[name] = [bool(v.get("proof")) for v in arm]
    union = [any(successes[k][i] for k in controls) for i in range(len(rows))]
    uncertain = [
        any("overflow" in arm[i] for arm in controls.values()) for i in range(len(rows))
    ]
    # Give an optimistic win even to a control whose invalid step overflowed.
    generous = [a or b for a, b in zip(union, uncertain, strict=True)]
    merged = dict(model=successes["model"], union=union, generous=generous)
    pooled = paired(seeds, merged, "model", ["union", "generous"], config)
    individual = paired(seeds, successes, "model", list(controls), config)
    return dict(
        individual=individual,
        union=pooled["comparisons"]["union"],
        overflows=sum(uncertain),
        optimistic=pooled["comparisons"]["generous"],
    )


def evaluate(root, track):
    files = HERE.parent / track
    lock = load_lock(root, files / "frozen.json")
    spec = lock["spec"]
    primary, extra = [spec["panels"][tag] for tag in ("primary", "extra")]
    if primary["split"] != extra["split"] or primary["split"] != "test":
        raise ValueError("different inputs")
    items = source(root, "test", track == "rewrites")
    main, _, _ = results(root, lock, "primary", items)
    large, _, control = results(root, lock, "extra", items)
    model = spec["policy_model"] + "." + primary["policy"]
    groups = {}
    for panel in ["main", "all"] if track == "scale" else ["all"]:
        ids = [i for i, q in enumerate(items) if panel == "all" or q["panel"] == panel]

        def cut(values):
            return [values[i] for i in ids]

        report = compare(
            cut(items),
            cut(main[model]),
            {k: cut(large[k]) for k in control},
            read(files / "protocol.json"),
        )
        groups[panel] = report
        print(
            track,
            panel,
            report["individual"]["wins"],
            report["individual"]["best_fixed"],
            report["individual"]["vs_best"]["wins"],
            report["union"],
            flush=True,
        )
    return dict(
        lock=fingerprint(files / "frozen.json"),
        policy=model,
        model_cap=primary["cap"],
        control_cap=extra["cap"],
        control_count=len(control),
        groups=groups,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("dest", type=Path)
    a = p.parse_args()
    save(
        a.dest,
        dict(
            scale=evaluate(a.root, "scale"),
            rewrites=evaluate(a.root / "ring", "rewrites"),
        ),
    )
