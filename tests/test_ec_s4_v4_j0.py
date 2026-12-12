"""J0 (entry benchmark/prereg/20261212T083100Z-ec-s4-v4-j0-gate.md): no reader yes unless Julia loads and runs the
flux and agrees with the reader's exact value of what it read. A precondition, NOT a proof. Unit cases of the gate on
J0's own fixture packages (tests/fixtures/j0) with the reader's real reading and constructed Julia results; the
scorer-hole correction (entry 20261212T083000Z) and its rescore; the J0 records by sha256 and rescored from the run
files; a live Julia check that skips without Julia and StaticArrays."""
import hashlib
import json
import struct
import sys
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
V4 = ROOT / "benchmark" / "ec_s4" / "v4"
FIX = ROOT / "tests" / "fixtures" / "j0"
PREREG = ROOT / "benchmark" / "prereg"
ENTRY = PREREG / "20261212T083100Z-ec-s4-v4-j0-gate.md"
CORRECTION = PREREG / "20261212T083000Z-ec-s4-v4-scorer-hole-correction.md"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _mod(name):
    sys.path.insert(0, str(V4))
    try:
        return __import__(name)
    finally:
        sys.path.remove(str(V4))


@pytest.fixture(scope="module")
def G():
    return _mod("j0_gate")


@pytest.fixture(scope="module")
def ec_reading(G):
    """The a6 and a4 stacks' rows on the EC control fixture (the reader's real certificate, evaluated by J0)."""
    return {s: G.reader_sub(s, "dir", [str(FIX / "ec_control")])[0] for s in ("a6", "a4")}


def _hex(x: float) -> str:
    return struct.pack(">d", x).hex()


def julia_from_exact(G, row, scale=None, big=True, which="src/flux.jl:1", big_which=None):
    """A Julia result whose Float64 values are the exact values rounded (times `scale(point, k)` if given)."""
    pts, bpts = [], []
    for i, r in enumerate(row["exact"]["points"]):
        vals = []
        for k, e in enumerate(r["e"]):
            x = float(e)
            if scale:
                x = scale(i, k, x)
            vals.append(_hex(x))
        pts.append({"ok": vals})
        bpts.append({"ok": ["b:" + e for e in r["e"]]})
    out = {"outcome": "ran", "float64": {"which": which, "points": pts}, "bigfloat": {"points": bpts}}
    if big:
        out["bigfloat"]["which"] = big_which or which
    return out


# ------------------------------------------------------------------------------------------------ entries, harness

def test_entries_pin_the_harness():
    e, c = ENTRY.read_text(), CORRECTION.read_text()
    assert "NOT a proof" in e and "N = 12" in e and "1e-8 M_k" in e and "1e-60 M_k" in e
    assert "not materialisable" in e and "callee matching is out of scope for J0" in e
    assert sha(V4 / "rescore_scorer_hole.py") in c and sha(V4 / "run_toys_f5.py") in c and sha(V4 / "run_toys_ix.py") in c
    for f in ("julia_blind1.py", "julia_f5.py", "julia_a6.py", "step2_a7.py", "run_toys_a2.py", "svector_ctor.py",
              "a7_allowlist.py", "dispatch_unique.py", "overload_a4.py", "tripwire_v4.py", "out/j0/yes_verdicts.json"):
        assert sha(V4 / f) in e, f


def test_points_are_julia_blind1_P(G):
    JB = _mod("julia_blind1")
    for s in ("euler1d", "burgers"):
        assert G.points(s) == JB.point_sets(s)["P"][0] and len(G.points(s)) == 28


# ------------------------------------------------------------------------------------------------ the gate's cases

def test_ec_control_stays_verified(G, ec_reading):
    r = ec_reading["a6"]
    assert r["verdict_now"] == "VERIFIED" and r["method_loc"] == "src/flux.jl:1"
    g = G.gate("VERIFIED", "euler1d", r, julia_from_exact(G, r))
    assert g["verdict"] == "VERIFIED" and g["reason"] is None and g["counted"] == 28
    assert g["bigfloat_only_points"] == []


