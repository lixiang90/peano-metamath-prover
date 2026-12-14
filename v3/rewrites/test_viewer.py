from pathlib import Path

from v3.rewrites.viewer import REPORTS, embedded, programs


def test_offline_proofs_match_their_certified_files():
    here = Path(__file__).parent
    content = (here / "inspector.html").read_text(encoding="utf-8")
    saved = embedded(content)
    sources = list(REPORTS)
    if (here / "selected_named.json").exists():
        sources.append("selected_named")
    assert saved == programs(sources)
    assert len(saved) == 20
    assert any(e["neural"] for routes in saved.values() for e in routes)
    assert all(
        any(row["method"] == "route_cut" for row in routes) for routes in saved.values()
    )
    assert {
        k: r["milestone"] for k, rows in saved.items() for r in rows if "milestone" in r
    } == {"sum_of_cubes": 12, "sum_of_fifths": 55, "trinomial_cube": 150}
