"""J0 (entry benchmark/prereg/20261212T083100Z-ec-s4-v4-j0-gate.md): no reader yes unless Julia loads and runs the
flux and agrees with the reader's exact value of what it read. A precondition, NOT a proof. Unit cases of the gate on
J0's own fixture packages (tests/fixtures/j0) with the reader's real reading and constructed Julia results; the
scorer-hole correction (entry 20261212T083000Z) and its rescore; the J0 records by sha256 and rescored from the run
files; a live Julia check that skips without Julia and StaticArrays."""
import hashlib
import json
import math
import struct
from fractions import Fraction
from pathlib import Path

import pytest
from conftest import assert_moved_under_entry
from ec_s4_modules import ec_s4_modules, load

ROOT = Path(__file__).resolve().parents[1]
V4 = ROOT / "benchmark" / "ec_s4" / "v4"
FIX = ROOT / "tests" / "fixtures" / "j0"
PREREG = ROOT / "benchmark" / "prereg"
ENTRY = PREREG / "20261212T083100Z-ec-s4-v4-j0-gate.md"
CORRECTION = PREREG / "20261212T083000Z-ec-s4-v4-scorer-hole-correction.md"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


@pytest.fixture(scope="module", autouse=True)
def v4_modules():
    """The file's own v4 modules, shared by every `_mod` call here and gone after its last test."""
    with ec_s4_modules(V4):
        yield


def _mod(name):
    return load(name)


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



def test_faults_rows_for_round_two_unstored_and_the_j0_depot():
    """Three harness rows of 2026-12-12, the scorer hole's family: round 2's cases were not stored (all 963 of its
    cases with a yes 'not materialisable' in J0; fixed by round 2, stored, out/r2_stored/), J0 run 1's depot lacked
    MuladdMacro (34 yes verdicts refused for the environment alone, all kept after the correction), and J0's driver
    does not call the normal-direction signature (33 round-2-stored cases untested by J0 alone; fixed for round 2,
    stored, by J0b, RECORD 20261212T172939Z). J0's figures stay, labelled J0 alone, and J0b's sit next to them; the
    same in docs/TRUST.md."""
    t = (ROOT / "docs" / "FAULTS.md").read_text()
    r2 = next(l for l in t.splitlines() if l.startswith("| 2026-12-12 | Our record, not the reader"))
    for said in ("963 cases with a yes (1939 (key, stack) rows)", "not materialisable", R2S_SENTENCE, R2S_J0B_SENTENCE,
                 "benchmark/prereg/20261212T172939Z-ec-s4-v4-j0b-r2-record.md",
                 "benchmark/prereg/20261212T095148Z-ec-s4-v4-round-2-stored.md",
                 "benchmark/prereg/20261212T115759Z-ec-s4-v4-round-2-stored-record.md",
                 "benchmark/prereg/20261212T124725Z-ec-s4-v4-round-2-stored-storage-note.md",
                 "`benchmark/ec_s4/v4/out/r2_stored/`", "does not re-label the original run"):
        assert said in r2, said
    assert r2.endswith("| fixed |")
    for f in ("20261212T095148Z-ec-s4-v4-round-2-stored.md", "20261212T115759Z-ec-s4-v4-round-2-stored-record.md",
              "20261212T124725Z-ec-s4-v4-round-2-stored-storage-note.md"):
        assert (ROOT / "benchmark" / "prereg" / f).exists(), f
    dep = next(l for l in t.splitlines() if l.startswith("| 2026-12-12 | Our harness, not the reader"))
    assert "20261212T101500Z-ec-s4-v4-j0-depot-correction.md" in dep and dep.endswith("| fixed |")
    nd = next(l for l in t.splitlines() if l.startswith("| 2026-12-12 | Our J0 driver, not the reader"))
    assert "33 cases of round 2, stored (99 rows" in nd and nd.endswith("| fixed for round 2, stored |")
    for said in ("untested by J0 alone", "`benchmark/ec_s4/v4/j0b_gate.py`", "`benchmark/ec_s4/v4/r2_stored_j0b.py`",
                 "benchmark/prereg/20261212T172939Z-ec-s4-v4-j0b-r2-record.md", "item 5", "all are kept",
                 "All 33 are labelled EC"):
        assert said in nd, said
    trust = " ".join((ROOT / "docs" / "TRUST.md").read_text().split())
    assert R2S_SENTENCE in trust and R2S_J0B_SENTENCE in trust
    for doc in (t, trust):     # the round-2 untested count is J0's alone wherever it is said
        assert "801 are untested, not failed" not in doc and "among those checked." not in doc
    res = (OUTJ.parent / "r2_stored" / "RESULTS.md").read_text()
    assert "burgers_n / J0: threw MethodError: 99" in res and "f(u_ll, u_rr, 1, equations)" in res
    rows = json.loads((OUTJ / "j0_results.json").read_text())["rows"]
    yes = [r for r in rows if r["group"] in ("yes", "blind1") and r["verdict"] in ("VERIFIED", "VERIFIED-UNDER")]
    r2 = [r for r in yes if r["set"].startswith("r2")]
    assert all(r["j0_reason"] == "J0: not materialisable" for r in r2)
    assert (len(r2), len({(r["set"], r["id"]) for r in r2})) == (1939, 963)
    depot = [r for r in yes if "20261212T101500Z" in r["julia_env_source"]]
    assert len(depot) == 34 and all(r["j0_verdict"] in ("VERIFIED", "VERIFIED-UNDER") for r in depot)
    assert len(list((OUTJ / "run" / "julia_run1").glob("*.json"))) == 31


