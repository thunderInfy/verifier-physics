"""Stage 4 reader: regression tests for the fixes of review round 2 (benchmark/ec_s4/review_r2/COUNTS.md). Toys only:
every Julia text below is ours. No float is compared exactly."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "benchmark" / "ec_s4" / "reader"))

import ec_check as C  # noqa: E402

EULER1D = """struct CompressibleEulerEquations1D{RealT <: Real}
    gamma::RealT
end

@inline function flux_case(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D)
    rho_ll = u_ll[1]
    v1_ll = u_ll[2] / rho_ll
    p_ll = (equations.gamma - 1) * (u_ll[3] - 0.5 * (u_ll[2] * v1_ll))
    rho_rr = u_rr[1]
    v1_rr = u_rr[2] / rho_rr
    p_rr = (equations.gamma - 1) * (u_rr[3] - 0.5 * (u_rr[2] * v1_rr))
BODY
end
"""

BURGERS = """struct InviscidBurgersEquation1D end
@inline function flux_case(u_ll, u_rr, orientation::Integer, equation::InviscidBurgersEquation1D)
    a = u_ll[1]
    b = u_rr[1]
BODY
end
"""


def run(template, body, system):
    src = template.replace("BODY", body)
    return C.check_key({"t.jl": src}, "t.jl", system, name="flux_case")


def test_recheck_uses_extension_for_formally_equal_lnmean_arguments():
    """A consistency witness through ln_mean(x, y) with x, y formally equal but different trace nodes (rho_rr and
    2 rho_rr^2 / (2 rho_rr)): the reader's REFUTED is right, and the re-check must confirm it (it failed, so the
    REFUTED was reported as 're-check failed')."""
    body = """    rho_mean = ln_mean(rho_ll, 2 * rho_rr^2 / (2 * rho_rr))
    v1_avg = 0.5 * (v1_ll + v1_rr)
    p_avg = 0.5 * (p_ll + p_rr)
    f1 = 2 * rho_mean * v1_avg
    f2 = f1 * v1_avg + p_avg
    f3 = f1 * v1_avg
    return SVector(f1, f2, f3)"""
    # changed 2026-12-10 by ADDENDUM_READER_3 (A3'-1, no name trust for helpers): with no ln_mean in the source the
    # call is 'external call' (pinned below); the re-check case now defines the helper (x == y branch, A3' M5)
    assert run(EULER1D, body, "euler1d")["certificate"]["reason_code"] == "external call"
    src = EULER1D.replace("BODY", body) + "\n@inline ln_mean(x, y) = x == y ? x : (x - y) / log(x / y)\n"
    r = C.check_key({"t.jl": src}, "t.jl", "euler1d", name="flux_case")
    assert r["verdict"] == "REFUTED" and r["recheck"]["ok"]
    w = r["certificate"]["witness"]
    assert w["residual"]["check"] == "consistency"


EC_B = "(a^2 + a * b + b^2)"


def test_rational_binds_tighter_than_times_and_divide():
    """Julia: `//` binds tighter than `*` and `/` (manual, Operator Precedence: Fractions). `x / 2//3 / 9` is
    x * 3/2 / 9 = x/6. The reader read `//` at the level of `/` and refused ('// of non-literals'): needless."""
    for body in (f"    return SVector({EC_B} * 1//6)", f"    return SVector({EC_B} / 12//2)",
                 f"    return SVector({EC_B} / 2//3 / 9)"):
        r = run(BURGERS, body, "burgers")
        assert r["verdict"] == "VERIFIED" and r["recheck"]["ok"], (body, r["reason"])
    # x / 2//3 / 4 = 3x/8: not EC, and must not be read as (x/2)//3...
    r = run(BURGERS, f"    return SVector({EC_B} / 2//3 / 4)", "burgers")
    assert r["verdict"] == "REFUTED" and r["recheck"]["ok"]
    # `//` of a non-literal is still refused (L4)
    r = run(BURGERS, f"    return SVector({EC_B} * 1//6^1)", "burgers")
    assert r["verdict"] == "UNKNOWN" and r["reason"].startswith("unparsed")


def test_one_tuple_return():
    """`return (x,)` is a 1-tuple (Julia manual, Tuples); it was a parse failure ('unexpected )'): needless. A wrong
    1-tuple flux must still be REFUTED, and `(x)` stays a parenthesised scalar."""
    r = run(BURGERS, f"    return ({EC_B} / 6,)", "burgers")
    assert r["verdict"] == "VERIFIED" and r["recheck"]["ok"]
    r = run(BURGERS, f"    return ({EC_B} / 5,)", "burgers")
    assert r["verdict"] == "REFUTED" and r["recheck"]["ok"]
    r = run(BURGERS, f"    return ({EC_B} / 6)", "burgers")
    assert r["verdict"] == "VERIFIED"
