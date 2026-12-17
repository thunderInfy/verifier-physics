"""PyClaw's vendored classic step run on exact rationals (physverify/solvers/pyclaw_step.py): every step equals the
spec's Godunov update, the fixed cases file regenerates byte for byte and equals the blind clean-room
re-derivation value for value, the boundary certificate holds on every float-study grid, and the float64 rows at
N = 80, 160."""
import copy
import hashlib
import json
import subprocess
import sys
import time
from fractions import Fraction
from pathlib import Path

import pytest

from physverify.solvers import clawpack as C
from physverify.solvers import pyclaw_step as P

ROOT = Path(__file__).resolve().parent.parent
CASES = ROOT / "research" / "milestone" / "pyclaw-step" / "cases.json"
SCRIPT = CASES.parent / "make_cases.py"
REDERIVE = CASES.parent / "codex-rederive.json"
# The step the bridge runs, and the files it runs with. A change to any of them must be seen here, not just in PINS.
EXECUTED = {C.CLASSIC: "a1e890b919f300726d2556aeef5724b0bbc7c063b48bb5744104c8e74d3bf0e2",
            C.BASE: "b07557a05a8148e2bdf1e03d5b8c75a571a1bb25728d162a5e52b190c60fa7df",
            C.STATE: "d87bd8e05c1a0414533b22e706a528023b3f51dae8d9a0f5dd55f315015ef6f3",
            C.TVD: "58d51bc57363921884265d071a75683bda0a9c32e44dc14a41fd15cd7409cb87",
            C.BURGERS: "ca41bc4e29bfd911733e3ea85c6458e3e9411f2b2041b94f1f08c89d95cd2d42",
            P.CFL_FILE: "e2f197efb9f993e880799eb183ac95535c1cc51d30325dac7000ad6afeb21944"}


@pytest.fixture(scope="module")
def cases():
    t0 = time.perf_counter()
    out = P.exact_cases()
    return out, time.perf_counter() - t0


def spec():
    return json.loads(P.GODUNOV.read_text())


@pytest.mark.parametrize("rel", sorted(EXECUTED))
def test_executed_files_are_pinned(rel):
    pins = json.loads((C.VENDOR / "PINS.json").read_text())["files"]
    assert hashlib.sha256((C.VENDOR / rel).read_bytes()).hexdigest() == EXECUTED[rel] == pins[rel]["sha256"]


def test_the_cfl_holder_is_pyclaws_own():
    """The solver's Courant-number holder is the vendored pyclaw/cfl.py class, not a stand-in. Its git blob id is
    the one upstream's tag v5.15.0 serves (PINS.json `git_blob`)."""
    data = (C.VENDOR / P.CFL_FILE).read_bytes()
    pin = json.loads((C.VENDOR / "PINS.json").read_text())["files"][P.CFL_FILE]
    assert hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() == pin["git_blob"]
    B = P.pyclaw(True)
    solver = B["ClawSolver1D"](riemann_solver=B["rp"], claw_package="clawpack.pyclaw")
    assert B["CFL"].__module__ == "clawpack.pyclaw.cfl" and type(solver.cfl) is B["CFL"]
    assert "set_local_max" in vars(B["CFL"])          # a method the old stand-in lacked


def test_every_step_equals_the_spec_godunov_update(cases):
    out, secs = cases
    assert [c["case"] for c in out] == [P.case_name(uL, uR, n) for uL, uR in P.PROBLEMS for n in P.CASE_GRIDS]
    assert len(out) == 8 and secs < 30
    assert P.first_mismatch(out, spec()) is None
    for c in out:
        n = len(c["u0"])
        assert len(c["steps"]) == P.CASE_STEPS and all(len(s) == n for s in c["steps"])
        assert all(type(v) is P.Exact for s in c["steps"] for v in s)
        assert c["status"]["numsteps"] == P.CASE_STEPS and c["status"]["cflmax"] == P.LAM * max(map(abs, c["u0"]))
        assert c["t"] == P.CASE_STEPS * P.LAM / n
    # the spec side is not the identity: the data move
    assert all(c["steps"][0] != c["u0"] for c in out if c["case"].startswith("uL=1,uR=0"))


def test_a_changed_godunov_coefficient_is_caught(cases):
    bad = copy.deepcopy(spec())
    f = bad["scheme"]["numerical_flux"]
    assert f.endswith(")^2/2")
    bad["scheme"]["numerical_flux"] = f[:-1] + "3"
    assert P.first_mismatch(cases[0], bad) == "uL=1,uR=0,n=10: step 1, cell 5: PyClaw 1/5, spec 2/15"


def test_without_the_entropy_fix_only_the_transonic_case_differs(cases):
    off = P.exact_cases(efix=False)
    differ = [a["case"] for a, b in zip(cases[0], off) if a["steps"] != b["steps"]]
    assert differ == ["uL=-1/2,uR=1,n=10", "uL=-1/2,uR=1,n=20"]
    assert P.first_mismatch(off, spec()) == "uL=-1/2,uR=1,n=10: step 1, cell 4: PyClaw -1/2, spec -9/20"


