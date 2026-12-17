"""PyClaw's vendored classic step run on exact rationals (physverify/solvers/pyclaw_step.py): every step equals the
spec's Godunov update, the fixed cases file regenerates byte for byte, and the float64 rows at N = 100, 200."""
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
# The step the bridge runs, and the files it runs with. A change to any of them must be seen here, not just in PINS.
EXECUTED = {C.CLASSIC: "a1e890b919f300726d2556aeef5724b0bbc7c063b48bb5744104c8e74d3bf0e2",
            C.BASE: "b07557a05a8148e2bdf1e03d5b8c75a571a1bb25728d162a5e52b190c60fa7df",
            C.STATE: "d87bd8e05c1a0414533b22e706a528023b3f51dae8d9a0f5dd55f315015ef6f3",
            C.TVD: "58d51bc57363921884265d071a75683bda0a9c32e44dc14a41fd15cd7409cb87",
            C.BURGERS: "ca41bc4e29bfd911733e3ea85c6458e3e9411f2b2041b94f1f08c89d95cd2d42"}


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


def test_float_rows_at_100_and_200():
    rows = {(r["case"], r["N"]): r for r in P.float_study((100, 200))}
    for uL, uR in P.PROBLEMS:
        a, b = rows[(f"uL={uL},uR={uR}", 100)], rows[(f"uL={uL},uR={uR}", 200)]
        # T*N/(dt/dx) = 62.5 steps: PyClaw refuses the fixed dt; the rerun uses the certificate's 63 steps
        assert a["refused"] == "dt does not divide (tend-tstart) and dt is fixed!"
        assert a["lam_used"] == Fraction(25, 63) and a["steps"] == 63
        assert b["refused"] is None and b["lam_used"] == P.LAM and b["steps"] == 125 and b["ends"] == 0.0
        assert not a["certificate"] and not b["certificate"] and b["order_mixes_lam"]
    want = {"uL=1,uR=0": (1.974369e-03, 2.558437e-03), "uL=0,uR=1": (1.275614e-02, 7.833121e-03),
            "uL=-1/2,uR=1": (1.837870e-02, 1.142300e-02), "uL=1,uR=-1": (0.0, 0.0)}
    for case, (l100, l200) in want.items():
        assert rows[(case, 100)]["L1"] == pytest.approx(l100, rel=1e-6, abs=1e-15)
        assert rows[(case, 200)]["L1"] == pytest.approx(l200, rel=1e-6, abs=1e-15)
