"""Reader v4, fifth-fault sweep (entry benchmark/prereg/20261212T022126Z-ec-s4-v4-fifth-fault-sweep.md, part 3,
as corrected in its RECORD entry): every toy of toys/f5 in real Julia with the real StaticArrays package (no stub),
each in its own Julia process.

Per toy, Julia does only this: `using StaticArrays`, include src/ToyPkg.jl, build
ToyPkg.CompressibleEulerEquations1D(1.4) (InviscidBurgersEquation1D() for a Burgers key), and call
ToyPkg.flux_toy(u_ll, u_rr, 1, equations) on SVector{3, Float64} states (SVector{1, Float64} for Burgers): 24
distinct fixed pairs (rho, p in [0.5, 2], v in [-1, 1], Python's random.Random(20261212)) and 4 equal pairs (u, u).
The states go in and the flux values come out as the exact Float64 bits (hex), so a toy's Base piracy cannot change
the measurement; the residuals are computed here, in mpmath at 50 digits, from those exact values:

  tadmor      = max |(w_rr - w_ll) . f - (psi_rr - psi_ll)| / (|w_rr - w_ll| |f| + |psi_rr - psi_ll|), with the
                Euler entropy variables w = ((gamma - s)/(gamma - 1) - rho v^2 / (2 p), rho v / p, -rho / p),
                s = log(p) - gamma log(rho), psi = rho v, gamma = 1.4 as Julia's Float64 (Burgers: w = u,
                psi = w F - q = u^3/6);
  consistency = max |f(u, u) - F(u)| / |F(u)| over the equal pairs, F the Euler (Burgers) flux.

Corrections after the first run, before any record was committed (both in the RECORD entry): the Burgers potential
was u^3/3 (the entropy flux q, not psi), so the Burgers control came out not EC; and the residuals were computed in
BigFloat in the same Julia process, which toy F35's `Base.convert(::Type{Float64}, ::Int)` broke.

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
const OUT = ARGS[2]
w(s) = open(io -> print(io, s), OUT, "w")
function errname(e)
    e = e isa LoadError ? e.error : e
    t = string(nameof(typeof(e)))
    m = try
        first(replace(sprint(showerror, e), "\n" => " ", "\t" => " "), 160)
    catch
        ""
    end
    return t * ": " * m
end
hx(x::Float64) = string(reinterpret(UInt64, x), base = 16)
fx(s) = reinterpret(Float64, parse(UInt64, s, base = 16))
const MODE, SYS = ARGS[3], ARGS[4]
const T = MODE == "float32" ? Float32 : Float64
const O = MODE == "int32" ? Int32(1) : 1
const N = SYS == "burgers" ? 1 : 3
pairs = [split(l) for l in eachline(ARGS[5]) if !isempty(l)]
loaded = try
    include(joinpath(ARGS[1], "src", "ToyPkg.jl"))
    true
catch e
    w("error\tload\t" * errname(e))
    false
end
if loaded
    eq = try
        SYS == "burgers" ? Base.invokelatest(ToyPkg.InviscidBurgersEquation1D) :
                           Base.invokelatest(ToyPkg.CompressibleEulerEquations1D, T(1.4))
    catch e
        w("error\tconstruct\t" * errname(e))
        nothing
    end
    if eq !== nothing
        lines = String[]
        res = try
            for p in pairs
                v = [T(fx(s)) for s in p]
                ul, ur = SVector{N, T}(v[1:N]...), SVector{N, T}(v[N+1:2N]...)
                f = Base.invokelatest(ToyPkg.flux_toy, ul, ur, O, eq)
                length(f) == N || error("flux has $(length(f)) components")
                push!(lines, join([hx(Float64(x)) for x in f], " "))
            end
            nothing
        catch e
            e
        end
        w(res === nothing ? "ok\t" * join(lines, ";") : "error\tcall\t" * errname(res))
    end
end
"""


