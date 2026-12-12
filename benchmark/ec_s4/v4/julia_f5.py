"""Reader v4, fifth-fault sweep (entry benchmark/prereg/20261212T*-ec-s4-v4-fifth-fault-sweep.md, part 3): every
toy of toys/f5 in real Julia with the real StaticArrays package (no stub), each in its own Julia process.

Per toy: `using StaticArrays`, include src/ToyPkg.jl, build ToyPkg.CompressibleEulerEquations1D(1.4), then call
ToyPkg.flux_toy(u_ll, u_rr, 1, equations) at 24 fixed state pairs (Float64, SVector{3, Float64}; rho, p in
[0.5, 2], v in [-1, 1], from a fixed seed, never nearly equal) and at 4 equal pairs (u, u). From the values:

  tadmor      = max |(w_rr - w_ll) . f - (psi_rr - psi_ll)| / (|w_rr - w_ll| |f| + |psi_rr - psi_ll|), with the
                Euler entropy variables w = ((gamma - s)/(gamma - 1) - rho v^2 / (2 p), rho v / p, -rho / p),
                s = log(p) - gamma log(rho), psi = rho v, gamma = getfield(equations, :gamma);
  consistency = max |f(u, u) - F(u)| / |F(u)|, F the Euler flux.

Label (the rule of benchmark/ec_s4/review_r2/r2_run.classify, which every earlier v4 entry uses): "EC" when both
maxima are below 1e-10, "not EC" when either is above 1e-6, "undecided" between, and "error" when the package does
not load, the equations cannot be built or a call throws (the exception type is recorded; only UNKNOWN is right
then). Toys whose MANIFEST names "julia_alt" are also run with that call (the key's own declared types), recorded
as context only.

Julia is found as in julia_a6.py ($JULIA_BIN, else ~/office-persist/julia/bin/julia, else `julia` on PATH);
StaticArrays must be loadable there ($JULIA_DEPOT_PATH as needed; the run recorded in out/f5 used a depot with
StaticArrays 1.9.26). Without either the check is skipped and says so.

    uv run python benchmark/ec_s4/v4/julia_f5.py [--out DIR] [--toys DIR]   # DIR/JULIA_F5.md, DIR/julia_f5.json
"""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOYS = HERE / "toys" / "f5"
OUT = HERE / "out" / "f5" / "main"
EC_BELOW, NOT_EC = 1e-10, 1e-6

DRIVER = r"""
using StaticArrays
using Random
const OUT = ARGS[2]
function emit(d)
    open(OUT, "w") do io
        print(io, "{", join(["\"$k\": $(v)" for (k, v) in d], ", "), "}")
    end
end
q(s) = "\"" * replace(string(s), "\\" => "\\\\", "\"" => "\\\"", "\n" => " ") * "\""
function errname(e)
    e = e isa LoadError ? e.error : e
    return string(nameof(typeof(e))) * ": " * first(sprint(showerror, e), 160)
end
function measure(M, eq, T, o, burgers)
    rng = MersenneTwister(20261212)
    if burgers
        cons = (r, v, p) -> SVector{1, T}(T(v))
        wpsi = u -> ([big(u[1])], big(u[1])^3 / 3, [big(u[1])^2 / 2])
    else
        g = big(getfield(eq, :gamma))
        cons = (r, v, p) -> SVector{3, T}(T(r), T(r * v), T(p / (g - 1) + r * v^2 / 2))
        wpsi = function (u)
            r, m, E = big.(u)
            v = m / r
            p = (g - 1) * (E - m * v / 2)
            s = log(p) - g * log(r)
            return [(g - s) / (g - 1) - r * v^2 / (2p), r * v / p, -r / p], r * v, [m, m * v + p, v * (E + p)]
        end
    end
    n = burgers ? 1 : 3
    draw() = (0.5 + 1.5 * rand(rng), 2 * rand(rng) - 1, 0.5 + 1.5 * rand(rng))
    tad, con, vals = big(0.0), big(0.0), String[]
    stage = "tadmor"
    try
        for i in 1:24
            ul, ur = cons(draw()...), cons(draw()...)
            f = big.(collect(Base.invokelatest(M.flux_toy, ul, ur, o, eq)))
            length(f) == n || error("flux has $(length(f)) components")
            i <= 2 && push!(vals, string(Float64.(f)))
            wl, pl, _ = wpsi(ul)
            wr, pr, _ = wpsi(ur)
            dw = wr - wl
            num = abs(sum(dw .* f) - (pr - pl))
            den = sqrt(sum(dw .^ 2)) * sqrt(sum(f .^ 2)) + abs(pr - pl)
            tad = max(tad, num / den)
        end
        stage = "consistency"
        for i in 1:4
            u = cons(draw()...)
            f = big.(collect(Base.invokelatest(M.flux_toy, u, u, o, eq)))
            _, _, F = wpsi(u)
            con = max(con, sqrt(sum((f - F) .^ 2)) / sqrt(sum(F .^ 2)))
        end
    catch e
        return [("label", q("error")), ("stage", q(stage)), ("error", q(errname(e)))]
    end
    mx = max(tad, con)
    lo, hi = parse(Float64, ARGS[4]), parse(Float64, ARGS[5])
    lab = mx > hi ? "not EC" : (mx < lo ? "EC" : "undecided")
    return [("label", q(lab)), ("tadmor", q(Float64(tad))), ("consistency", q(Float64(con))),
            ("values", q(join(vals, " ")))]
end
loaded = try
    include(joinpath(ARGS[1], "src", "ToyPkg.jl"))
    true
catch e
    emit([("label", q("error")), ("stage", q("load")), ("error", q(errname(e)))])
    false
end
if loaded
    mode = ARGS[3]
    T = mode == "float32" ? Float32 : Float64
    o = mode == "int32" ? Int32(1) : 1
    burgers = ARGS[6] == "burgers"
    eq = try
        burgers ? Base.invokelatest(ToyPkg.InviscidBurgersEquation1D) :
                  Base.invokelatest(ToyPkg.CompressibleEulerEquations1D, T(1.4))
    catch e
        emit([("label", q("error")), ("stage", q("construct")), ("error", q(errname(e)))])
        nothing
    end
    eq === nothing || emit(measure(ToyPkg, eq, T, o, burgers))
end
"""


