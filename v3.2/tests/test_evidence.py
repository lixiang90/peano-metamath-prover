"""Bind published experimental claims to the raw archived records."""

from collections import Counter
from tempfile import TemporaryDirectory
from pathlib import Path
from zipfile import ZipFile

from discovery.bundle import TRACKS, unpack
from discovery.control import RANDOM, PROBES, verify_selection
from discovery.records import checksum, load, read
from discovery.retrain import BANKS
from discovery.prune import parse


def test_training_package_is_data_only(evidence):
    source = evidence / "training.zip"
    recipe = read(evidence / "training.json")
    replica = read(evidence / "retrain.json")
    assert checksum(source) == recipe["sha256"] == replica["archive"]
    with ZipFile(source) as data:
        assert sorted(data.namelist()) == sorted(
            name + "/table." + ext for name in BANKS for ext in ("npz", "json")
        )
    assert replica["initial_matches"]
    assert replica["parameters_match"] == {n: True for n in ("K1", "E1", "E2", "F")}
    assert replica["runs"]["F"]["best"]["hash"] == read(evidence / "F.json")["source"]["hash"]
    assert checksum(evidence / "F.npz") == read(evidence / "inference.json")["weights"]


def test_dependencies_are_in_actual_proof_tokens(study):
    initial = (study / "autoBasis/relay.mm").read_bytes()
    labels = Counter()
    calls = 0
    failures = 0
    for j, name in enumerate(TRACKS):
        line = read(study / name / "lineage.json")
        body = (study / name / "shelf6/snapshot.mm").read_bytes()
        blocks, edges = parse(initial, body)
        assert blocks.keys() == line["retained"].keys()
        labels.update(blocks.keys())
        for item in load(study / f"rollback{j}/rollback.jsonl.gz"):
            lab = item["label"]
            assert Counter(edges[lab]) == item["earlier"] == line["retained"][lab]["earlier"]
            if item["generation"] > 1:
                assert edges[lab] and not item["first"]["steps"]
                calls += 1
                failures += not item["rollback"]["steps"]
    assert (len(labels), sum(labels.values()), calls, failures) == (34, 70, 45, 37)
    assert (sum(n == 5 for n in labels.values()), sum(n == 1 for n in labels.values())) == (6, 19)


def test_controls_have_matching_quotas_and_no_overlap(study, evidence, tmp_path):
    log = read(evidence / "controls-replay.json")
    assert log["study"] == checksum(evidence / "study.zip")
    assert log["supplement"] == checksum(evidence / "control.zip")
    with TemporaryDirectory(dir=tmp_path) as temp:
        extra = Path(temp) / "control"
        unpack(evidence / "control.zip", extra, tracks=(*RANDOM, *PROBES))
        for original, lottery in zip(TRACKS[-2:], RANDOM, strict=True):
            check = verify_selection(extra / lottery, study / original)
            assert check == log["stats"][lottery]
            assert check["kept"] == check["quotas"]
        seen = set()
        for root, names in ((study, (*TRACKS, "continuation")), (extra, RANDOM)):
            for name in names:
                for path in (root / name).glob("batch*/ledger.jsonl.gz"):
                    seen.update(t["id"] for t in load(path))
        for name in ("survey", "joint", "scale"):
            seen.update(t["id"] for t in load(study / name / "panel.jsonl.gz"))
        for folder, count in (("paired", 960), ("outsidePanel", 1152), ("renew", 768)):
            file = "questions" if folder == "outsidePanel" else "panel"
            current = [t["id"] for t in load(extra / folder / (file + ".jsonl.gz"))]
            assert not seen.intersection(current)
            assert len(set(current)) == len(current) == count
            seen.update(current)
        for name in PROBES:
            history = read(extra / name / "lineage.json")
            assert history["counts"] == log["stats"][name]["counts"]


def test_expansion_does_not_create_unreported_solutions(evidence):
    # The full control check re-emits these certificates. Here compare the
    # published per-question outcomes against the aggregate transfer results.
    with TemporaryDirectory() as temp:
        data = Path(temp) / "control"
        unpack(evidence / "control.zip", data, tracks=(*RANDOM, *PROBES))
        q = read(evidence / "controls-replay.json")["stats"]["outside"]
        panel = list(load(data / "outsidePanel/questions.jsonl.gz"))
        assert len(panel) == q["all"]["n"] == 1152
        before = {t["id"]: t for t in load(data / "otherA/F.jsonl.gz")}
        after = {t["id"]: t for t in load(data / "otherB/F.jsonl.gz")}
        assert before.keys() == after.keys() == {t["id"] for t in panel}
        for m, source in (("initial", before), ("final", after)):
            assert sum(v["won"] for v in source.values()) == q["all"]["scores"]["F"][m]
        changed = sum(before[k]["won"] != after[k]["won"] for k in before)
        assert changed == 7


def test_public_costs_follow_the_archived_action_paths(evidence, tmp_path):
    from discovery.accounting import run

    report = tmp_path / "counts.json"
    run(evidence / "study.zip", evidence / "control.zip", report)
    assert read(report) == read(evidence / "actions.json")
    metrics = read(report)["tables"]["paired"]["corrected"]
    assert metrics["common"] == 148
    assert metrics["shorter"] == 106 and metrics["longer"] == 0
    assert metrics["after"] < metrics["before"] < metrics["unfolded"]
