"""Self-play feedback: measure library effects under the actual branch policy.

An optional ancestry-biased source changes only extension questions.
The selected core is fixed for the whole labelling run. Its action policy
gets only the goal, fixed hypotheses and available rules at search time.
"""

from .board import Board
from .control import Controller, Guidance
from .experiment import network
from .fusion import rebuild
from .harness import Decisions
from .ledger import checksum
from .search import Solver


class Guided:
    def __init__(self, space, model, library, settings, mode):
        self.book = Controller(space, model, library)
        self.book.pointwise = True
        self.n = self.book.solver.n
        self.settings = settings
        self.mode = mode

    def solve(self, q, budget, mask, touched=None):
        agent = Guidance(self.book, q, self.settings, self.mode)
        return self.book.solver.solve(q, budget, mask, guide=agent, touched=touched)


class Feedback:
    def __init__(self, root, name, plan):
        self.plan = plan
        self.mode = plan["mode"]
        self.settings = Decisions(**plan["decisions"])
        if self.mode not in ("classic", "board", "fork"):
            raise ValueError("unexpected reference search")
        if plan["mix"] not in ("none", "half", "all"):
            raise ValueError("unexpected target population")
        if self.mode == "fork":
            folder = root / plan["models"]
            if checksum(folder / name / "model.json") != plan["model"]:
                raise ValueError("guide was changed")
            self.space, self.model, _, self.spec = network(root, folder, name, False)

    def prepare(self, g, tracks, seed, cfg):
        if self.plan["mix"] != "none":
            for turn in tracks:
                rebuild(g, turn, seed, cfg, self.plan["mix"], self.plan["draws"])

    def solver(self, g, library):
        if self.mode == "fork":
            if self.space.g.info["sha"] != g.info["sha"]:
                raise ValueError("wrong guide")
            return Guided(self.space, self.model, library, self.settings, self.mode)
        engine = Board if self.mode == "board" else Solver
        return engine(g, [u.q for u in library])


def dependencies(root, jobs):
    return {
        root / t["feedback"]["models"] / t["name"]
        for t in jobs
        if "feedback" in t and t["feedback"]["mode"] == "fork"
    }


def reference(root, task):
    if "feedback" not in task:
        return None
    return Feedback(root, task["name"], task["feedback"])