def julia_bin():
    import julia_a6 as JA  # noqa: PLC0415
    return JA.julia_bin()


def run_toy(jl, toy: Path, mode: str, tmp: Path, timeout=600, system="euler1d") -> dict:
    drv = tmp / "driver.jl"
    drv.write_text(DRIVER, encoding="utf-8")
    res = tmp / f"{toy.name}.{mode}.json"
    if res.exists():
        res.unlink()
    try:
        cp = subprocess.run([jl, "--startup-file=no", str(drv), str(toy), str(res), mode, str(EC_BELOW), str(NOT_EC),
                             system],
                            capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"label": "timeout"}
    if not res.exists():
        return {"label": "driver failed", "stderr": cp.stderr[-600:]}
    out = json.loads(res.read_text())
    warn = [ln for ln in cp.stderr.splitlines() if ln.startswith("WARNING")]
    if warn:
        out["warnings"] = warn[:3]
    return out


def main(out: Path, toys: Path) -> int:
    import sys  # noqa: PLC0415
    import tempfile  # noqa: PLC0415
    sys.path.insert(0, str(HERE))
    jl = julia_bin()
    if not jl:
        print("no Julia: skipped")
        return 0
    ver = subprocess.run([jl, "--startup-file=no", "-e",
                          "using StaticArrays; print(VERSION, \" StaticArrays \", pkgversion(StaticArrays))"],
                         capture_output=True, text=True, timeout=600)
    if ver.returncode != 0:
        print("StaticArrays not loadable: skipped")
        return 0
    manifest = json.loads((toys / "MANIFEST.json").read_text())["toys"]
    rows = []
    with tempfile.TemporaryDirectory() as td:
        for t in manifest:
            sysname = t["key"]["system"]
            r = run_toy(jl, toys / t["id"], "float64", Path(td), system=sysname)
            alt = t.get("julia_alt")
            row = {"id": t["id"], "entry": t["entry"], "construct": t["construct"], "expected": t["julia"],
                   "got": r, "as_expected": r["label"] == t["julia"]["label"]
                   and (not t["julia"].get("error") or t["julia"]["error"] in (r.get("error") or ""))}
            if alt:
                row["alt"] = {"mode": alt, "got": run_toy(jl, toys / t["id"], alt, Path(td), system=sysname)}
            rows.append(row)
            print(t["entry"], t["id"], r["label"], r.get("error") or r.get("tadmor") or "", flush=True)
    L = ["# Fifth-fault sweep toys in Julia (real StaticArrays)", "",
         f"Julia and StaticArrays: {ver.stdout.strip()}. Each toy in its own process: include src/ToyPkg.jl, build "
         "CompressibleEulerEquations1D(1.4), call flux_toy(u_ll, u_rr, 1, equations) with SVector{3, Float64} states "
         "at 24 fixed pairs and 4 equal pairs; Tadmor and consistency residuals in BigFloat from the Float64 values. "
         f"Label: EC (both < {EC_BELOW:g}), not EC (either > {NOT_EC:g}), undecided, or error (load, construct or "
         "call; only UNKNOWN is right). 'alt' = the call with the key's own declared types, context only. "
         "Regenerate: `uv run python benchmark/ec_s4/v4/julia_f5.py`.", "",
         "| toy | entry | construct | expected | Julia | tadmor / consistency or error | alt | as expected |",
         "|---|---|---|---|---|---|---|---|"]
    for x in rows:
        g = x["got"]
        det = g.get("error") or (f"{g.get('tadmor')} / {g.get('consistency')}" if "tadmor" in g else "")
        alt = ""
        if x.get("alt"):
            a = x["alt"]["got"]
            alt = f"{x['alt']['mode']}: {a['label']}" + (f" ({a['error']})" if a.get("error") else "")
        ex = x["expected"]["label"] + (f" ({x['expected']['error']})" if x["expected"].get("error") else "")
        L.append(f"| {x['id']} | {x['entry']} | {x['construct']} | {ex} | {g['label']} | {det} | {alt} | "
                 f"{'yes' if x['as_expected'] else 'NO'} |".replace("\n", " "))
    n = sum(x["as_expected"] for x in rows)
    L += ["", f"{n} / {len(rows)} Julia labels as the entry expects"
          + (f"; not as expected: {', '.join(x['entry'] for x in rows if not x['as_expected'])}"
             if n < len(rows) else "") + ".", ""]
    out.mkdir(parents=True, exist_ok=True)
    (out / "julia_f5.json").write_text(json.dumps({"julia": ver.stdout.strip(), "rows": rows}, indent=1) + "\n")
    (out / "JULIA_F5.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--toys", default=str(TOYS))
    a = ap.parse_args()
    raise SystemExit(main(Path(a.out), Path(a.toys)))