R2S_SENTENCE = ("Round 2 gave a yes on 963 cases (the same cases under every reader stack). J0 alone checked 162 of "
                "them end to end and kept all 162; the other 801 are untested by J0 alone, not failed: 768 are on "
                "equations J0 has no point builder for (2D/3D Euler, shallow water), 33 use the normal-direction "
                "signature J0's driver does not call (harness fault, FAULTS row). 0 false yes among those J0 checked.")
# J0b on round 2, stored (RECORD 20261212T172939Z): every sentence citing its 963 of 963 kept says, in the same
# sentence, that all 963 yes cases are labelled EC (coverage, not the power to refuse a false yes)
R2S_J0B_SENTENCE = ("then ran all 963 yes cases (2889 rows) and kept all 963, refusing 0, but every one of the 963 yes "
                    "cases is labelled EC, so this run measures J0b's coverage, not its power to refuse a false yes")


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
ADDENDUM = PREREG / "20261212T101700Z-ec-s4-v4-j0-julia-version-addendum.md"
MYVEC_CORRECTION = PREREG / "20261212T101800Z-ec-s4-v4-j0-myvec-correction.md"
MACRO_RERUN = PREREG / "20261212T112203Z-ec-s4-v4-j0-macro-rerun.md"
B07_RERUN = PREREG / "20261212T121854Z-ec-s4-v4-j0-b07-rerun.md"
OWN_EC = PREREG / "20261213T102727Z-ec-s4-v4-j0-own-ec-non-finite.md"
OWN_EC_RECORD = PREREG / "20261213T103818Z-ec-s4-v4-j0-own-ec-record.md"
OUTJ = V4 / "out" / "j0"
# j0_report.py as entries 101700Z, 112203Z and 121854Z name it; amendment 20261213T102727Z changed own_ec after them
REPORT_BEFORE_OWN_EC = "2520f43336175c1a97fa4029ab9ee5c694dc7ffdb48167effc8228cfeb54b1a0"
# the report as the RECORD saw it is kept in out/j0/record_20261212T101600Z/ (the addendum regenerated it with the
# Julia version on every row; nothing else moved)
RECORDS = {"record_20261212T101600Z/J0_RESULTS.md": "53c7272c154cc07cc1c569fff3febebff409d00bfaafc1581f5e26c0b9286b6a",
           "record_20261212T101600Z/j0_results.json": "9a023970d2cfa20ddedc6ba172d03125868a7a905636a48f0810425c1e5678bf",
           "run/packages.json": "d41cc30eed546fcd9cbb2bdd4f8695673165fa3310d87428ce01d3018fbc6d2a",
           "RESCORE_SCORER_HOLE.md": "47daee9c8bfe4e9308ca0c7aeeaa22ec083ec8fdda3f3fc5badd4776c473ae00",
           "rescore_scorer_hole.json": "f80f7233c8e01ff81c816b719958af311ae58429c58ad976bb56798dfa8cdb40"}
