"""J0b (amendment benchmark/prereg/20261212T124723Z-ec-s4-v4-j0b-amendment.md): J0 extended to the 2D / 3D Euler,
shallow-water and advection systems and to the normal-direction call form. A precondition, NOT a proof. The point and
atom builders; the gate on J0b's fixture packages (round-2 seed fluxes, tests/fixtures/j0b) with the reader's real
reading and constructed Julia results; J0's recorded euler1d / burgers rows reproduced by J0b's gate from J0's own run
files; live Julia checks that skip without Julia and StaticArrays."""
import hashlib
import json
import struct
from fractions import Fraction
from pathlib import Path

import pytest
from conftest import assert_moved_under_entry
from ec_s4_modules import ec_s4_modules, load

ROOT = Path(__file__).resolve().parents[1]
V4 = ROOT / "benchmark" / "ec_s4" / "v4"
FIX = ROOT / "tests" / "fixtures" / "j0b"
FIX0 = ROOT / "tests" / "fixtures" / "j0"
ENTRY = ROOT / "benchmark" / "prereg" / "20261212T124723Z-ec-s4-v4-j0b-amendment.md"
CORRECTION = ROOT / "benchmark" / "prereg" / "20261212T135945Z-ec-s4-v4-j0b-report-sentence.md"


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
def B():
    return _mod("j0b_gate")


@pytest.fixture(scope="module")
def JG():
    return _mod("j0_gate")


@pytest.fixture(scope="module")
def readings(B):
    """The a6 / a4 stacks' J0b reader rows on the fixtures (the reader's real certificates, evaluated by J0b)."""
    names = ("euler2d_o", "euler3d_n", "swe1d_o", "swe2d_n", "burgers_n")
    return {(n, s): B.reader_sub(s, "dir", [str(FIX / n)])[0] for n in names for s in ("a6", "a4")}


def _hex(x: float) -> str:
    return struct.pack(">d", x).hex()


def julia_from_exact(row, scale=None, which=None, form=None):
    """A J0b Julia result whose Float64 values are the exact values rounded (times scale(call, point, k, x))."""
    calls = []
    for ci, c in enumerate(row["exact_b"]["calls"]):
        pts, bpts = [], []
        for i, r in enumerate(c["exact"]["points"]):
            vals = [float(e) if scale is None else scale(ci, i, k, float(e)) for k, e in enumerate(r["e"])]
            pts.append({"ok": [_hex(x) for x in vals]})
            bpts.append({"ok": ["b:" + e for e in r["e"]]})
        w = which or row["method_loc"]
        calls.append({"call": c["call"], "float64": {"which": w, "points": pts},
                      "bigfloat": {"which": w, "points": bpts}})
    return {"outcome": "ran", "form": form or row["exact_b"]["direction_kind"], "calls": calls}


# ------------------------------------------------------------------------------------------------ entry, builders

def test_entry_pins_the_harness(JG):
    e = ENTRY.read_text()
    for f in ("j0_gate.py", "julia_blind1.py", "julia_f5.py"):
        assert sha(V4 / f) in e, f
    # j0_report.py as the amendment pins it; own_ec changed after (amendment 20261213T102727Z; J0b uses PHYSICAL only)
    assert "2520f43336175c1a97fa4029ab9ee5c694dc7ffdb48167effc8228cfeb54b1a0" in e
    assert_moved_under_entry("benchmark/ec_s4/v4/j0_report.py",
                             "2520f43336175c1a97fa4029ab9ee5c694dc7ffdb48167effc8228cfeb54b1a0",
                             "20261213T102727Z-ec-s4-v4-j0-own-ec-non-finite.md")
    # j0b_gate.py as run is pinned by the amendment; its report sentence was added after (correction, report only)
    c = CORRECTION.read_text()
    assert "6109b69c38c57d4b68e5f5a51b4759deb0fbdcdcd20dc1f62084607b9871676e" in e and sha(V4 / "j0b_gate.py") in c
    assert sha(FIX / "make_fixtures.py") in e
    assert "NOT a proof" in e and JG.MANIFEST_CORRECTED in e and "99 rows (33 cases x 3 stacks" in e


def test_points(B, JG):
    e = ENTRY.read_text()
    for s, (kind, d, n) in B.SYSTEMS.items():
        P = B.points(s)
        assert len(P) == 28 and all(len(p) == 2 * n for p in P)
        assert [p[:n] == p[n:] for p in P] == [False] * 24 + [True] * 4
        assert all(B.admissible(s, p) for p in P)
        txt = "".join(" ".join(JG._hex(x) for x in p) + "\n" for p in P)
        assert hashlib.sha256(txt.encode()).hexdigest() in e, s
    for s in JG.SYSTEMS:
        assert B.points(s) == JG.points(s)
    assert B.points("euler2d") == B.points("euler2d")                      # deterministic