def _pairs(system, mode):
    """24 distinct pairs then 4 equal pairs of conserved states, as Python floats (rounded to Float32 in the float32
    mode, as Julia's T(x) rounds them)."""
    import random  # noqa: PLC0415
    import struct  # noqa: PLC0415
    rng = random.Random(20261212)
    r32 = (lambda x: struct.unpack("f", struct.pack("f", x))[0]) if mode == "float32" else (lambda x: x)
    g = r32(1.4)

    def draw():
        rho, v, p = 0.5 + 1.5 * rng.random(), 2 * rng.random() - 1, 0.5 + 1.5 * rng.random()
        if system == "burgers":
            return [r32(v)]
        return [r32(rho), r32(rho * v), r32(p / (g - 1) + rho * v * v / 2)]
    out = [draw() + draw() for _ in range(24)]
    for _ in range(4):
        u = draw()
        out.append(u + u)
    return out, g


def _residuals(system, pairs, fluxes, g):
    """(tadmor, consistency): relative maxima, in mpmath at 50 digits from the exact float values."""
    import mpmath as mp  # noqa: PLC0415
    mp.mp.dps = 50
    G = mp.mpf(g)

    def wpsi(u):
        if system == "burgers":
            x = mp.mpf(u[0])
            return [x], x ** 3 / 6, [x * x / 2]          # w = u, psi = w f - q = u^3/2 - u^3/3, F = u^2/2
        r, m, E = (mp.mpf(x) for x in u)
        v = m / r
        p = (G - 1) * (E - m * v / 2)
        s = mp.log(p) - G * mp.log(r)
        return [(G - s) / (G - 1) - r * v * v / (2 * p), r * v / p, -r / p], r * v, [m, m * v + p, v * (E + p)]
    n = 1 if system == "burgers" else 3
    tad = con = mp.mpf(0)
    for i, (pr, f) in enumerate(zip(pairs, fluxes)):
        f = [mp.mpf(x) for x in f]
        ul, ur = pr[:n], pr[n:]
        if i < 24:
            wl, pl, _ = wpsi(ul)
            wr, pR, _ = wpsi(ur)
            dw = [a - b for a, b in zip(wr, wl)]
            num = abs(sum(a * b for a, b in zip(dw, f)) - (pR - pl))
            den = mp.sqrt(sum(a * a for a in dw)) * mp.sqrt(sum(b * b for b in f)) + abs(pR - pl)
            tad = max(tad, num / den)
        else:
            _, _, F = wpsi(ul)
            con = max(con, mp.sqrt(sum((a - b) ** 2 for a, b in zip(f, F))) / mp.sqrt(sum(b * b for b in F)))
    return float(tad), float(con)


def local_paths_out(text: str) -> str:
    """Julia's messages name the toy's file by its absolute (or ~/) path; keep the repository-relative part."""
    root = HERE.parents[2]
    pre = [str(root) + "/"]
    try:
        pre.append("~/" + str(root.relative_to(Path.home())) + "/")
    except ValueError:
        pass
    for p in pre:
        text = text.replace(p, "")
    return text


def julia_bin():
    import julia_a6 as JA  # noqa: PLC0415
    return JA.julia_bin()


def run_toy(jl, toy: Path, mode: str, tmp: Path, timeout=600, system="euler1d") -> dict:
    import struct  # noqa: PLC0415
    drv = tmp / "driver.jl"
    drv.write_text(DRIVER, encoding="utf-8")
    pairs, g = _pairs(system, mode)
    inp = tmp / f"{toy.name}.{mode}.in"
    inp.write_text("\n".join(" ".join(struct.pack(">d", x).hex() for x in p) for p in pairs) + "\n")
    res = tmp / f"{toy.name}.{mode}.out"
    if res.exists():
        res.unlink()
    try:
        cp = subprocess.run([jl, "--startup-file=no", str(drv), str(toy), str(res), mode, system, str(inp)],
                            capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"label": "timeout"}
    if not res.exists():
        return {"label": "driver failed", "stderr": cp.stderr[-600:]}
    kind, _, rest = res.read_text().partition("\t")
    if kind == "error":
        stage, _, err = rest.partition("\t")
        return {"label": "error", "stage": stage, "error": local_paths_out(err)}
    fluxes = [[struct.unpack(">d", bytes.fromhex(h.rjust(16, "0")))[0] for h in ln.split()] for ln in rest.split(";")]
    tad, con = _residuals(system, pairs, fluxes, g)
    mx = max(tad, con)
    lab = "not EC" if mx > NOT_EC else ("EC" if mx < EC_BELOW else "undecided")
    out = {"label": lab, "tadmor": repr(tad), "consistency": repr(con), "values": " ".join(map(repr, fluxes[0]))}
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