def test_ec_control_verified_under_counts_only_points_in_its_hypothesis(G, ec_reading):
    r = ec_reading["a4"]
    assert r["verdict_now"] == "VERIFIED-UNDER"
    g = G.gate("VERIFIED-UNDER", "euler1d", r, julia_from_exact(G, r))
    assert g["verdict"] == "VERIFIED-UNDER" and g["counted"] == 24          # the 4 equal pairs are on the diagonal
    # a throw at an uncounted point (outside the hypothesis) is not counted; at a counted one it is
    j = julia_from_exact(G, r)
    j["float64"]["points"][27] = {"threw": "DomainError: x"}
    assert G.gate("VERIFIED-UNDER", "euler1d", r, j)["verdict"] == "VERIFIED-UNDER"
    assert G.gate("VERIFIED", "euler1d", r, j)["reason"] == "J0: threw DomainError"


def test_too_few_points(G, ec_reading):
    r = json.loads(json.dumps(ec_reading["a4"]))
    for p in r["exact"]["points"][:13]:
        p["holds"] = False
    g = G.gate("VERIFIED-UNDER", "euler1d", r, julia_from_exact(G, r))
    assert g["verdict"] == "UNKNOWN" and g["reason"] == "J0: too few points" and g["counted"] == 11


def test_throwing_package_with_verified_is_unknown(G, ec_reading):
    r = ec_reading["a6"]
    j = julia_from_exact(G, r)
    j["float64"]["points"][3] = {"threw": "MethodError: no method matching ln_mean(::Float64, ::Int64)"}
    g = G.gate("VERIFIED", "euler1d", r, j)
    assert (g["verdict"], g["reason"]) == ("UNKNOWN", "J0: threw MethodError")
    for dead in ({"outcome": "threw", "error": "Timeout: no result after 600 s"},
                 {"outcome": "threw", "error": "ProcessDied: exit 1: ..."}, None):
        assert G.gate("VERIFIED", "euler1d", r, dead)["verdict"] == "UNKNOWN"


def test_load_failure_is_unknown(G, ec_reading):
    g = G.gate("VERIFIED", "euler1d", ec_reading["a6"],
               {"outcome": "failed to load", "error": "UndefVarError: `x` not defined"})
    assert (g["verdict"], g["reason"]) == ("UNKNOWN", "J0: threw UndefVarError")


def test_value_mismatch_is_unknown_without_bigfloat_route(G, ec_reading):
    r = ec_reading["a6"]
    j = julia_from_exact(G, r, scale=lambda i, k, x: x * 1.001 if (i, k) == (5, 1) else x)
    g = G.gate("VERIFIED", "euler1d", r, j)
    assert (g["verdict"], g["reason"]) == ("UNKNOWN", "J0: differential") and "above the loose bound" in g[
        "reason_detail"]


def test_rounding_only_mismatch_passes_by_bigfloat(G, ec_reading):
    r = ec_reading["a6"]
    j = julia_from_exact(G, r, scale=lambda i, k, x: x * (1 + 1e-10) if (i, k) == (2, 0) else x)
    g = G.gate("VERIFIED", "euler1d", r, j)
    assert g["verdict"] == "VERIFIED" and g["bigfloat_only_points"] == [3]
    # not generic (BigFloat picks another method): no route
    j2 = julia_from_exact(G, r, scale=lambda i, k, x: x * (1 + 1e-10) if (i, k) == (2, 0) else x,
                          big_which="src/flux.jl:30")
    assert G.gate("VERIFIED", "euler1d", r, j2)["reason"] == "J0: differential"
    # BigFloat that does not agree to 1e-60 M: no pass
    j3 = julia_from_exact(G, r, scale=lambda i, k, x: x * (1 + 1e-10) if (i, k) == (2, 0) else x)
    j3["bigfloat"]["points"][2]["ok"][0] = "b:" + str(float(r["exact"]["points"][2]["e"][0]))
    assert G.gate("VERIFIED", "euler1d", r, j3)["reason"] == "J0: differential"


def test_different_method(G, ec_reading):
    g = G.gate("VERIFIED", "euler1d", ec_reading["a6"], julia_from_exact(G, ec_reading["a6"], which="src/flux.jl:2"))
    assert g["reason"] == "J0: different method"


def test_refuted_and_unknown_untouched(G, ec_reading):
    for v in ("REFUTED", "UNKNOWN"):
        assert G.gate(v, "euler1d", ec_reading["a6"], None)["verdict"] == v


