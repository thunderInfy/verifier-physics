"""A4 amendment 20261211T165642Z, toy V1 (thr_lit_bigfloat_sliver): the toy's own ln_mean in Julia at the sliver
point S (x = 101/99, y = 1 in BigFloat, so q = ((x - y)/(x + y))^2 = 1/10000 up to the 256-bit rounding): which
branch the code takes there. The label's hypothesis "q >= fl64(1.0e-4)" excludes S; the decimal reading
"q >= 1/10000" (A4 before this amendment) contains it.

    uv run python benchmark/ec_s4/v4/julia_sliver_a4v.py     # prints JSON; exit 2 if Julia is absent
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOY = HERE / "toys" / "a4v" / "thr_lit_bigfloat_sliver" / "src" / "math.jl"
sys.path.insert(0, str(HERE))
from julia_point_a4 import julia_bin  # noqa: E402

PROG = """
include(ARGS[1])
x = BigFloat(101) / 99
y = BigFloat(1)
z = (x - y) / (x + y)
u = z * z
series = (x + y) / (2 + 2 * u / 3 + 2 * u * u / 5)
logf = (x - y) / log(x / y)
v = ln_mean(x, y)
println("VERSION ", VERSION)
println("PRECISION ", precision(BigFloat))
println("Q_MINUS_DECIMAL ", u - big(1) / 10000)
println("Q_LT_LITERAL ", u < 1.0e-4)
println("Q_GE_DECIMAL ", Rational{BigInt}(u) >= 1 // 10000)
println("VALUE_IS_SERIES ", v == series)
println("REL_SERIES_MINUS_LOG ", (series - logf) / logf)
"""


def run() -> dict:
    jb = julia_bin()
    if jb is None:
        return {"julia": None}
    with tempfile.TemporaryDirectory() as tmp:
        prog = Path(tmp) / "sliver.jl"
        prog.write_text(PROG, encoding="utf-8")
        cp = subprocess.run([jb, "--startup-file=no", str(prog), str(TOY)], capture_output=True, text=True,
                            timeout=600)
    if cp.returncode != 0:
        return {"julia": jb, "error": cp.stderr[-2000:]}
    out = {"julia": jb}
    for line in cp.stdout.splitlines():
        k, _, v = line.partition(" ")
        out[k.lower()] = v
    return out


if __name__ == "__main__":
    r = run()
    print(json.dumps(r, indent=1))
    sys.exit(2 if r.get("julia") is None else 0)
