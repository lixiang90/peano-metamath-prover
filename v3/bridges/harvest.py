"""Use the same one-step filter on a theorem and its immediate, in-scope parents."""

from dataclasses import replace

from v3.extraction.diversity import OneStep
from v3.extraction.study import library, visible
from .generator import outside


class Harvest:
    def __init__(self, folder, variables):
        db, meta = library(folder)
        self.one = OneStep(db, visible(meta, "all"))
        self.variables = variables
        self.extra = set()

    def __call__(self, item, parts, old):
        a = item.assertion
        public = [a.expression, *(h.expression for h in a.essential)]
        if old and outside(old.expr, public, self.variables):
            return old
        # If the conservative token filter timed out or chose a copy, inspect every
        # direct producer in stack order. Never query solver outcomes to choose a cut.
        for p in parts:
            if not isinstance(p.tree, tuple) or not p.tree[1] or not outside(p.expr, public, self.variables):
                continue
            if self.one.check(a):
                break
            if self.one.check(replace(a, expression=p.expr)):
                continue
            self.extra.add(a.label)
            return p
        return old