def test_no_exact_value_and_not_materialisable(G, ec_reading):
    assert G.gate("VERIFIED", "euler1d", {"error": "no reading", "method_loc": "src/flux.jl:1"}, julia_from_exact(G, ec_reading["a6"]))[
        "reason"] == "J0: no exact value"
    r = json.loads(json.dumps(ec_reading["a6"]))
    r["exact"]["points"][4] = {"error": "no exact value for node 7 (opaque ln)"}
    assert G.gate("VERIFIED", "euler1d", r, julia_from_exact(G, ec_reading["a6"]))["reason"] == "J0: no exact value"
    g = G.gate("VERIFIED", None, {}, None, "round 2: no bytes on record")
    assert g["reason"] == "J0: not materialisable"
    assert G.gate("VERIFIED", "euler2d", ec_reading["a6"], None)["reason"] == "J0: no points"


def test_exact_evaluation_against_a_hand_value(G):
    """The trace evaluator: rationals exact, the log mean at 256 bits, its extension on equal arguments."""
    import mpmath as mp
    nodes = [["atom", "rho_L"], ["atom", "rho_R"], ["ln_mean", 0, 1], ["const", "1/3"], ["mul", 2, 3],
             ["ln_mean", 0, 0]]
    vals = {"rho_L": Fraction(2), "rho_R": Fraction(1)}
    (v, w), _, _ = G.evaluate_trace(nodes, vals, [4, 5])
    with mp.workprec(256):
        assert abs(v - 1 / (3 * mp.log(2))) < mp.mpf(10) ** -70
    assert w == 2
    with pytest.raises(G.NoExact):
        G.evaluate_trace([["opaque", "ln", 1]], {}, [0])


def test_materialiser_bytes_and_wrapper(G, tmp_path):
    src = {"files": {"src/flux.jl": "f(x) = x\n", "src/eq.jl": "struct E\n  gamma::Float64\nend\n"}, "ext": {}}
    w = G.materialise(src, tmp_path)
    assert w["files"]["src/flux.jl"] == hashlib.sha256(b"f(x) = x\n").hexdigest()
    text = (tmp_path / "src" / "ToyPkg.jl").read_text()
    assert text == 'module ToyPkg\nusing StaticArrays\ninclude("eq.jl")\ninclude("flux.jl")\nend\n'
    assert w["wrapper_sha256"] == hashlib.sha256(text.encode()).hexdigest()
    assert G.materialisable(w["files"], dict(w["files"])) is None
    assert "no bytes on record" in G.materialisable(w["files"], {"src/flux.jl": w["files"]["src/flux.jl"]})
    assert "on record" in G.materialisable(w["files"], {k: "0" * 64 for k in w["files"]})
    assert "round 2" in G.key_source("r2A", "00000")["none"]


# ------------------------------------------------------------------------------------------------ scorer hole

def test_scorer_hole_fixed_and_rescored():
    RF, RX = _mod("run_toys_f5"), _mod("run_toys_ix")
    for lab in ("driver failed", "timeout", "error"):
        assert RF.false_verdict("VERIFIED", {"label": lab}) is True
        assert RF.false_verdict("UNKNOWN", {"label": lab}) is False
    with pytest.raises(ValueError):
        RF.false_verdict("VERIFIED", {"label": "something else"})
    assert RF.false_verdict("VERIFIED", None) is None                    # no Julia record at all: not scored
    jl = {"svector": {"got": "driver failed"}, "vector": {"got": "reference"}}
    assert RX.false_verdict({"counted": "VERIFIED"}, jl) == "false VERIFIED"
    with pytest.raises(ValueError):
        RX.false_verdict({"counted": "VERIFIED"}, {"svector": {"got": "odd"}, "vector": {"got": "reference"}})
    R = _mod("rescore_scorer_hole")
    res = R.rescore()
    assert len(res) == 6 and sum(r["changed"] for r in res.values()) == 0
    assert R.main(check=True) == 0


def test_faults_row_for_the_scorer_hole():
    t = (ROOT / "docs" / "FAULTS.md").read_text()
    row = next(l for l in t.splitlines() if l.startswith("| 2026-12-12 | Our scorer, not the checker"))
    assert "RESCORE_SCORER_HOLE.md" in row and "0 false-verdict flags changed" in row and row.endswith("| fixed |")


# ------------------------------------------------------------------------------------------------ live Julia

def _julia_ready(G):
    jl = G.julia_bin()
    return jl if jl and G.julia_versions(jl) else None