def test_atoms_by_hand(B, JG):
    pt = [2.0, 1.0, -0.5, 3.0] + [0.5, 0.25, 0.0, 1.0]
    v = B.atom_values("euler2d", pt, (0.6, 0.8))
    G = Fraction(1.4) - 1
    assert v["G"] == G and v["rho_L"] == 2 and v["w1_L"] == Fraction(1, 2) and v["w2_L"] == Fraction(-1, 4)
    assert v["p_L"] == G * (3 - Fraction(1 + Fraction(1, 4), 4))
    assert v["p_R"] == G * (1 - Fraction(1, 16) / 1) and v["n1"] == Fraction(0.6) and v["n2"] == Fraction(0.8)
    w = B.atom_values("swe2d", [1.5, 3.0, -0.75, 0.5, 0.25, 0.5])
    assert (w["g"], w["h_L"], w["w1_L"], w["w2_L"], w["h_R"], w["w2_R"]) == (
        Fraction(9.81), Fraction(3, 2), 2, Fraction(-1, 2), Fraction(1, 2), 1)
    assert B.atom_values("advection", [0.5, -0.25]) == {"a": Fraction(5, 4), "u_L": Fraction(1, 2),
                                                        "u_R": Fraction(-1, 4)}
    p = JG.points("euler1d")[3]
    assert B.atom_values("euler1d", p) == JG.atom_values("euler1d", p)
    assert B.calls_of("euler3d", "orientation") == [1, 2, 3] and len(B.calls_of("euler3d", "normal")) == 5
    assert B.calls_of("burgers", None) == [1]


# ------------------------------------------------------------------------------------------------ the gate's cases

def test_ec_fixtures_pass(B, readings):
    for (name, st), r in readings.items():
        assert r["verdict_now"] in ("VERIFIED", "VERIFIED-UNDER"), (name, st)
        kind = "normal" if name.endswith("_n") else "orientation"
        assert r["direction_kind"] == kind
        g = B.gate(r["verdict_now"], r["system"], r, julia_from_exact(r))
        assert g["verdict"] == r["verdict_now"] and g["reason"] is None, (name, st, g)
        assert g["calls"] == len(B.calls_of(r["system"], kind))


def test_perturbed_flux_fails_the_differential(B, readings):
    r = readings[("euler3d_n", "a6")]
    # one component of one call off by a relative 1e-6 at one point: above the loose bound
    j = julia_from_exact(r, scale=lambda c, i, k, x: x * (1 + 1e-6) if (c, i, k) == (3, 5, 2) else x)
    g = B.gate("VERIFIED", "euler3d", r, j)
    assert g["reason"] == "J0: differential" and "point 6 component 3" in g["reason_detail"]
    assert g["reason_detail"].endswith("[at normal (0.48, 0.6, 0.64)]")
    # a rounding-size error at every point passes only by the BigFloat route
    r1 = readings[("swe1d_o", "a6")]
    j = julia_from_exact(r1, scale=lambda c, i, k, x: x * (1 + 1e-10))
    g = B.gate("VERIFIED", "swe1d", r1, j)
    assert g["verdict"] == "VERIFIED" and len(g["bigfloat_only_points"]) == 28


def test_wrong_form_and_other_refusals(B, readings):
    r = readings[("burgers_n", "a6")]
    j = julia_from_exact(r)
    j["calls"][1]["float64"]["points"][0] = {"threw": "MethodError: no method matching flux_case(...)"}
    g = B.gate("VERIFIED", "burgers", r, j)
    assert g["reason"] == "J0: threw MethodError" and "[at normal (-0.75)]" in g["reason_detail"]
    g = B.gate("VERIFIED", "swe2d", readings[("swe2d_n", "a6")], {"outcome": "failed to load", "error": "X: y"})
    assert g["reason"] == "J0: threw X"
    assert B.gate("VERIFIED", "mhd2d", {}, None)["reason"] == "J0: no points"
    assert B.gate("REFUTED", "euler2d", {}, None)["j0"] == "not applied"
    r = readings[("euler2d_o", "a6")]
    g = B.gate("VERIFIED", "euler2d", r, julia_from_exact(r, which="src/other.jl:1"))
    assert g["reason"] == "J0: different method"
    # VERIFIED-UNDER counts only points in its hypothesis, per call; too few at one call refuses
    ra = json.loads(json.dumps(readings[("euler2d_o", "a4")]))
    assert B.gate("VERIFIED-UNDER", "euler2d", ra, julia_from_exact(ra))["counted_per_call"] == [24, 24]
    for p in ra["exact_b"]["calls"][1]["exact"]["points"][:13]:
        p["holds"] = False
    g = B.gate("VERIFIED-UNDER", "euler2d", ra, julia_from_exact(ra))
    assert g["reason"] == "J0: too few points" and g["reason_detail"].endswith("[at orientation 2]")


