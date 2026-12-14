"""Prove each univariate boundary of a large bivariate induction separately.

To bound memory, the final mixed proof imports only the latest theorem from
each boundary chain. All of their compressed proofs precede the application
in the final database. No verifier-side imports beyond the PA+ foundation.
"""

from gc import collect

from .binary import Binary
from .horner import Pascal
from .differences import X, discover, horner
from .stages import segment


def build(folder, db, lemmas, mix, m, split):
    table = {}
    chunks = []
    metadata = []
    serial = 0
    while True:
        border, c, residual = split(mix, m)
        if any(v % m for v in border) and (border, m) not in table:
            rows = discover(horner(X, border), False, m)
            prior = None
            for step in reversed(rows):
                t = horner(X, step.target.polynomial)
                label = f"binomial_boundary_{serial}"
                raw, info = segment(
                    db, lemmas, label, step, t, prior, folder, serial, True
                )
                chunks.append(raw)
                metadata.append(info)
                print(
                    "proved boundary",
                    serial,
                    step.target.modulus,
                    info["statements"],
                    flush=True,
                )
                serial += 1
                prior = label
                # Release all per-instance arithmetic memoization before the
                # next boundary. Saved proofs are already in the output list.
                Binary.plus.cache_clear()
                Binary.times.cache_clear()
                Pascal.unit.cache_clear()
                collect()
            table[border, m] = prior
        if c == m:
            break
        mix, m = residual, m // c
    return table, chunks, metadata