VERSION_FIELDS = ("julia_version", "staticarrays_version", "depot_manifest_sha256", "julia_env_source")


def test_records_by_sha256():
    r = RECORD.read_text()
    for f, h in RECORDS.items():
        assert sha(OUTJ / f) == h, f
        assert h in r, f
    assert sha(V4 / "j0_env_rerun.py") in DEPOT_CORRECTION.read_text()
    assert len(list((OUTJ / "run" / "julia_run1").glob("*.json"))) == 31
    a, m, b = ADDENDUM.read_text(), MACRO_RERUN.read_text(), B07_RERUN.read_text()
    for f in ("J0_RESULTS.md", "j0_results.json"):
        assert sha(OUTJ / "addendum_20261212T101700Z" / f) in a, f   # the addendum's report, kept
        assert sha(OUTJ / "addendum_20261212T101700Z" / f) in m, f
        assert sha(OUTJ / "macro_20261212T112203Z" / f) in m, f      # the report after the macro rerun, kept
        assert sha(OUTJ / "macro_20261212T112203Z" / f) in b, f
        assert sha(OUTJ / "b07_20261212T121854Z" / f) in b, f       # the report after the B07 rerun, kept
        assert sha(OUTJ / "b07_20261212T121854Z" / f) in OWN_EC.read_text(), f
        assert sha(OUTJ / f) in OWN_EC_RECORD.read_text(), f        # the report after the own_ec amendment
    assert sha(V4 / "j0_gate.py") in a and sha(V4 / "j0_gate.py") in m and sha(V4 / "j0_gate.py") in b
    assert REPORT_BEFORE_OWN_EC in a and REPORT_BEFORE_OWN_EC in m and REPORT_BEFORE_OWN_EC in b
    assert_moved_under_entry("benchmark/ec_s4/v4/j0_report.py", REPORT_BEFORE_OWN_EC, OWN_EC.name)
    assert sha(V4 / "j0_macro_rerun.py") in m
    assert sha(V4 / "j0_b07_rerun.py") in b
    assert len(list((OUTJ / "run" / "julia_pre14").glob("*.json"))) == 8
    assert len(list((OUTJ / "run" / "julia_preb07").glob("*.json"))) == 1


def test_regenerated_report_moved_only_the_version_fields():
    """The addendum's report equals the RECORD's row for row, apart from the four version fields (and the summary's
    julia_envs)."""
    old = json.loads((OUTJ / "record_20261212T101600Z" / "j0_results.json").read_text())
    new = json.loads((OUTJ / "addendum_20261212T101700Z" / "j0_results.json").read_text())
    assert [{k: v for k, v in r.items() if k not in VERSION_FIELDS} for r in new["rows"]] == old["rows"]
    s = dict(new["summary"])
    s.pop("julia_envs")
    assert s == old["summary"]


