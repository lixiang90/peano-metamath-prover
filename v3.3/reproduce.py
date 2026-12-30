"""Rebuild v3.3 from initializations, replay a certificate, or make a tiny CPU run.

Execute in a new output directory. The full run is computationally expensive.
Use --list to inspect the exact commands, and --part to run stages separately.
"""

import json
import sys
from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile
from subprocess import list2cmdline, run

from evolution.ledger import ROOT, checksum, stop

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence"
PLANS = HERE / "plans"
NAMES = "pa hol ql set trim-pa trim-hol nf iset".split()
PHASES = (
    "source",
    "initial",
    "feedback",
    "cold",
    "warm",
    "patterns",
    "later",
    "ideas",
    "retain",
    "learn-open",
    "test-open",
    "equal",
    "archive",
    "reach",
    "demand",
    "contact",
    "context",
    "stress",
    "clock",
    "export",
)


def plan(name):
    return PLANS / (name + ".json")


def cfg(name):
    return json.loads(plan(name).read_text("utf8"))


def restore_file(source, target, preview=False):
    if preview:
        print("copy", source, target)
        return
    if target.exists() and checksum(target) != checksum(source):
        raise ValueError("refusing to replace " + str(target))
    if not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        copyfile(source, target)
    if checksum(target) != checksum(source):
        raise ValueError("copy mismatch")


