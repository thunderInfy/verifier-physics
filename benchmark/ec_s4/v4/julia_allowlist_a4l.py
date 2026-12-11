"""A4 amendment 20261211T201116Z (body allowlist), part 7: the toys Z2, Z4, Z5, Z6, Z7 run in Julia on their own
math.jl. Each is a body main's A4 admitted (VERIFIED-UNDER, H_L "the helper is the log mean on its log branch"), at a
point in its log branch where Julia's value is not the log mean of the arguments (or the call throws).

    uv run python benchmark/ec_s4/v4/julia_allowlist_a4l.py     # prints JSON; exit 2 if Julia is absent
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOYS = HERE / "toys" / "a4l"
sys.path.insert(0, str(HERE))
from julia_point_a4 import julia_bin  # noqa: E402

# (check, toy, x, y, what the value is instead of the log mean (x - y)/log(x/y), as a Julia expression or "throws")
CHECKS = [("J1", "closure_rebinds_local", "2.0", "1.0", "2 * (x - y) / log(x / y)"),
          ("J2", "let_rebinds_local", "2.0", "1.0", "2 * (x - y) / log(x / y)"),
          ("J3", "nested_function_rebinds_arg", "3.0", "1.0", "(x - 2y) / log(x / (2y))"),
          ("J4", "rettype_int", "2.0", "1.0", "throws"),
          ("J5", "package_abs", "1.0", "2.0", "x")]

PROG = """
module T
include(ARGS[1])
end
x, y = parse(Float64, ARGS[2]), parse(Float64, ARGS[3])
lm = (x - y) / log(x / y)
println("VERSION ", VERSION)
println("LOG_MEAN ", lm)
v = try
    T.ln_mean(x, y)
catch e
    println("THROWS ", typeof(e))
    nothing
end
if v !== nothing
    println("VALUE ", v)
    println("ALT ", eval(Meta.parse(ARGS[4])))
end
"""


def run() -> dict:
    jb = julia_bin()
    if jb is None:
        return {"julia": None}
    out = {"julia": jb, "checks": {}}
    with tempfile.TemporaryDirectory() as tmp:
        prog = Path(tmp) / "a4l.jl"
        prog.write_text(PROG, encoding="utf-8")
        for cid, toy, x, y, alt in CHECKS:
            cp = subprocess.run([jb, "--startup-file=no", str(prog), str(TOYS / toy / "src" / "math.jl"), x, y,
                                 "0" if alt == "throws" else alt], capture_output=True, text=True, timeout=600)
            r = {"toy": toy, "x": x, "y": y, "instead": alt}
            if cp.returncode != 0:
                r["error"] = cp.stderr[-1500:]
            for line in cp.stdout.splitlines():
                k, _, v = line.partition(" ")
                r[k.lower()] = v
            if "value" in r:
                r["is_log_mean"] = float(r["value"]) == float(r["log_mean"])
                r["is_instead"] = float(r["value"]) == float(r["alt"])
            out["version"] = r.get("version")
            out["checks"][cid] = r
    return out


if __name__ == "__main__":
    r = run()
    print(json.dumps(r, indent=1))
    sys.exit(2 if r.get("julia") is None else 0)