def test_own_ec_amendment_moved_only_two_labels():
    """The report after amendment 20261213T102727Z equals the B07 rerun's (kept in b07_20261212T121854Z/) apart
    from own_julia_ec on B32 and lm_bad_21 (not EC -> EC) and the summary's list of kept-not-EC rows; no J0 verdict,
    reason or count moves."""
    old = json.loads((OUTJ / "b07_20261212T121854Z" / "j0_results.json").read_text())
    new = json.loads((OUTJ / "j0_results.json").read_text())
    moved = {("blind1", "B32", "a4"), ("c3", "lm_bad_21", "a4")}
    assert len(old["rows"]) == len(new["rows"])
    for a, b in zip(old["rows"], new["rows"]):
        if (a["set"], a["id"], a["stack"]) in moved:
            assert (a["own_julia_ec"], b["own_julia_ec"]) == ("not EC", "EC")
            a, b = {**a, "own_julia_ec": None}, {**b, "own_julia_ec": None}
        assert a == b
    so, sn = dict(old["summary"]), dict(new["summary"])
    assert sorted(set(so.pop("kept_but_own_julia_not_ec")) - set(sn.pop("kept_but_own_julia_not_ec"))) == [
        "blind1 B32 (a4)", "c3 lm_bad_21 (a4)"]
    assert so == sn


def test_julia_version_on_every_verdict(G):
    d =json.loads((OUTJ / "j0_results.json").read_text())
    rows = d["rows"]
    assert all(r["julia_version"] == "1.10.14" and r["staticarrays_version"] == "1.9.26" for r in rows)
    ran = [r for r in rows if not r["julia_env_source"].startswith("no Julia process")]
    assert {r["depot_manifest_sha256"] for r in ran} == {G.MANIFEST_RUN1, G.MANIFEST_CORRECTED}
    corrected = [r for r in ran if r["depot_manifest_sha256"] == G.MANIFEST_CORRECTED]
    assert sum("stamped" in r["julia_env_source"] for r in corrected) == 34   # the depot correction's rerun
    # the macro rerun (14) and the B07 rerun (2)
    assert sum(r["julia_env_source"] == "recorded by the run (env)" for r in corrected) == 16
    assert len(corrected) == 50
    pinned = [r for r in rows if r not in ran]
    assert len(pinned) == 1951 and all(r["depot_manifest_sha256"] is None for r in pinned)
    assert all(r["j0_reason"] in ("J0: not materialisable", "J0: no points") for r in pinned)
    md = (OUTJ / "J0_RESULTS.md").read_text()
    head = md.split("## ")[0]
    assert "Julia 1.10.14, StaticArrays 1.9.26" in head and "Julia 1.13.4" in head and "not measured" in head
    assert "| set | entry | id | stack | group | recorded | J0 | Julia | detail |" in md
    assert _mod("j0_report").PIN_NOTE in ADDENDUM.read_text().replace("\n  ", " ")


def test_gate_writes_the_version_into_every_new_result(G, tmp_path, monkeypatch):
    """run_julia_side (Julia and the run replaced by stand-ins) writes the environment into the result file, and
    results() carries it to the row as recorded."""
    env = {"julia_version": "1.10.14", "staticarrays_version": "1.9.26", "depot_manifest_sha256": "ab" * 32,
           "julia_version_output": "julia version 1.10.14"}
    monkeypatch.setattr(G, "RUN", tmp_path)
    monkeypatch.setattr(G, "julia_bin", lambda: "julia")
    monkeypatch.setattr(G, "julia_env_record", lambda jl: env)
    monkeypatch.setattr(G, "run_julia", lambda *a: {"outcome": "failed to load", "error": "UndefVarError: x"})
    row = next(s for s in G.scope() if (s["set"], s["id"], s["stack"]) == ("a3prime", "lnmean_promote_forward", "a6"))
    G.run_julia_side([row])
    (f,) = list((tmp_path / "julia").glob("*.json"))
    obj = json.loads(f.read_text())
    assert obj["env"] == env and obj["julia_version"] == "1.10.14 StaticArrays 1.9.26"
    (r,) = G.results([row])
    assert r["julia_env"] == env | {"source": "recorded by the run (env)"}
    # a run-1 file (version string only): Julia / StaticArrays recorded, the Manifest stamped and labelled so
    e = G.env_of_result({"julia_version": "1.10.14 StaticArrays 1.9.26"}, "no-such-run1-copy")
    assert e["depot_manifest_sha256"] == G.MANIFEST_RUN1 and "stamped" in e["source"]
    with pytest.raises(ValueError):
        G.parse_versions("1.10.14")


