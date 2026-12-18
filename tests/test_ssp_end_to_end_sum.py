"""End to end, from a spec FILE: a linear scheme whose coefficient sum S(nu) = sum_k R_k(nu) is not 1 (upwind
plus a growth term lam*u0/10, SSPRK(3,3)) claims the maximum principle, and ssp_linear refutes it with a constant
periodic state, exactly. The fixture is under tests/fixtures/, not schemes/ or specs/, so no pool, count or paper
number moves. tests/test_ssp.py covers the same path on in-memory dicts (GROW, DAMP)."""

import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

from physverify import schemes

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "tests" / "fixtures" / "ssp_sum_not_one" / "advection-upwind-growth-ssprk33.json"
EXACT = re.compile(r"-?\d+(/\d+)?")


def _s_at(nu: Fraction) -> Fraction:
    """S(nu) worked out by hand: the forward-Euler step is u0 + nu*(um1 - u0) + nu*u0/10 (a = 1, lam = nu), so on
    a constant state it multiplies by 1 + nu/10, and SSPRK(3,3) multiplies by R(nu/10), R(z) = 1 + z + z^2/2 + z^3/6."""
    z = nu / 10
    return 1 + z + z ** 2 / 2 + z ** 3 / 6


def test_the_file_is_refuted_by_a_constant_state():
    spec = schemes.load(SPEC)
    assert spec["claims"]["ssp"] == {"method": "ssprk33", "property": "max_principle", "cfl": "1/2"}
    rep = schemes.check(spec)
    assert [(v["claim"], v["verdict"]) for v in rep["claims"]] == [("ssp_preserves", "REFUTED")]
    sl = {r["check"]: r for r in rep["checks"]}["ssp_linear"]
    assert sl["status"] == "REFUTED", sl["detail"]
    assert "the constant periodic state" in sl["detail"] and "periodic grid" in sl["assumptions"]

    wit = sl["witness"]
    const, ce = wit["constant"], wit["counterexample"]
    nu, c = Fraction(const["nu"]), Fraction(const["c"])
    s = Fraction(const["S at nu"])
    assert 0 < nu <= Fraction(1, 2) and s == _s_at(nu) and s > 1 and c == 1     # S > 1: c = 1 grows
    assert ce["nu"] == ce["lam"] == const["nu"]                                     # a = 1
    u0, u1 = ce["periodic state u^n"], ce["u^{n+1}"]
    assert len(u0) == len(u1) >= 1
    for x in [*u0, *u1, ce["nu"], ce["lam"], const["S at nu"], const["c"]]:
        assert EXACT.fullmatch(x), x                                                # exact rationals, no float
    assert all(Fraction(x) == c for x in u0)
    assert all(Fraction(x) == s * c for x in u1)                                    # u^{n+1} = S(nu) c in every cell
    assert max(map(Fraction, u1)) > max(map(Fraction, u0))                          # the maximum principle fails


def test_the_command_line_says_refuted():
    """`python -m physverify.schemes SPEC.json`, as a user runs it: exit code 1 (a named claim refuted)."""
    out = subprocess.run([sys.executable, "-m", "physverify.schemes", str(SPEC)], cwd=ROOT, capture_output=True,
                         text=True, timeout=600)
    assert out.returncode == 1, out.stdout + out.stderr
    assert "FAILS ssp_preserves" in out.stdout
    assert "[REFUTED] (ssp_preserves, exact)" in out.stdout
    assert re.search(r"the constant periodic state \['1'(, '1')*\] goes to", out.stdout)
