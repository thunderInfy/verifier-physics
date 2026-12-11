"""A2 amendment (entry benchmark/prereg/20261211T212426Z-ec-s4-v4-a2-cross-function-index.md, part 6): every a2x
toy and the indexing probes C1-C9 in real Julia with the real StaticArrays package (no stub), before any code.

Each toy runs in its own Julia process: `using StaticArrays`, include src/ToyPkg.jl, then
ToyPkg.flux_toy(u_ll, u_rr, 1, ToyPkg.CompressibleEulerEquations1D(1.4)) on two fixed states. The outcome is
"reference" (equal to the G3/G4 flux written in the driver with the exact log mean, relative difference <= 1e-12),
"differs from the reference" (with the difference), the exception type thrown by the call, or "load error" (the
package does not load, with the exception type). The probes check what getindex does with an SVector, a tuple and a
Vector for Int, Float64, Bool and Rational indexes.

Julia is found as in julia_a6.py ($JULIA_BIN, else ~/office-persist/julia/bin/julia, else `julia` on PATH);
StaticArrays must be loadable there (set JULIA_LOAD_PATH / JULIA_DEPOT_PATH as needed). Without either the check is
skipped and says so.

    uv run python benchmark/ec_s4/v4/julia_a2x.py [--out DIR]     # DIR/a2x/JULIA_A2X.md and DIR/a2x/julia_a2x.json
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
TOYS = HERE / "toys" / "a2x"

PRELUDE = r"""
using StaticArrays
function outcome(f)
    try
        return "value " * repr(f())
    catch e
        return "throws " * string(nameof(typeof(e)))
    end
