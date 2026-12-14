"""Named algebra problems outside the randomized metrics. No proof hints."""

import argparse
from pathlib import Path

from v3.generic.study import save
from v3.reuse.assets import checksum, write
from .algebra import combine, witness
from .generate import load, public
from .terms import Question, group, pretty


class T(str):
    def __add__(self, other):
        return T(f"+{self}{other}")

    def __mul__(self, other):
        return T(f"*{self}{other}")

    def __pow__(self, n):
        return T(combine("*", [self] * n))


def times(n, t):
    return T(combine("+", [t] * n))


def exercises():
    a, b, c, d = map(T, "abcd")
    x = a + b
    y = a + times(2, b)

    # All identities are statements over naturals. There is no subtraction.
    def eq(left, right):
        return Question("equal", str(left), str(right))

    rows = {
        "square_of_sum": eq(x**2, a**2 + times(2, a * b) + b**2),
        "binomial_cube": eq(
            x**3, a**3 + times(3, a**2 * b) + times(3, a * b**2) + b**3
        ),
        "binomial_fourth": eq(
            x**4,
            a**4 + times(2, a * b) * (times(2, a**2 + b**2) + times(3, a * b)) + b**4,
        ),
        "trinomial_square": eq(
            (a + b + c) ** 2, a**2 + b**2 + c**2 + times(2, a * b + b * c + c * a)
        ),
        "trinomial_cube": eq(
            (a + b + c) ** 3, a**3 + b**3 + c**3 + times(3, (a + b) * (b + c) * (c + a))
        ),
        "parallelogram": eq(y**2 + a**2, times(2, x**2 + b**2)),
        "dot_product": eq(
            (a * c + b * d) ** 2 + (a * d) ** 2 + (b * c) ** 2,
            (a**2 + b**2) * (c**2 + d**2) + times(2, a * b * c * d),
        ),
        "euclid_triple": eq(
            (a * y) ** 2 + (times(2, b) * x) ** 2, (a * y + times(2, b**2)) ** 2
        ),
        "germain": eq(x**4 + times(4, b**4), (y**2 + b**2) * (a**2 + b**2)),
        "cubic_difference": eq(x**3, b**3 + a * (x**2 + x * b + b**2)),
        "fifth_difference": eq(
            x**5, b**5 + a * (x**4 + (x**3) * b + (x**2) * (b**2) + x * (b**3) + b**4)
        ),
        "sixth_difference": eq(
            x**6,
            b**6 + a * (x**5 + b * (x**4 + b * (x**3 + b * (x**2 + b * (x + b))))),
        ),
        "cyclotomic": eq(
            x**4 + x**2 * b**2 + b**4, (x**2 + x * b + b**2) * (a**2 + a * b + b**2)
        ),
        "sum_of_cubes": Question("divides", str(x**3 + b**3), str(y)),
        "sum_of_fifths": Question("divides", str(x**5 + b**5), str(y)),
        "even_cyclic": Question(
            "even", str(a**2 * (b + c) ** 2 + b**2 * (c + a) ** 2 + c**2 * (a + b) ** 2)
        ),
        "even_square": Question("even", str(x**2 + a**2 + b**2)),
        "hidden_square": Question("square", str(a**4 + times(2, a**2 * b**2) + b**4)),
        "cyclic_square": Question(
            "square",
            str(
                (a * b) ** 2
                + (b * c) ** 2
                + (c * a) ** 2
                + times(2, a * b * c) * (a + b + c)
            ),
        ),
        "hidden_fourth": Question(
            "square",
            str(
                a**4
                + times(2, a * b) * (times(2, a**2 + b**2) + times(3, a * b))
                + b**4
            ),
        ),
    }
    return rows


def publish(root, name, training):
    folder = root / "data"
    rows = exercises()
    if len({q.key() for q in rows.values()}) != len(rows):
        raise ValueError("repeated example")
    overlap = {}
    for tag in ["dev", "test", "flatDev", "flatTest", *training]:
        data = load(folder, tag)
        sampled = {r["group"] for r in data}
        ids = {r["id"] for r in data}
        overlap[tag] = {
            "same_group": [
                label for label, q in rows.items() if group(q.start) in sampled
            ],
            "same_problem": [label for label, q in rows.items() if q.key() in ids],
        }
    reserved = set(overlap["test"]["same_group"] + overlap["flatTest"]["same_group"])
    labels = []
    questions = []
    for label, q in rows.items():
        witness(q)
        if max(len(q.start), len(q.target)) > 95:
            raise ValueError("example too large")
        if label in reserved:
            continue
        labels.append(label)
        questions.append(public(q))
        print(label, q.kind, pretty(q.start), pretty(q.target) if q.target else "")
    path = folder / (name + ".public.jsonl")
    if path.exists():
        raise ValueError("choose a new name")
    write(path, questions)
    info = dict(
        n=len(questions),
        split="illustrations",
        labels=labels,
        public=checksum(path),
        overlap=overlap,
        skipped=sorted(reserved),
    )
    save(folder / (name + ".json"), info)
    print(info)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("name")
    p.add_argument("--training", nargs="+", default=["raw", "broad", "dense"])
    args = p.parse_args()
    publish(args.root, args.name, args.training)
