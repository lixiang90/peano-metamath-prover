import hashlib
import json
from .test_proof import EVIDENCE


def test_paired_trace_and_budgets():
    def load(p):
        return json.loads((EVIDENCE / p).read_text())

    result = load("hold.json")
    traced = load("hold.traces.json")
    data = json.dumps(traced, separators=(",", ":")).encode()
    assert hashlib.sha256(data).hexdigest() == result["trace_sha"]
    assert result["seed"] == 310074
    for name, digest in result["hashes"].items():
        assert load(name + ".json")["best"]["sha"] == digest
    assert set(traced) == {"ordinary", "large", "homogeneous", "planted"}
    assert result["primary"]["candidate"] == "t05"
    assert result["primary"]["baseline"] == "teacher"
    assert result["primary"]["budget"] == 256
    for k, stats in result["all"].items():
        a = [v for panel in traced.values() for v in panel[k]]
        b = [v for panel in traced.values() for v in panel["teacher"]]
        assert len(a) == len(b) == 2048
        for step, n in stats["solved"].items():
            assert sum(0 < i <= int(step) for i, _ in a) == n
        for ms, n in stats["by_ms"].items():
            assert sum(i > 0 and ns <= int(ms) * 10**6 for i, ns in a) == n
        if k == "t05":
            for attr, x, y in [("gain", a, b), ("loss", b, a)]:
                count = sum(
                    0 < i <= 256 and not 0 < j <= 256
                    for (i, _), (j, _) in zip(x, y, strict=True)
                )
                assert count == stats["paired256"][attr] == result["primary"][attr]
