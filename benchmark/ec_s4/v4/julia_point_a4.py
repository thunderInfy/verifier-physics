"""A4 entry 9 (L10, L11): a Julia cross-check of the Tadmor residual at the named point P, on the toy's own Julia code.

The toy's src/math.jl, src/equations.jl and src/flux.jl are included into a fresh Julia session (Julia 1.10.14 of the
office, found as benchmark/ec_s4/a3prime/rerun_differential.py finds it; JULIA_BIN overrides), with a stand-in
`SVector(xs...) = [xs...]` (StaticArrays is not installed; the constructor stores its arguments in order, A2). The
flux is evaluated in BigFloat (256 bits) at P, and the residual sum_k (v_R - v_L)_k F_k - (psi_R - psi_L) is printed
with the Euler entropy variables and potential of ec_check (s = ln p - gamma ln rho, psi = rho v1), together with each
ln_mean argument pair's ((x - y)/(x + y))^2.

    uv run python benchmark/ec_s4/v4/julia_point_a4.py TOY_ID     # prints JSON; exit 2 if Julia is absent
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOYS = HERE / "toys" / "a4"
_OFFICE_JULIA = Path.home() / "office-persist" / "julia" / "bin" / "julia"

PROGRAM = """
setprecision(BigFloat, 256)
SVector(xs...) = [xs...]
include({math})
include({eq})
include({flux})
const LN_ARGS = Any[]
r(a, b) = big(a) / big(b)
gamma = r({gn}, {gd})
eq = CompressibleEulerEquations1D(gamma)
cons(rho, v, p) = [rho, rho * v, p / (gamma - 1) + rho * v^2 / 2]
function evars(rho, v, p)
    s = log(p) - gamma * log(rho)
    return [(gamma - s) / (gamma - 1) - rho * v^2 / (2 * p), rho * v / p, -rho / p]
end
rhoL, vL, pL = r({rhoL}), r({vL}), r({pL})
rhoR, vR, pR = r({rhoR}), r({vR}), r({pR})
F = flux_toy(cons(rhoL, vL, pL), cons(rhoR, vR, pR), 1, eq)
res = sum((evars(rhoR, vR, pR) .- evars(rhoL, vL, pL)) .* F) - (rhoR * vR - rhoL * vL)
f2(x, y) = ((x - y) / (x + y))^2
betaL, betaR = rhoL / (2 * pL), rhoR / (2 * pR)
println("VERSION ", VERSION)
println("RES ", res)
println("Q_RHO ", f2(rhoL, rhoR))
println("Q_BETA ", f2(betaL, betaR))
"""


def julia_bin():
    j = os.environ.get("JULIA_BIN")
    if j and Path(j).exists():
        return j
    return str(_OFFICE_JULIA) if _OFFICE_JULIA.exists() else None


def _frac(s):
    f = Fraction(s)
    return f"{f.numerator}, {f.denominator}"


def run(toy_id: str, point: dict | None = None) -> dict:
    jb = julia_bin()
    if jb is None:
        return {"julia": None}
    man = {t["id"]: t for t in json.loads((TOYS / "MANIFEST.json").read_text())["toys"]}
    t = man[toy_id]
    p = point or t["expected"]["point"]
    d = TOYS / toy_id / "src"
    gamma = Fraction(p["G"]) + 1
    prog = PROGRAM.format(math=json.dumps(str(d / "math.jl")), eq=json.dumps(str(d / "equations.jl")),
                          flux=json.dumps(str(d / "flux.jl")), gn=gamma.numerator, gd=gamma.denominator,
                          rhoL=_frac(p["rho_L"]), vL=_frac(p["w1_L"]), pL=_frac(p["p_L"]),
                          rhoR=_frac(p["rho_R"]), vR=_frac(p["w1_R"]), pR=_frac(p["p_R"]))
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "point.jl"
        f.write_text(prog, encoding="utf-8")
        cp = subprocess.run([jb, "--startup-file=no", "--history-file=no", str(f)], capture_output=True, text=True,
                            timeout=600)
    if cp.returncode != 0:
        return {"julia": jb, "error": cp.stderr[-2000:]}
    out = {"julia": jb, "toy": toy_id, "point": p}
    for line in cp.stdout.splitlines():
        k, _, v = line.partition(" ")
        out[k.lower()] = v
    out["residual"] = float(out["res"])
    return out


if __name__ == "__main__":
    r = run(sys.argv[1])
    print(json.dumps(r, indent=1))
    sys.exit(2 if r.get("julia") is None else 0)