def test_julia_env_live(G):
    if not _julia_ready(G):
        pytest.skip("no Julia, or StaticArrays not loadable in the J0 depot")
    env = G.julia_env_record(G.julia_bin())
    assert (env["julia_version"], env["staticarrays_version"]) == (G.JULIA_PIN, G.STATICARRAYS_PIN)
    assert env["julia_version_output"] == f"julia version {G.JULIA_PIN}"
    assert env["depot_manifest_sha256"] == G.MANIFEST_CORRECTED


# ------------------------------------------------------------------------------------------------ MyVec rows

MYVEC_KEYS = (("a3prime", "lnmean_promote_forward"), ("c3", "lm_ok_11"))


def test_myvec_is_defined_in_no_file_of_the_fragment(G):
    """The 3 rows the RECORD put down to J0's wrapper include order (a3prime lnmean_promote_forward, c3 lm_ok_11 in
    both stacks): the type MyVec is used in a method signature and defined nowhere in the fragment, so no include
    order can load it (entry 20261212T101800Z). The fragment's bytes are the ones on record."""
    import re
    for set_, id_ in MYVEC_KEYS:
        src = G.key_source(set_, id_)
        files = dict(src["files"]) | dict(src["ext"])
        text = "\n".join(files.values())
        assert "x::MyVec" in text
        assert not re.search(r"(struct|abstract type|primitive type|const)\s+MyVec\b|^\s*MyVec\s*=", text, re.M)
        assert sorted(files) == ["src/flux.jl", "src/math.jl"]
    jd = G.load_julia_side()
    outs = {jd[k]["julia"]["error"] for k in jd if k[:2] in MYVEC_KEYS}
    assert outs == {"UndefVarError: UndefVarError: `MyVec` not defined"}


def test_myvec_fragment_fails_in_every_include_order_live(G, tmp_path):
    if not _julia_ready(G):
        pytest.skip("no Julia, or StaticArrays not loadable in the J0 depot")
    import itertools
    import subprocess
    src = G.key_source(*MYVEC_KEYS[0])
    for n, order in enumerate(itertools.permutations(sorted(src["files"]))):
        d = tmp_path / str(n)
        for rel, t in src["files"].items():
            (d / rel).parent.mkdir(parents=True, exist_ok=True)
            (d / rel).write_text(t)
        (d / "src" / "ToyPkg.jl").write_text("module ToyPkg\nusing StaticArrays\n"
                                             + "".join(f'include("{r[4:]}")\n' for r in order) + "end\n")
        cp = subprocess.run([G.julia_bin(), "--startup-file=no", "-e", f'include("{d}/src/ToyPkg.jl"); print("ok")'],
                            capture_output=True, text=True, env=G.julia_env(), timeout=600)
        assert cp.stdout.strip() != "ok" and "`MyVec` not defined" in cp.stderr, order


# ------------------------------------------------------------------------------------------------ macro rerun