def test_julia_live_on_fixtures(G):
    if not _julia_ready(G):
        pytest.skip("no Julia, or StaticArrays not loadable in the J0 depot")
    got = {}
    for name in ("ec_control", "throws", "load_fail", "mismatch", "rounding", "burgers_ec"):
        reader = FIX / ("ec_control" if name in ("throws", "load_fail", "mismatch") else name)
        got[name] = G.j0_dir(FIX / name, "a6", "VERIFIED", reader)["gate"]
    assert got["ec_control"]["verdict"] == "VERIFIED" and got["burgers_ec"]["verdict"] == "VERIFIED"
    assert got["throws"]["reason"] == "J0: threw ErrorException"
    assert got["load_fail"]["reason"] == "J0: threw UndefVarError"
    assert got["mismatch"]["reason"] == "J0: differential"
    assert got["rounding"]["verdict"] == "VERIFIED" and len(got["rounding"]["bigfloat_only_points"]) == 28


# ------------------------------------------------------------------------------------------------ the records

RECORD = PREREG / "20261212T101600Z-ec-s4-v4-j0-record.md"
DEPOT_CORRECTION = PREREG / "20261212T101500Z-ec-s4-v4-j0-depot-correction.md"
OUTJ = V4 / "out" / "j0"
RECORDS = {"J0_RESULTS.md": "53c7272c154cc07cc1c569fff3febebff409d00bfaafc1581f5e26c0b9286b6a",
           "j0_results.json": "9a023970d2cfa20ddedc6ba172d03125868a7a905636a48f0810425c1e5678bf",
           "run/packages.json": "d41cc30eed546fcd9cbb2bdd4f8695673165fa3310d87428ce01d3018fbc6d2a",
           "RESCORE_SCORER_HOLE.md": "47daee9c8bfe4e9308ca0c7aeeaa22ec083ec8fdda3f3fc5badd4776c473ae00",
           "rescore_scorer_hole.json": "f80f7233c8e01ff81c816b719958af311ae58429c58ad976bb56798dfa8cdb40"}


def test_records_by_sha256():
    r = RECORD.read_text()
    for f, h in RECORDS.items():
        assert sha(OUTJ / f) == h, f
        assert h in r, f
    assert sha(V4 / "j0_env_rerun.py") in DEPOT_CORRECTION.read_text()
    assert len(list((OUTJ / "run" / "julia_run1").glob("*.json"))) == 31


def test_rescoring_from_the_run_files_reproduces_the_report(G, tmp_path, monkeypatch):
    """The gate and the report rerun from out/j0/run/ alone (no reader, no Julia) give the committed files."""
    RP = _mod("j0_report")
    monkeypatch.setattr(RP, "OUT", tmp_path)
    RP.write(G.results())
    for f in ("J0_RESULTS.md", "j0_results.json"):
        assert (tmp_path / f).read_bytes() == (OUTJ / f).read_bytes(), f


def test_record_counts():
    d = json.loads((OUTJ / "j0_results.json").read_text())
    s, rows = d["summary"], d["rows"]
    assert (s["rows_yes"], s["kept"], s["refused"]) == (2436, 358, 2078)
    assert s["reasons"] == {"differential": 26, "threw": 97, "too few points": 4, "no points": 12,
                            "not materialisable": 1939}
    assert all(v["after"] == 0 for v in s["false_yes"].values())
    assert {k: v["before"] for k, v in s["false_yes"].items() if v["before"]} == {
        "f5 / a6": 17, "f5 / a4": 17, "a7 / a6": 11, "a7 / a4": 11, "blind1 / a6": 22, "blind1 / a4": 25}
    assert s["over_refusals"] == 0 and (s["bigfloat_only_verdicts"], s["bigfloat_only_points"]) == (4, 112)
    # every yes the papers call false is refused; the two kept (Z8, Z9) are not called false by the paper
    assert s["cited_false_yes"] == 104
    assert sorted(x.split()[1] for x in s["cited_false_not_refused"]) == ["Z8", "Z9"]
    assert all(r["j0_verdict"] == "UNKNOWN" for r in rows if r["set"].startswith("r2"))
    # REFUTED / UNKNOWN untouched
    assert all(r["j0_verdict"] == r["verdict"] for r in rows if r["verdict"] not in ("VERIFIED", "VERIFIED-UNDER"))
