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
    r = run(EULER1D, body, "euler1d")
    assert r["verdict"] == "REFUTED" and r["recheck"]["ok"]
    w = r["certificate"]["witness"]
    assert w["residual"]["check"] == "consistency"