def execute(a):
    r = a.root.resolve()
    if r == ROOT or r.is_relative_to(HERE):
        raise ValueError("use a separate research folder")
    jobs = ("--workers", str(a.workers))
    official = ("--official",) if a.official else ()
    verify = ("--verify",) if a.official else ()
    device = ("--device", a.device)

    def call(module, *args):
        cmd = [sys.executable, str(HERE / "run.py"), module, *map(str, args)]
        print(list2cmdline(cmd), flush=True)
        stop(r)
        if not a.list:
            run(cmd, cwd=ROOT, check=True)

    def local_replay():
        call("ingest", r / "bases", "pa", *verify)
        for name in ("joint", "practice", "independent", "abstraction", "deletion"):
            call(
                "casefiles",
                "replay",
                r,
                r / "replay" / name,
                EVIDENCE / "examples" / name / "trace.json",
                *official,
            )
        call(
            "prove",
            r,
            "pa",
            EVIDENCE / "examples/independent/goal.json",
            r / "solution",
            "--models",
            EVIDENCE / "core",
            "--library",
            EVIDENCE / "library/pa.json.gz",
            "--using",
            "use",
            "--access",
            "smaller",
            *official,
        )

    if a.part == "replay":
        local_replay()
        return
    if a.part == "quick":
        call("ingest", r / "bases", "pa", *verify)
        call(
            "study", "collect", r, r / "sample", "pa", "--start", 610000, "--count", 12, *official, *jobs
        )
        call("dataset", r, r / "sample", r / "tiny", "--pilot", *jobs)
        call("learn", r / "tiny", r / "check", "pa", "--pilot", "--device", "cpu", "--steps", 32)
        return

    def stage(label):
        return a.part in ("all", label)

    def experiment(label, start, count, data, feedback=False):
        options = ["--feedback", plan("feedback")] if feedback else []
        call(
            "study",
            "collect",
            r,
            r / label,
            *NAMES,
            "--start",
            start,
            "--count",
            count,
            "--config",
            plan("slate"),
            *options,
            "--official",
            *jobs,
            "--resume",
        )
        call("dataset", r, r / label, r / data, *jobs, "--resume")

    if stage("source"):
        call("ingest", r / "bases", "pa", "hol", "ql", "set", "nf", "iset", "pi", "miu", "--verify")
        call("ingest", r / "trim", "pa", "hol", "--exclude", "=", "--verify")
        for folder in ("devPanel", "devSeen", "mutDevPanel", "shelfDevPanel", "ideaPilotPanel"):
            for n in NAMES:
                file = Path(folder) / n / "public.json.gz"
                restore_file(EVIDENCE / "exclusions" / file, r / file, a.list)
    if stage("initial"):
        experiment("fit", 420000, 512, "fitData")
        experiment("development", 430000, 64, "devData")
        experiment("test", 440000, 256, "testData")
        call(
            "learn",
            r / "fitData",
            r / "models",
            *NAMES,
            "--steps",
            1600,
            "--seed",
            413875,
            *device,
            "--resume",
        )
        call("estimate", r / "fitData", r / "testData", r / "models", r / "testScores", *NAMES)
        call(
            "slates",
            r,
            r / "fitData",
            r / "test",
            r / "testData",
            r / "models",
            r / "testScores",
            r / "testGame.json.gz",
        )
        call("forks", r, r / "fit", r / "fitForks", *NAMES, *jobs, "--resume")
        for out, seed in zip(
            ("branchModels", "repeatOne", "repeatTwo"), cfg("replication")["seeds"], strict=True
        ):
            call(
                "fitfork",
                r / "fitData",
                r / "fitForks",
                r / out,
                *NAMES,
                "--steps",
                1600,
                "--seed",
                seed,
                *device,
                "--resume",
            )
    if stage("feedback"):
        experiment("feedback", 450000, 192, "feedbackData", True)
        experiment("feedbackTest", 453000, 96, "feedbackTestData", True)
        call(
            "revalue",
            r / "fitData",
            r / "branchModels",
            r / "feedback",
            r / "feedbackData",
            r / "adapted",
            *NAMES,
            "--steps",
            560,
            "--prospect",
            *device,
            "--resume",
        )
        call(
            "cycle_eval",
            r,
            r / "fitData",
            r / "feedbackData",
            r / "branchModels",
            r / "adapted",
            r / "feedbackTest",
            r / "feedbackTestData",
            plan("feedback-lock"),
            r / "cycleEval.json.gz",
        )
        call(
            "fit_exit",
            r / "adapted",
            r / "fitForks",
            r / "finalCore",
            *NAMES,
            "--steps",
            1000,
            *device,
            "--resume",
        )

    banned = [r / k for k in ("fitData", "devData", "devSeen", "testData")]

    def dirs(name):
        return [r / (name + suffix) for suffix in ("Growth", "Panel", "Search")]

    def panel(name, config="deep", growth=None):
        build, problems, _ = dirs(name)
        call(
            "panel", r, growth or build, problems, plan(config), "--exclude", *banned, *jobs, "--resume"
        )

    def evaluate(
        name,
        search,
        contrast,
        models="finalCore",
        growth=None,
        by=(
            "all",
            "deep",
            "indirect",
            "novelShape",
            "mode_pool",
            "mode_walk",
            "mode_splice",
            "mode_closed",
        ),
        reference="base",
    ):
        build, panel_path, results = dirs(name)
        build = growth or build
        call("examine", r, r / models, build, panel_path, results, plan(search), *jobs, "--resume")
        call(
            "outcomes",
            r,
            build,
            panel_path,
            results,
            r / (name + "Summary.json.gz"),
            "--reference",
            reference,
            "--compare",
            *contrast,
            "--by",
            *by,
        )

    def audit(name, *options, growth=None):
        build, problems, results = dirs(name)
        call(
            "reconstruct",
            r,
            r / "fitData",
            growth or build,
            problems,
            results,
            r / (name + "Audit"),
            *options,
            "--exclude",
            *banned,
            *jobs,
        )

    def depth(name):
        call("lineage", r, *dirs(name), r / (name + "Summary.json.gz"), r / (name + "Lineage.json.gz"))

    def fit_trajectory(tag):
        t = cfg(tag + "-lock")
        extra = ("--additional", r / "feedbackData") if tag == "warm" else ()
        call(
            "explore",
            r,
            r / "fitData",
            r / t["model"],
            dirs(tag)[0],
            plan(t["growth"]),
            *NAMES,
            "--start",
            t["start"],
            "--count",
            t["count"],
            *jobs,
            *extra,
            "--resume",
        )
        panel(tag, t["panel"])
        evaluate(tag, t["search"], t["contrasts"], t["model"])
        audit(tag)
        depth(tag)

    if stage("cold"):
        fit_trajectory("cold")
        call(
            "replicate",
            r,
            plan("replication"),
            r / "coldPanel",
            r / "coldSearch",
            r / "branchModels",
            r / "repeats",
            "--next",
            r / "repeatOne",
            r / "repeatTwo",
            "--summary",
            r / "coldSummary.json.gz",
            *jobs,
            "--resume",
        )
    banned.extend(r / k for k in ("feedbackData", "mutDevPanel", "coldPanel", "feedbackTestData"))
    if stage("warm"):
        fit_trajectory("warm")
    banned.append(r / "warmPanel")
    if stage("warm"):
        panel("mutFinal", "questions", r / "warmGrowth")
        call("triage", "rank", r, r / "adapted", r / "mutFinalPanel", r / "triage", "--portion", 4)
        evaluate(
            "mutFinal",
            "conjecture-search",
            cfg("triage")["all_attempts"],
            "adapted",
            r / "warmGrowth",
            by=("all", "mode_abstract", "mode_erase"),
        )
        audit("mutFinal", growth=r / "warmGrowth")
        call("triage", "join", r / "mutFinalPanel", r / "triage", r / "mutFinalSearch", plan("triage"))
        call(
            "refill",
            r / "mutFinalPanel",
            r / "mutFinalSearch",
            r / "triage",
            plan("triage"),
            r / "refill.json.gz",
        )
    banned.extend(r / k for k in ("mutFinalPanel", "fragments", "shelfDevPanel"))

    fragment = ("--fragments", r / "fragments")
    recursive = (*fragment, "--recursive", r / "recurring")
    if stage("patterns"):
        call(
            "fragments",
            r,
            r / "fitData",
            r / "feedback",
            r / "feedbackData",
            r / "fragments",
            *NAMES,
            *jobs,
            "--resume",
        )
        call(
            "league",
            "sample",
            r / "fit",
            r / "fragments",
            plan("league"),
            r / "leagueTape",
            *NAMES,
            *jobs,
            "--resume",
        )
        call(
            "league",
            "evolve",
            r,
            r / "fitData",
            r / "finalCore",
            r / "fragments",
            r / "leagueTape",
            r / "league",
            *jobs,
            "--resume",
        )
        call(
            "shelves",
            r,
            r / "finalCore",
            r / "fragments",
            r / "shelfGrowth",
            plan("fragment-final"),
            "--contest",
            r / "league",
            *jobs,
            "--resume",
        )
        panel("shelf", "cold-panel")
        evaluate("shelf", "access-final", cfg("shelf-lock")["primary"])
        audit("shelf", *fragment)
        depth("shelf")
        call(
            "withdraw",
            r,
            r / "finalCore",
            *dirs("shelf"),
            plan("shelf-lock"),
            r / "withdraw",
            *jobs,
            "--resume",
        )
    banned.append(r / "shelfPanel")
    if stage("later"):
        call(
            "league",
            "sample",
            r / "fit",
            r / "fragments",
            plan("recursive"),
            r / "recursiveTape",
            *NAMES,
            "--omit",
            r / "leagueTape",
            *jobs,
            "--resume",
        )
        call(
            "recurrent",
            "train",
            r,
            r / "fitData",
            r / "feedbackData",
            r / "finalCore",
            r / "fragments",
            r / "recursiveTape",
            r / "recurring",
            *jobs,
            "--resume",
        )
        call(
            "recurrent", "publish", r / "recurring", plan("later"), r / "laterGrowth", *jobs, "--resume"
        )
        panel("later")
        evaluate("later", "later-search", cfg("later-lock")["contrasts"])
        audit("later", *recursive, "--tape", r / "recursiveTape", "--extra", r / "feedbackData")
        depth("later")
    banned.extend(r / k for k in ("laterPanel", "recurring", "ideaPilotPanel"))

    def novelty(tag):
        more = ["--ranks", r / "triage"] if tag == "mutFinal" else []
        call(
            "known",
            "check",
            r,
            r / "known",
            dirs(tag)[1],
            dirs(tag)[2],
            r / (tag + "Novel"),
            *more,
            *jobs,
            "--resume",
        )

    def hypotheses(tag, library, config):
        growth, public, _ = dirs(tag)
        call("shelves", r, r / "finalCore", r / "fragments", growth, plan(library), *jobs, "--resume")
        call(
            "hypotheses",
            r,
            r / "known",
            r / "fragments",
            r / "recurring",
            growth,
            plan(config),
            public,
            "--archives",
            r / "fit",
            r / "feedback",
            "--exclude",
            *banned,
            *jobs,
            "--resume",
        )

    def compare(tag, search, protocol, label):
        growth, problems, results = dirs(tag)
        rank = r / (tag + "Ranks")
        design = plan(protocol)
        addon = ["--feedback", r / "openHeads"] if tag == "testOpen" else []
        call("triage", "rank", r, r / "finalCore", problems, rank, "--portion", 2, *addon)
        ref = "wide" if tag == "testOpen" else "base"
        groups = (
            ["all"]
            if tag == "testOpen"
            else ["all", "mode_erase", "mode_abstract", "mode_common", "novelShape"]
        )
        evaluate(tag, search, cfg(protocol)["all_attempts"], by=groups, reference=ref)
        call("triage", "join", problems, rank, results, design)
        call(
            "strict_eval",
            r,
            growth,
            problems,
            results,
            rank,
            r / (tag + "Summary.json.gz"),
            design,
            r / label,
        )
        call("vargraph", problems, r / label, r / (tag + "Graph.json.gz"))
        audit(tag, *recursive, "--bank", r / "known")

    if stage("ideas"):
        call(
            "known",
            "index",
            r,
            r / "known",
            *NAMES,
            "--archives",
            r / "fit",
            r / "feedback",
            "--data",
            r / "fitData",
            r / "feedbackData",
            *jobs,
            "--resume",
        )
        for tag in ("mutFinal", "shelf", "later"):
            novelty(tag)
        hypotheses("idea", "idea-library", "idea-design")
        compare("idea", "idea-search", "idea-lock", "strict.json.gz")
    banned.append(r / "ideaPanel")
    if stage("retain"):
        call(
            "retain",
            r,
            r / "finalCore",
            r / "fragments",
            r / "recurring",
            plan("retained"),
            r / "retGrowth",
            *jobs,
            "--resume",
        )
        panel("ret")
        evaluate("ret", "retained-search", cfg("retained-lock")["contrasts"])
        audit("ret", *recursive, "--models", r / "finalCore")
        depth("ret")
    banned.append(r / "retPanel")
    if stage("learn-open"):
        hypotheses("learnOpen", "open-learn", "open-candidates")
        call("examine", r, r / "finalCore", *dirs("learnOpen"), plan("open-oracle"), *jobs, "--resume")
        audit("learnOpen", *recursive, "--bank", r / "known")
        call(
            "open_head",
            r,
            r / "finalCore",
            r / "learnOpenPanel",
            r / "learnOpenSearch",
            plan("open-lock"),
            r / "openHeads",
        )
    banned.append(r / "learnOpenPanel")
    if stage("test-open"):
        hypotheses("testOpen", "open-test", "open-test-design")
        compare("testOpen", "open-search", "open-lock", "openStrict.json.gz")
    banned.append(r / "testOpenPanel")
    if stage("equal"):
        call(
            "crossed",
            r,
            r / "finalCore",
            r / "retGrowth",
            r / "learnOpenPanel",
            r / "learnOpenSearch",
            plan("fair-library"),
            r / "fairGrowth",
            *jobs,
            "--resume",
        )
        panel("fair")
        evaluate("fair", "fair-search", cfg("fair-lock")["compare"], by=cfg("fair-lock")["by"])
        audit(
            "fair",
            "--recursive",
            r / "retGrowth",
            "--extra",
            r / "learnOpenPanel",
            "--tape",
            r / "learnOpenSearch",
        )
        depth("fair")
        novelty("fair")
    if stage("archive"):
        series = ["fit", "development", "test", "feedback", "feedbackTest"]
        call("full_audit", r, r / "whole", *series, *jobs, "--resume")
        for name, title, stride in zip(
            series,
            ("Fit", "Dev", "Test", "Feedback", "FeedbackTest"),
            (64, 64, 128, 64, 96),
            strict=True,
        ):
            flags = ["--also", "hol/420074"] if name == "fit" else []
            call("validation", r, r / name, r / ("audit" + title), "--stride", stride, *flags, *jobs)
        call(
            "closure",
            r,
            r / "closedStudy",
            *NAMES,
            "--start",
            433100,
            "--count",
            24,
            "--exclude",
            r / "fitData",
            r / "devData",
            r / "devPanel",
            *jobs,
            "--official",
        )
        call("census", r, r / "closedStudy", r / "closedCheck", *jobs)
        call(
            "archive_patterns",
            r,
            r / "learnOpenPanel",
            r / "learnOpenSearch",
            r / "completePatterns",
            "--earlier",
            r / "fit",
            r / "feedback",
            *jobs,
            "--max-calls",
            50000,
            "--resume",
        )
        for tag, report in (("idea", "strict.json.gz"), ("testOpen", "openStrict.json.gz")):
            call(
                "pathquality",
                r,
                r / "completePatterns",
                dirs(tag)[1],
                dirs(tag)[2],
                r / report,
                r / (tag + "Ranks"),
                r / (tag + "Diversity.json.gz"),
            )
        call(
            "locality",
            r,
            r / "completePatterns",
            r / "testOpenDiversity.json.gz",
            r / "testOpenRanks",
            r / "motifs",
            *jobs,
        )
        call("showcase", r, r / "resultOpen")
        call("frontier_audit", r, r / "completePatterns", r / "pairCensus", *jobs, "--resume")
        call("triples", r, r / "pairCensus", r / "tripletCensus", *jobs, "--resume")
    banned.extend(r / k for k in ("fairPanel", "outlandV"))
    if stage("reach"):
        run_growth = r / "reachVGrowth"
        call(
            "outland",
            r,
            r / "known",
            r / "completePatterns",
            r / "fragments",
            r / "recurring",
            plan("reach"),
            r / "outlandV",
            *jobs,
            "--resume",
        )
        call(
            "reach",
            r,
            r / "finalCore",
            r / "fitData",
            r / "outlandV",
            r / "retGrowth",
            r / "leagueTape",
            plan("reach"),
            run_growth,
            *jobs,
            "--resume",
        )
        panel("reach", growth=run_growth)
        evaluate(
            "reach",
            "reach-search",
            cfg("reach-lock")["compare"],
            growth=run_growth,
            by=cfg("reach-lock")["by"],
        )
        audit(
            "reach",
            "--recursive",
            r / "retGrowth",
            "--extra",
            r / "outlandV",
            "--tape",
            r / "leagueTape",
            "--models",
            r / "finalCore",
            growth=run_growth,
        )
        call(
            "lineage",
            r,
            run_growth,
            r / "reachPanel",
            r / "reachSearch",
            r / "reachSummary.json.gz",
            r / "reachLineage.json.gz",
        )
    banned.append(r / "reachPanel")
    if stage("demand"):
        call(
            "demand",
            r,
            r / "finalCore",
            r / "outlandV",
            r / "retGrowth",
            plan("demand"),
            r / "demand",
            "--exclude",
            *banned,
            *jobs,
            "--resume",
        )
    if stage("contact"):
        call(
            "contact",
            r,
            r / "finalCore",
            r / "fragments",
            r / "demand",
            plan("contact"),
            r / "contact",
            "--exclude",
            *banned,
            *jobs,
            "--resume",
        )
    if stage("context"):
        call(
            "context",
            r,
            r / "finalCore",
            r / "fragments",
            r / "demand",
            r / "contact",
            plan("context"),
            r / "context",
            "--exclude",
            *banned,
            *jobs,
            "--resume",
        )
        call("counteraudit", r, r / "crosscheck", *jobs)
    if stage("stress"):
        banned.append(r / "crosscheck")
        call(
            "crossed",
            r,
            r / "finalCore",
            r / "retGrowth",
            r / "learnOpenPanel",
            r / "learnOpenSearch",
            plan("stress-library"),
            r / "stressGrowth",
            *jobs,
            "--resume",
        )
        panel("stress", "stress-panel")
        evaluate("stress", "stress-search", cfg("stress-lock")["compare"], by=cfg("stress-lock")["by"])
        audit(
            "stress",
            "--recursive",
            r / "retGrowth",
            "--extra",
            r / "learnOpenPanel",
            "--tape",
            r / "learnOpenSearch",
        )
        depth("stress")
        novelty("stress")
    if stage("clock"):
        call("bench", r, r / "branchModels", *dirs("cold"), plan("timing"), r / "time.json.gz")
        for tag, design, result in (
            ("shelf", "throughput", "serialShelf"),
            ("fair", "fair-clock", "serialFair"),
        ):
            call("throughput", r, r / "finalCore", *dirs(tag), plan(design), r / (result + ".json.gz"))

    if stage("export"):
        call("verification", r, r / "review", "--official", "--resume")
        # Trace identifiers are used only after the experiments are finished.
        for folder in sorted((EVIDENCE / "examples").iterdir()):
            case = json.loads((folder / "trace.json").read_text("utf8"))
            origin = case["origin"]
            where = r / "samples" / folder.name
            args = (r, where, case["system"], origin["seed"], origin["item"])
            if origin["archive"] == "test":
                call(
                    "casefiles",
                    "pair",
                    *args,
                    origin["step"],
                    origin["lag"],
                    "--method",
                    origin["arm"],
                    "--official",
                )
            else:
                call(
                    "casefiles",
                    "search",
                    *args,
                    *dirs(origin["archive"].removesuffix("Search")),
                    origin["arm"],
                    "--official",
                )
        call("release", "pack", r / "bundle", "--root", r)
        call("premises", r / "bundle", r / "premises", *jobs, "--official")
        for panel_name in ("fair", "testOpen", "stress"):
            call("repanel", r / "bundle", panel_name, r / "rebuilt" / panel_name, *jobs, "--official")
        call("verification", r, r / "review", "--official", "--resume")
        call("release", "data", r / "bundle", "--root", r)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--part", choices=("quick", "replay", "all", *PHASES), default="replay")
    p.add_argument("--device", default="cuda")
    p.add_argument("--workers", type=int, default=5)
    p.add_argument(
        "--official", action="store_true", help="also invoke the official binary for replay or quick"
    )
    p.add_argument("--list", action="store_true", help="display commands without starting processes")
    a = p.parse_args()
    if a.workers < 1:
        p.error("number of workers must be positive")
    execute(a)