def test_j0_rows_reproduced_by_j0b_gate(B, JG):
    """J0b's gate on J0's own run files (reader rows and Julia results recast as one orientation-1 call) gives J0's
    verdict, reason, detail, counted points, BigFloat-only points and which() on every euler1d / burgers row."""
    rd, jd = JG.load_reader_side(), JG.load_julia_side()
    n = 0
    for s, a in zip(JG.scope(), JG.results()):
        j = jd.get((s["set"], s["id"], s["record"]))
        if j is None or j["package"]["mat"] is not None or j["package"].get("system") not in JG.SYSTEMS:
            continue
        r = dict(rd.get((s["stack"], s["set"], s["id"])) or {"error": "no reader row"})
        if "exact" in r:
            r["exact_b"] = {"direction_kind": "orientation", "calls": [{"call": 1, "exact": r.pop("exact")}]}
        jr = j["julia"]
        if jr is not None and jr.get("outcome") == "ran":
            jr = {"outcome": "ran", "form": "orientation",
                  "calls": [{"call": 1, "float64": jr["float64"], "bigfloat": jr["bigfloat"]}]}
        g = B.gate(s["verdict"], j["package"]["system"], r, jr, None)
        for k in ("verdict", "reason", "reason_detail", "reasons", "counted", "bigfloat_only_points", "which"):
            assert a["j0"].get(k) == g.get(k), (s["set"], s["id"], s["stack"], k)
        n += 1
    assert n == 593


# ------------------------------------------------------------------------------------------------ live Julia

def _julia_ready(JG):
    jl = JG.julia_bin()
    return jl if jl and JG.julia_versions(jl) else None


def test_julia_live_on_fixtures(B, JG):
    if not _julia_ready(JG):
        pytest.skip("no Julia, or StaticArrays not loadable in the J0 depot")
    for name in ("euler2d_o", "euler2d_n", "euler3d_o", "euler3d_n", "swe1d_o", "swe2d_n", "burgers_n"):
        g = B.j0b_dir(FIX / name, "a6", "VERIFIED")["gate"]
        assert g["verdict"] == "VERIFIED" and g["reason"] is None, (name, g)
    g = B.j0b_dir(FIX / "swe2d_n_mismatch", "a6", "VERIFIED", FIX / "swe2d_n")["gate"]
    assert g["reason"] == "J0: differential" and "above the loose bound" in g["reason_detail"]
    g = B.j0b_dir(FIX0 / "ec_control", "a6", "VERIFIED")["gate"]
    assert g["verdict"] == "VERIFIED" and g["counted"] == 28 and g["which"] == "src/flux.jl:1"


# ------------------------------------------------------------------------------------------------ the record

RECORD = ROOT / "benchmark" / "prereg" / "20261212T140022Z-ec-s4-v4-j0b-record.md"
OUTB = V4 / "out" / "j0b"


def test_record_by_sha256():
    r = RECORD.read_text()
    for f in ("J0B_RESULTS.md", "j0b_results.json", "run/packages.json"):
        assert sha(OUTB / f) in r, f
    assert len(list((OUTB / "run" / "julia").glob("*.json"))) == 359
    assert "NOT a proof" in r and "was NOT run" in r


def test_record_counts_and_changes():
    d = json.loads((OUTB / "j0b_results.json").read_text())
    yes = [x for x in d["rows"] if x["verdict"] in ("VERIFIED", "VERIFIED-UNDER")]
    kept = [x for x in yes if x["j0b"]["j0"] == "passed"]
    assert (len(yes), len(kept), len({(x["set"], x["id"]) for x in kept})) == (2540, 372, 265)
    ch = d["changed"]
    assert len(ch) == 12 and {(c["j0"], c["j0b"]) for c in ch} == {("J0: no points", "kept")}
    assert {c["set"] for c in ch} == {"frozen-toys"} and not any(x.get("false_yes_before") for x in kept)


def test_rescoring_from_the_run_files_reproduces_the_report(B, tmp_path):
    """The gate and the report rerun from out/j0b/run/ alone (no reader, no Julia) give the committed files."""
    B.write(B.results(), tmp_path)
    for f in ("J0B_RESULTS.md", "j0b_results.json"):
        assert (tmp_path / f).read_bytes() == (OUTB / f).read_bytes(), f
