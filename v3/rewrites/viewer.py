"""Refresh the offline proof inspector from checked public theorem programs."""

import argparse
from collections import defaultdict
import json
from pathlib import Path

from v3.generic.transfer import read
from .bridge import propose
from .examples import exercises
from .generate import public
from .terms import LAWS, advance

HERE = Path(__file__).parent
REPORTS = ("examples", "cut_programs", "bridge_programs")
START = '<script type="application/json" id="proof-data">'
END = "</script>"


def programs(reports=REPORTS):
    examples = exercises()
    table = defaultdict(list)
    library = None
    for name in reports:
        report = read(HERE / (name + ".json"))
        if (
            report["verification"]["verification"] != "passed"
            or report["law_order"] != list(LAWS)
            or library
            and library != report["library"]
        ):
            raise ValueError("mismatched proof language")
        library = report["library"]
        for label, row in report["theorems"].items():
            q = examples[label]
            if (
                public(q) != row["public"]
                or q.replay(row["path"]) != row["terminal"]
                or not row["path"]
                or row["steps"] != len(row["path"])
                or not row["steps"] <= row["expanded"] <= row["budget"]
            ):
                raise ValueError("changed proof")
            item = {
                k: row[k]
                for k in (
                    "path",
                    "terminal",
                    "method",
                    "conclusion",
                    "expanded",
                    "run",
                    "longest_term",
                    "distinct_steps",
                )
            }
            item.update(expression=q.start, neural=bool(row["weights"]))
            if row["method"] == "route_cut" and row["selected_atom"]:
                atom, middle = propose(q, True)
                if atom != row["selected_atom"]:
                    raise ValueError("changed auxiliary expression")
                t = q.start
                for i, move in enumerate(row["path"], 1):
                    t = advance(t, move)
                    if t == middle:
                        item["milestone"] = i
                        break
                else:
                    raise ValueError("missing bridge")
            table[label].append(item)
    if set(table) != set(examples):
        raise ValueError("missing demonstrations")
    return dict(table)


def embedded(page):
    return json.loads(page.split(START, 1)[1].split(END, 1)[0])


def refresh(reports):
    pg = HERE / "inspector.html"
    before, old = pg.read_text(encoding="utf-8").split(START)
    _, after = old.split(END, 1)
    data = programs(reports)
    payload = json.dumps(data, separators=(",", ":")).replace("<", "\\u003c")
    pg.write_text(before + START + payload + END + after, encoding="utf-8")
    print(len(data), "questions", sum(map(len, data.values())), "programs")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--include", nargs="*", choices=["selected_named"], default=[])
    a = p.parse_args()
    refresh([*REPORTS, *a.include])