def test_macro_rows_rerun_on_the_corrected_depot_fail_the_same_way(G):
    """Entry 20261212T112203Z: the 14 undefined-macro rows (8 package contents) rerun on the corrected depot; the
    run-1 results are kept in julia_pre14/, each rerun result equals its kept one and records the corrected depot,
    and the 14 rows (with the 3 MyVec rows: 17) stay refused as threw UndefVarError."""
    M = _mod("j0_macro_rerun")
    names = M.result_names()
    assert len(names) == 8
    run = OUTJ / "run"
    assert sorted(p.stem for p in (run / "julia_pre14").glob("*.json")) == names
    for n in names:
        before = json.loads((run / "julia_pre14" / f"{n}.json").read_text())
        after = json.loads((run / "julia" / f"{n}.json").read_text())
        assert "env" not in before and before["julia"] == after["julia"]
        assert after["julia"]["outcome"] == "failed to load"
        assert any(mk in after["julia"]["error"] for mk in M.MARKS)
        assert after["env"]["depot_manifest_sha256"] == G.MANIFEST_CORRECTED
        assert (after["env"]["julia_version"], after["env"]["staticarrays_version"]) == ("1.10.14", "1.9.26")
    rows = json.loads((OUTJ / "j0_results.json").read_text())["rows"]
    macro = [r for r in rows if (r["set"], r["id"]) in M.KEYS]
    myvec = [r for r in rows if (r["set"], r["id"]) in MYVEC_KEYS]
    assert (len(macro), len(myvec)) == (14, 3)
    for r in macro + myvec:
        assert (r["j0_verdict"], r["j0_reason"], r["julia_outcome"]) == (
            "UNKNOWN", "J0: threw UndefVarError", "failed to load")
    assert all(r["depot_manifest_sha256"] == G.MANIFEST_CORRECTED for r in macro)
    m = MACRO_RERUN.read_text()
    assert "refused: fragment does not load as written" in m and "J0 keeps 358" in m


def test_b07_rerun_on_the_corrected_depot_fails_the_same_way(G):
    """Entry 20261212T121854Z: blind1 B07 (both stacks, one package content), refused for an undefined `@muladd`,
    rerun on the corrected depot; its run-1 result is kept in julia_preb07/, the rerun equals it and records the
    corrected depot, and both rows stay refused. Its only `using MuladdMacro` is in a file nothing includes."""
    M = _mod("j0_b07_rerun")
    names = M.result_names()
    assert len(names) == 1 and names[0].startswith("19393803")
    run = OUTJ / "run"
    before = json.loads((run / "julia_preb07" / f"{names[0]}.json").read_text())
    after = json.loads((run / "julia" / f"{names[0]}.json").read_text())
    assert "env" not in before and before["julia"] == after["julia"]
    assert after["julia"] == {"outcome": "failed to load", "error": "UndefVarError: UndefVarError: `@muladd` not defined"}
    assert after["env"]["depot_manifest_sha256"] == G.MANIFEST_CORRECTED
    assert (after["env"]["julia_version"], after["env"]["staticarrays_version"]) == ("1.10.14", "1.9.26")
    rows = [r for r in json.loads((OUTJ / "j0_results.json").read_text())["rows"]
            if (r["set"], r["id"]) == ("blind1", "B07")]
    assert len(rows) == 2
    for r in rows:
        assert (r["j0_verdict"], r["j0_reason"], r["julia_outcome"]) == (
            "UNKNOWN", "J0: threw UndefVarError", "failed to load")
        assert r["depot_manifest_sha256"] == G.MANIFEST_CORRECTED
    src = V4 / "toys" / "blind1" / "B07" / "src"
    assert "include(\"tooling.jl\")" not in (src / "ToyPkg.jl").read_text()
    assert "using MuladdMacro" in (src / "tooling.jl").read_text() and "@muladd" in (src / "flux.jl").read_text()
    b = B07_RERUN.read_text()
    assert "refused: fragment does not load as written" in b and "J0 keeps 358" in b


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


# ------------------------------------------------------------------------------------------------ own_ec, non-finite

def _burgers_run(G, flux, nan_at=()):
    """A Float64 run of J0 at P for Burgers: flux(ul, ur) at each point, NaN at the indices in nan_at."""
    pts = G.points("burgers")
    return {"outcome": "ran", "float64": {"points": [
        {"ok": [_hex(float("nan") if i in nan_at else flux(p[0], p[1]))]} for i, p in enumerate(pts)]}}


def _ec_burgers(a, b):
    return (a * a + a * b + b * b) / 6


