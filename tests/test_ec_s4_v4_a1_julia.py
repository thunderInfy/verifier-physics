"""EC s4 reader v4, A1: the @muladd scopes of the pre-pass against Julia's own parser (entry
benchmark/prereg/20261211T094846Z-ec-s4-v4-a1-julia-scope-diff-entry.md; benchmark/ec_s4/v4/julia_scope_diff.py and
.jl; records out/JULIA_SCOPE_DIFF.md and out/julia_scope_diff.json). Everything but the last test runs without Julia:
the pins, the record's own consistency, its markdown rebuilt from the JSON, and the pre-pass side recomputed. The
last test re-runs the differential and needs Julia (skips where there is none, e.g. GitHub CI)."""
import hashlib
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
V4 = ROOT / "benchmark" / "ec_s4" / "v4"
PREREG = ROOT / "benchmark" / "prereg"
ENTRY = PREREG / "20261211T094846Z-ec-s4-v4-a1-julia-scope-diff-entry.md"
ENTRY_R3 = PREREG / "20261211T083105Z-ec-s4-v4-a1-round3-scope-entry.md"
NAMES = ("ec_poly", "ec_jl", "ec_pm", "ec_reader", "ec_interval", "ec_check", "ec_recheck", "ec_m4", "tripwire",
         "tripwire_a3", "tripwire_v4", "draft_env", "v4_env", "run_toys", "run_toys_v4", "muladd_prepass",
         "julia_scope_diff")
OUT_MD = V4 / "out" / "JULIA_SCOPE_DIFF.md"
OUT_JSON = V4 / "out" / "julia_scope_diff.json"

PINS = {
    ENTRY: "e5236141d16d7adf14610c480dd29e24de611fe4c9932b554b7c58b210cdbdfa",
    V4 / "julia_scope_diff.py": "5b4b5ed27716b01c1f73aa33138e46143079e76722ae0c81b8b57dca1694058f",
    V4 / "julia_scope_diff.jl": "c264ab4b8fb7a01696ab8b9fb8bfded4173beeedf895ed6529b6e62f1dfc1106",
    OUT_MD: "059c0bfed5a853ab2a9e8e4ccb6f7db634cb513eb3620bae65a061269ca043ba",
    OUT_JSON: "75e44de3389e84520fec18e7d53b3861eab59fac31248dd0e34074cb6b88f1b4",
}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


@pytest.fixture(scope="module")
def D():
    saved = {m: sys.modules.pop(m) for m in NAMES if m in sys.modules}
    path = list(sys.path)
    sys.path.insert(0, str(V4))
    try:
        import julia_scope_diff as D
        assert Path(D.P.C.__file__).resolve().parent == V4 / "reader"
        yield D
    finally:
        for m in NAMES:
            sys.modules.pop(m, None)
        sys.modules.update(saved)
        sys.path[:] = path


@pytest.fixture(scope="module")
def res():
    return json.loads(OUT_JSON.read_text())


@pytest.mark.parametrize("path", list(PINS), ids=lambda p: p.name)
def test_pinned(path):
    assert sha(path) == PINS[path]


def test_entry_corrects_round3_and_states_the_rules():
    text = ENTRY.read_text()
    assert text.splitlines()[0].startswith("- 2026-12-11 STEP EC S4 READER V4 A1 JULIA PARSER DIFFERENTIAL ENTRY")
    assert sha(ENTRY_R3) in text                      # round 3 named by hash, not edited
    assert "checked against our parser only; Julia parser differential pending" in text
    assert "Julia 1.10.14" in text and "Meta.parseall" in text and "NARROWER" in text and "WIDER" in text
    for p in sorted((V4 / "toys" / "a1_julia_edge").glob("*.jl")):
        assert f"{p.name} (sha256 {sha(p)})" in text, p.name


def test_record_inputs_are_current(res):
    assert res["entry"] == ENTRY.name
    assert res["prepass_sha256"] == sha(V4 / "muladd_prepass.py")
    assert res["helper_sha256"] == sha(V4 / "julia_scope_diff.jl")
    files = sorted((V4 / "toys" / "a1").rglob("*.jl")) + sorted((V4 / "toys" / "a1_julia_edge").glob("*.jl"))
    assert res["inputs"] == {p.relative_to(V4).as_posix(): sha(p) for p in files}
    assert res["files_scanned"] == {"a1": 213, "edge": 7}
    assert res["julia_version"] == "1.10.14"


def test_record_result(D, res):
    s = res["summary"]
    assert s == D.summarise(res["rows"])
    a = s["a1"]
    assert a["julia_macrocalls"] == a["prepass_applications"] == 55 and a["scopes_compared"] == 54
    assert a["classes"] == {"EQUAL": 54, "WIDER": 0, "NARROWER": 0, "REFUSED": 1, "COUNT": 0,
                            "JULIA PARSE ERROR": 0}
    assert a["inconclusive"] == 0 and s["kill"] == "round 3 stands"
    refused = [r for r in res["rows"] if r["class"] == "REFUSED"]
    assert [(r["id"], r["qualified"]) for r in refused] == [("M11", True)]
    # the cross-check: every row's JuliaSyntax last line lies in its Meta.parseall LineNumberNode bounds
    assert all(r["L"] <= r["julia_last_line"] <= r["U"] for r in res["rows"])
    assert res["edge"] == D.edge_check(res["rows"]) and all(e["as_expected"] for e in res["edge"])
    assert s["edge"]["classes"] == {"EQUAL": 2, "WIDER": 4, "NARROWER": 1, "REFUSED": 0, "COUNT": 0,
                                         "JULIA PARSE ERROR": 0}


def test_markdown_is_the_json(D, res):
    assert OUT_MD.read_text() == D.markdown(res)


def test_prepass_side_recomputed(D, res):
    """Without Julia: the pre-pass half of every row is what scan_file gives today."""
    files = D.inputs()
    for p in files:
        name = D.rel(p)
        rows = [r for r in res["rows"] if r["file"] == name]
        pp = D.prepass_side(name.split("/", 3)[-1] if name.startswith("toys/a1/") else p.name,
                            p.read_text(encoding="utf-8"))
        assert [(x["line"], x["outcome"], x.get("last_line")) for x in pp] == \
            [(r["line"], r["prepass"], r.get("prepass_last_line")) for r in rows if "prepass" in r], name


def test_rerun_matches_record(D, tmp_path):
    if D.julia_bin() is None:
        pytest.skip("no Julia binary (CI has none); the differential needs it")
    assert D.main(["--outdir", str(tmp_path)]) == 0
    assert (tmp_path / "julia_scope_diff.json").read_bytes() == OUT_JSON.read_bytes()
    assert (tmp_path / "JULIA_SCOPE_DIFF.md").read_bytes() == OUT_MD.read_bytes()