def test_cases_json_regenerates_byte_for_byte(cases, tmp_path):
    assert P.cases_json(cases[0]) == CASES.read_text()
    out = tmp_path / "cases.json"
    subprocess.run([sys.executable, str(SCRIPT), "--out", str(out)], check=True, cwd=ROOT, capture_output=True)
    assert out.read_bytes() == CASES.read_bytes()
    rows = json.loads(CASES.read_text())
    assert rows[4]["case"] == "uL=-1/2,uR=1,n=10" and all(set(r) == {"case", "steps"} for r in rows)


def test_blind_rederivation_equals_cases_json_value_by_value():
    """codex-rederive.json (a clean-room re-implementation by another model family, from the vendored sources only)
    holds the same 8 cases, in the same order, with the same 600 cell values as cases.json, compared as Fractions.
    Its bytes are the clean-room output the manifest records."""
    manifest = json.loads((REDERIVE.parent / (REDERIVE.name + ".clean.json")).read_text())
    assert hashlib.sha256(REDERIVE.read_bytes()).hexdigest() == manifest["output_sha256"]
    ours, theirs = json.loads(CASES.read_text()), json.loads(REDERIVE.read_text())["cases"]
    assert [c["case"] for c in theirs] == [c["case"] for c in ours] == [
        P.case_name(uL, uR, n) for uL, uR in P.PROBLEMS for n in P.CASE_GRIDS]
    values = 0
    for a, b in zip(ours, theirs):
        assert len(a["steps"]) == len(b["steps"]) == P.CASE_STEPS, a["case"]
        for k, (sa, sb) in enumerate(zip(a["steps"], b["steps"]), 1):
            assert len(sa) == len(sb), (a["case"], k)
            for i, (x, y) in enumerate(zip(sa, sb)):
                assert Fraction(x) == Fraction(y), (a["case"], k, i, x, y)
                values += 1
    assert values == 600


def test_exact_values_never_become_floats():
    with pytest.raises(TypeError):
        float(P.Exact(1, 3))
    assert P.Exact(1, 3) + 0.5 == Fraction(5, 6) and type(P.Exact(1, 3) * 1e-10) is P.Exact
    assert "clawpack" not in sys.modules and not any(m.startswith("clawpack.") for m in sys.modules)


def test_waves_stay_inside_at_quarter_time():
    got = {(uL, uR): P.waves_inside(uL, uR) for uL, uR in P.PROBLEMS}
    F = Fraction
    assert got == {(1, 0): (F(5, 8), F(5, 8), True), (0, 1): (F(1, 2), F(3, 4), True),
                   (F(-1, 2), 1): (F(3, 8), F(3, 4), True), (1, -1): (F(1, 2), F(1, 2), True)}
    assert all(P.waves_inside(uL, uR, lo=P.LO, hi=P.LO + P.LENGTH)[2] for uL, uR in P.PROBLEMS)


@pytest.mark.parametrize("n", P.FLOAT_GRIDS)
def test_certificate_holds_on_every_float_grid(n):
    """Every float-study grid: a whole number of steps at dt/dx = 2/5 exactly, and the boundary certificate passes,
    so the bounded run equals the whole-line run. On [0, 1] (the domain before it was widened) it fails."""
    assert n % 8 == 0 and (P.T * n / P.LAM).denominator == 1
    c = P.boundary_certificate(n)
    assert c["ok"] and c["why"] == "" and c["steps"] == 5 * n // 8 and c["lam_used"] == P.LAM
    assert c["left"] == c["right"] == n and c["reach"] < n
    assert not P.boundary_certificate(n, lo=Fraction(0), length=1)["ok"]


def test_float_rows_at_80_and_160():
    rows = {(r["case"], r["N"]): r for r in P.float_study((80, 160))}
    for uL, uR in P.PROBLEMS:
        for n in (80, 160):
            r = rows[(f"uL={uL},uR={uR}", n)]
            assert r["certificate"] and r["cert_steps"] == r["steps"] == 5 * n // 8
            assert r["cells"] == 2 * n and r["ends"] == 0.0 and r["cflmax"] == pytest.approx(0.4 * max(abs(uL), abs(uR)))
    want = {"uL=1,uR=0": (6.393306e-03, 3.198041e-03), "uL=0,uR=1": (1.478323e-02, 9.184820e-03),
            "uL=-1/2,uR=1": (2.126277e-02, 1.334915e-02), "uL=1,uR=-1": (0.0, 0.0)}
    for case, (l80, l160) in want.items():
        assert rows[(case, 80)]["L1"] == pytest.approx(l80, rel=1e-6, abs=1e-15)
        assert rows[(case, 160)]["L1"] == pytest.approx(l160, rel=1e-6, abs=1e-15)


def test_readme_table_is_the_float_study():
    """The README's float table is what `make_cases.py --table` prints (about 15 s for all seven grids)."""
    readme = (CASES.parent / "README.md").read_text()
    assert P.table(P.float_study()) in readme