def test_own_ec_all_finite_unchanged(G):
    """Amendment 20261213T102727Z: without a non-finite value the label is the residuals' label, as before."""
    RP = _mod("j0_report")
    assert RP.own_ec(_burgers_run(G, _ec_burgers), "burgers") == {"tadmor": "EC", "all": "EC"}
    central = _burgers_run(G, lambda a, b: (a * a + b * b) / 4)
    assert RP.own_ec(central, "burgers") == {"tadmor": "not EC", "all": "not EC"}


def test_own_ec_nan_only_at_excluded_equal_pairs_is_skipped_by_the_tadmor_label(G):
    """B32-like: NaN only at the 4 equal pairs (indices 24-27), which the tadmor label (VERIFIED-UNDER) excludes."""
    RP = _mod("j0_report")
    run = _burgers_run(G, _ec_burgers, nan_at=range(24, 28))
    assert RP.own_ec(run, "burgers") == {"tadmor": "EC", "all": "not EC"}
    assert RP.own_ec(_burgers_run(G, _ec_burgers, nan_at=(27,)), "burgers") == {"tadmor": "EC", "all": "not EC"}


def test_own_ec_nan_at_a_covered_point_is_not_ec(G):
    """A non-finite value at a point the label covers gives "not EC": each of the 24 distinct pairs on both labels
    (NaN and inf), and each equal pair on the "all" label (the one a VERIFIED row is judged on)."""
    RP = _mod("j0_report")
    for i in range(24):
        assert RP.own_ec(_burgers_run(G, _ec_burgers, nan_at=(i,)), "burgers") == {"tadmor": "not EC",
                                                                                  "all": "not EC"}, i
    for i in range(24, 28):
        assert RP.own_ec(_burgers_run(G, _ec_burgers, nan_at=(i,)), "burgers")["all"] == "not EC", i
    inf = _burgers_run(G, _ec_burgers)
    inf["float64"]["points"][5]["ok"] = [_hex(float("inf"))]
    assert RP.own_ec(inf, "burgers") == {"tadmor": "not EC", "all": "not EC"}


def test_own_ec_exclusion_is_no_wider_than_the_equal_pairs(G, monkeypatch):
    """The tadmor label skips only the 4 exactly equal pairs. A NaN at a distinct pair gives "not EC" however near
    it is to an equal state: P's nearest distinct pair, and a pair one Float64 step apart put in its place."""
    RP = _mod("j0_report")
    pts = G.points("burgers")
    near = min(range(24), key=lambda i: abs(pts[i][0] - pts[i][1]))
    assert RP.own_ec(_burgers_run(G, _ec_burgers, nan_at=(near,)), "burgers")["tadmor"] == "not EC"
    a = pts[near][0]
    nudged = [list(p) for p in pts]
    nudged[near] = [a, math.nextafter(a, math.inf)]
    monkeypatch.setattr(G, "points", lambda system: nudged)
    assert RP.own_ec(_burgers_run(G, _ec_burgers), "burgers")["tadmor"] == "EC"   # finite there: still EC
    assert RP.own_ec(_burgers_run(G, _ec_burgers, nan_at=(near,)), "burgers")["tadmor"] == "not EC"


def test_own_ec_labels_of_the_recorded_non_finite_rows():
    """The three rows whose J0 Float64 run has a non-finite value (amendment 20261213T102727Z item 4): B32 and
    lm_bad_21 (NaN only at the equal pairs) are EC on the tadmor label they are judged on; B34 stays not EC."""
    d = json.loads((OUTJ / "j0_results.json").read_text())
    got = {(r["set"], r["id"], r["stack"]): (r["verdict"], r["own_julia_ec"]) for r in d["rows"]}
    assert got["blind1", "B32", "a4"] == ("VERIFIED-UNDER", "EC")
    assert got["c3", "lm_bad_21", "a4"] == ("VERIFIED-UNDER", "EC")
    assert got["blind1", "B34", "a4"] == ("VERIFIED-UNDER", "not EC")