end
"""

PROBES = PRELUDE + r"""
v = SVector(1.0, 2.0, 3.0)
t = (1.0, 2.0, 3.0)
w = [1.0, 2.0, 3.0]
println("VERSION ", VERSION, " StaticArrays ", pkgversion(StaticArrays))
for (id, label, f) in (("C1", "SVector(1.0, 2.0, 3.0)[1]", () -> v[1]), ("C2", "SVector(1.0, 2.0, 3.0)[2]", () -> v[2]),
                       ("C3", "SVector(1.0, 2.0, 3.0)[1.0]", () -> v[1.0]),
                       ("C4", "SVector(1.0, 2.0, 3.0)[true]", () -> v[true]),
                       ("C5", "SVector(1.0, 2.0, 3.0)[4]", () -> v[4]), ("C6", "SVector(1.0, 2.0, 3.0)[0]", () -> v[0]),
                       ("C7", "SVector(1.0, 2.0, 3.0)[1//1]", () -> v[1//1]),
                       ("C8", "(1.0, 2.0, 3.0)[1.0]", () -> t[1.0]), ("C9", "[1.0, 2.0, 3.0][1.0]", () -> w[1.0]))
    println("PROBE ", id, "\t", label, "\t", outcome(f))
end
"""

TOY = PRELUDE + r"""
function ln_mean_exact(x, y)
    return x == y ? x : (x - y) / log(x / y)
end
function reference(u_ll, u_rr, gamma)
    prim(u) = (u[1], u[2] / u[1], (gamma - 1) * (u[3] - 0.5 * u[2]^2 / u[1]))
    rho_ll, v1_ll, p_ll = prim(u_ll)
    rho_rr, v1_rr, p_rr = prim(u_rr)
    beta_ll = 0.5 * rho_ll / p_ll
    beta_rr = 0.5 * rho_rr / p_rr
    rho_avg = 0.5 * (rho_ll + rho_rr)
    rho_mean = ln_mean_exact(rho_ll, rho_rr)
    beta_mean = ln_mean_exact(beta_ll, beta_rr)
    beta_avg = 0.5 * (beta_ll + beta_rr)
    v1_avg = 0.5 * (v1_ll + v1_rr)
    p_mean = 0.5 * rho_avg / beta_avg
    velocity_square_avg = 0.5 * v1_ll^2 + 0.5 * v1_rr^2
    f1 = rho_mean * v1_avg
    f2 = f1 * v1_avg + p_mean
    f3 = f1 * 0.5 * (1 / (gamma - 1) / beta_mean - velocity_square_avg) + f2 * v1_avg
    return (f1, f2, f3)
end
cons(rho, v, p, gamma) = SVector(rho, rho * v, p / (gamma - 1) + 0.5 * rho * v^2)
const GAMMA = 1.4
u_ll = cons(1.0, 0.1, 1.0, GAMMA)
u_rr = cons(1.2, 0.05, 0.9, GAMMA)
loaded = try
    include(ARGS[1])
    "ok"
catch e
    while e isa LoadError
        e = e.error
    end
    "load error " * string(nameof(typeof(e))) * "\t" * first(split(sprint(showerror, e), '\n'))
end
if loaded != "ok"
    println("RESULT\t", loaded)
else
    r = try
        Base.invokelatest(ToyPkg.flux_toy, u_ll, u_rr, 1, ToyPkg.CompressibleEulerEquations1D(GAMMA))
    catch e
        e
    end
    if r isa Exception
        println("RESULT\tthrows ", nameof(typeof(r)))
    else
        ref = reference(u_ll, u_rr, GAMMA)
        d = maximum(abs(a - b) / max(abs(b), 1e-300) for (a, b) in zip(r, ref))
        println("RESULT\t", d <= 1e-12 ? "reference" : "differs from the reference", "\t", d, "\t", repr(Tuple(r)))
    end
end
"""


def julia_bin():
    if os.environ.get("JULIA_BIN"):
        return os.environ["JULIA_BIN"]
    office = Path.home() / "office-persist" / "julia" / "bin" / "julia"
    if office.exists():
        return str(office)
    return shutil.which("julia")


def _run(jl, script: str, *args, tmp: Path):
    p = tmp / "s.jl"
    p.write_text(script)
    return subprocess.run([jl, "--startup-file=no", str(p), *args], capture_output=True, text=True, timeout=1200)


def expected_julia(e: str, got: str) -> bool:
    if e == "reference":
        return got == "reference"
    if e == "differs from the reference":
        return got == e
    if e == "load error":
        return got.startswith("load error")
    return got == f"throws {e}"


def main(out: Path) -> int:
    import tempfile  # noqa: PLC0415
    jl = julia_bin()
    d = out / "a2x"
    d.mkdir(parents=True, exist_ok=True)
    if jl is None:
        (d / "JULIA_A2X.md").write_text("# A2 amendment toys in Julia\n\nSkipped: no Julia binary found.\n")
        print("skipped: no Julia")
        return 0
    manifest = json.loads((TOYS / "MANIFEST.json").read_text())["toys"]
    with tempfile.TemporaryDirectory(prefix="a2x-jl-") as td:
        tmp = Path(td)
        cp = _run(jl, PROBES, tmp=tmp)
        if cp.returncode != 0:
            (d / "JULIA_A2X.md").write_text("# A2 amendment toys in Julia\n\nSkipped: StaticArrays did not load:\n\n"
                                            "```\n" + cp.stdout[-1500:] + cp.stderr[-1500:] + "\n```\n")
            print(cp.stdout, cp.stderr)
            return 0
        version = next(x for x in cp.stdout.splitlines() if x.startswith("VERSION ")).split(" ", 1)[1]
        probes = [x.split("\t")[0:] for x in cp.stdout.splitlines() if x.startswith("PROBE ")]
        probes = [{"id": a.split(" ")[1], "expr": b, "outcome": c} for a, b, c in probes]
        rows = []
        for t in manifest:
            cpt = _run(jl, TOY, str(TOYS / t["id"] / "src" / "ToyPkg.jl"), tmp=tmp)
            line = next((x for x in cpt.stdout.splitlines() if x.startswith("RESULT\t")), None)
            if line is None:
                got, detail = "driver failed", (cpt.stdout + cpt.stderr)[-600:]
            else:
                parts = line.split("\t")
                got, detail = parts[1], "\t".join(parts[2:])
            rows.append({"id": t["id"], "entry": t["entry"], "expected": t["julia"], "got": got, "detail": detail,
                         "as_expected": expected_julia(t["julia"], got)})
            print(t["entry"], t["id"], got, detail[:80], flush=True)
    rec = {"julia": jl, "version": version, "probes": probes, "toys": rows}
    (d / "julia_a2x.json").write_text(json.dumps(rec, indent=1) + "\n")
    n = sum(r["as_expected"] for r in rows)
    L = ["# A2 amendment toys in Julia (entry 20261211T212426Z, part 6)", "",
         f"Julia and StaticArrays: {version}. Each toy in its own process: include src/ToyPkg.jl, call "
         "flux_toy(u_ll, u_rr, 1, CompressibleEulerEquations1D(1.4)) at (rho, v, p) = (1.0, 0.1, 1.0) and "
         "(1.2, 0.05, 0.9); compare with the G3/G4 flux written in the driver (exact log mean). Run before any code of "
         "the amendment. Regenerate: `uv run python benchmark/ec_s4/v4/julia_a2x.py`.", "",
         "## Indexing probes", "", "| id | expression | outcome |", "|---|---|---|"]
    L += [f"| {p['id']} | `{p['expr']}` | {p['outcome']} |" for p in probes]
    L += ["", "## Toys", "", "| entry | toy | expected (entry) | Julia | detail | as expected |", "|---|---|---|---|---|---|"]
    L += [f"| {r['entry']} | {r['id']} | {r['expected']} | {r['got']} | {r['detail'][:60]} | "
          f"{'yes' if r['as_expected'] else 'NO'} |" for r in rows]
    L += ["", f"{n} of {len(rows)} as the entry says.", ""]
    (d / "JULIA_A2X.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    raise SystemExit(main(Path(ap.parse_args().out)))
