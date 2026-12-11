"""A4 amendment 20261211T220131Z (mutation survivors closed), part 5: the toys Y3-Y6 run in Julia on their own math.jl.

JR (Y3), JM (Y4): at the point a mutant's witness uses, which branch the code takes for ln_mean(rho_L, rho_R) in
Float64 (the switch quantity u, the threshold, the comparison); JM also gives the exact q (169/225) against the
threshold's exact value. JP (Y5): the log branch in Float64 and in BigFloat (512 bits) against the log mean. JD (Y6):
the value of the method the package macro defines.

    uv run python benchmark/ec_s4/v4/julia_survivors_a4s.py     # prints JSON; exit 2 if Julia is absent
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOYS = HERE / "toys" / "a4s"
sys.path.insert(0, str(HERE))
from julia_point_a4 import julia_bin  # noqa: E402

# (check, toy, Julia code run after `module T include(<math.jl>) end`, printing KEY value lines)
LM = "lm(x, y) = (x - y) / log(x / y)\n"
CHECKS = [
    ("JR", "region_series_branch_witness", LM + """
x, y = 11 / 4, 1 / 4
z = (x - y) / (x + y); u = z * z
println("U ", u); println("THR ", 0.8); println("SERIES_BRANCH ", u < 0.8)
println("VALUE ", T.ln_mean(x, y)); println("LOG_MEAN ", lm(x, y))
"""),
    ("JM", "margin_boundary_witness", LM + """
x, y = 1 / 4, 7 / 2
u = (x - y)^2 / (x + y)^2
thr = 0.7511111111111111
println("U ", u); println("THR ", thr); println("SERIES_BRANCH ", u <= thr)
println("EXACT_Q_ABOVE_THR ", 169 // 225 > Rational{BigInt}(thr))
println("EXACT_Q_WITHIN_MARGIN ", 169 // 225 <= Rational{BigInt}(thr) * (1 + 1 // big(2)^50))
println("VALUE ", T.ln_mean(x, y)); println("LOG_MEAN ", lm(x, y))
"""),
    ("JP", "mpmath_disagrees", LM + """
println("VALUE ", T.ln_mean(2.5, 2.0)); println("LOG_MEAN ", lm(2.5, 2.0))
setprecision(BigFloat, 512)
println("BIG_MINUS_LOG_MEAN ", Float64(T.ln_mean(big(2.5), big(2.0)) - lm(big(2.5), big(2.0))))
"""),
    ("JD", "package_macro_on_definition", LM + """
println("VALUE ", T.ln_mean(2.0, 1.0)); println("LOG_MEAN ", lm(2.0, 1.0))
println("TWICE_LOG_MEAN ", 2 * lm(2.0, 1.0))
"""),
]


def run() -> dict:
    jb = julia_bin()
    if jb is None:
        return {"julia": None}
    out = {"julia": jb, "checks": {}}
    with tempfile.TemporaryDirectory() as tmp:
        for cid, toy, code in CHECKS:
            prog = Path(tmp) / f"{cid}.jl"
            prog.write_text("module T\ninclude(ARGS[1])\nend\nprintln(\"VERSION \", VERSION)\n" + code,
                            encoding="utf-8")
            cp = subprocess.run([jb, "--startup-file=no", str(prog), str(TOYS / toy / "src" / "math.jl")],
                                capture_output=True, text=True, timeout=600)
            r = {"toy": toy}
            if cp.returncode != 0:
                r["error"] = cp.stderr[-1500:]
            for line in cp.stdout.splitlines():
                k, _, v = line.partition(" ")
                r[k.lower()] = v
            out["version"] = r.pop("version", None) or out.get("version")
            out["checks"][cid] = r
    return out


if __name__ == "__main__":
    r = run()
    print(json.dumps(r, indent=1))
    sys.exit(2 if r.get("julia") is None else 0)
