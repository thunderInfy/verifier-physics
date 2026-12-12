"""v5 S2b (prereg 20261212T120849Z part 8): the Float64 differential of a key on Julia 1.13.4, one record per point.

Each record: the reading it checks (direction, check), the point as exact input atoms (rho_S, w<i>_S, p_S or u_S,
G = gamma - 1 with gamma the Float64 1.4, n<i>), the relative residual of Julia's Float64 flux there (mpmath, 50
digits), and whether the point is in the claim's domain (rho, p > 0). verdict.py decides which points count (all for
VERIFIED; those where the hypothesis holds exactly for VERIFIED-UNDER).

  toys:  J0's driver and point set P (julia_blind1.run_process / point_sets / residuals, orientation 1), run with
         Julia 1.13.4 in the IR's environment (real_vs_slice.env113);
  Trixi: a driver loading the real Trixi.jl as the export did, point set T (below), residuals generalised to d and a
         direction n (residual() below; for d = 1, orientation 1 it is julia_blind1.residuals' formula).
"""
from __future__ import annotations

import json
import subprocess
import struct
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIFF_BOUND = 1e-6          # julia_blind1.NOT_EC_F64, as verdict.DIFF_BOUND
GAMMA = 1.4
G_EXACT = Fraction(GAMMA) - 1
TIMEOUT = 1800

# ------------------------------------------------------------------------------------------------ point set T
STATES = {          # primitive (rho, v, p); the first d velocity components are used
    "A": (1.0, (0.1, -0.2, 0.3), 1.0),
    "B": (1.5, (0.25, 0.1, -0.1), 0.75),
    "C": (0.7, (-0.3, 0.2, 0.05), 2.0),
    "D": (2.2, (0.5, -0.4, 0.2), 1.3),
    "A2": (1.001, (0.1, -0.2, 0.3), 1.002),
    "B2": (1.5015, (0.25, 0.1, -0.1), 1.2),
}
BURGERS = {"A": 1.0, "B": 2.0, "C": -1.5, "D": 0.25, "A2": 3.0, "B2": 0.5}
NORMALS = {1: [(0.8,), (-1.3,)], 2: [(0.6, 0.8), (-0.3, 1.1)], 3: [(0.36, 0.48, 0.8), (1.0, -0.5, 0.25)]}


def conserved(name: str, d: int, system: str) -> list[float]:
    """Float64, as julia_blind1._euler: rho, rho v_i, p / (1.4 - 1) + rho |v|^2 / 2 (left to right)."""
    if system == "burgers":
        return [BURGERS[name]]
    rho, v, p = STATES[name]
    v = v[:d]
    ke = 0.0
    for x in v:
        ke = ke + x * x
    return [rho] + [rho * x for x in v] + [p / (GAMMA - 1) + rho * ke / 2]


def point_set_t(system: str, d: int, direction: str) -> list[dict]:
    """[{direction, check, uL, uR, n}] for one Trixi key; direction "orientation" -> every orientation 1..d,
    "normal" -> the two normals of NORMALS[d] (reading "n")."""
    names = list(STATES)
    dirs = [(i, None) for i in range(1, d + 1)] if direction == "orientation" else [("n", n) for n in NORMALS[d]]
    out = []
    for dr, n in dirs:
        for a in names:
            for b in names:
                if a != b:
                    out.append({"direction": dr, "check": "tadmor", "uL": conserved(a, d, system),
                                "uR": conserved(b, d, system), "n": n, "states": f"{a},{b}"})
        for a in names:
            u = conserved(a, d, system)
            out.append({"direction": dr, "check": "consistency", "uL": u, "uR": u, "n": n, "states": f"{a},{a}"})
    return out


# ------------------------------------------------------------------------------------------------ exact atoms
def atoms(system: str, d: int, uL: list, uR: list, n) -> dict:
    """The point as v4's input atoms, exactly (the Float64 values' binary values); plus G, and n<i> for a normal."""
    pt = {"G": G_EXACT, "g": Fraction(1), "a": Fraction(1)}
    for side, u in (("L", uL), ("R", uR)):
        u = [Fraction(x) for x in u]
        if system == "burgers":
            pt[f"u_{side}"] = u[0]
            continue
        rho = u[0]
        w = [m / rho for m in u[1:1 + d]] if rho else [Fraction(0)] * d
        pt[f"rho_{side}"] = rho
        for i, x in enumerate(w, 1):
            pt[f"w{i}_{side}"] = x
        pt[f"p_{side}"] = G_EXACT * (u[1 + d] - rho * sum(x * x for x in w) / 2)
    if n is not None:
        for i, x in enumerate(n, 1):
            pt[f"n{i}"] = Fraction(x)
    return pt


def in_domain(pt: dict) -> bool:
    return all(v > 0 for k, v in pt.items() if k.startswith(("rho_", "p_")))


# ------------------------------------------------------------------------------------------------ residual
def residual(system: str, d: int, check: str, uL, uR, n, f) -> float:
    """Relative residual (julia_blind1.residuals' form) of one point, generalised to d and a direction n (a tuple,
    or None for orientation `n` given as an int in 1..d). mpmath, 50 digits, gamma = the Float64 1.4."""
    import mpmath as mp  # noqa: PLC0415
    mp.mp.dps = 50
    G = mp.mpf(GAMMA)
    nv = [mp.mpf(x) for x in n]
    f = [mp.mpf(x) for x in f]
    if any(not mp.isfinite(x) for x in f):
        return float("inf")

    def wpsi(u):
        if system == "burgers":
            x = mp.mpf(u[0])
            return [x], x ** 3 / 6 * nv[0], [x * x / 2 * nv[0]]
        u = [mp.mpf(x) for x in u]
        r, m, E = u[0], u[1:1 + d], u[1 + d]
        v = [x / r for x in m]
        v2 = sum(x * x for x in v)
        p = (G - 1) * (E - r * v2 / 2)
        s = mp.log(p) - G * mp.log(r)
        vn = sum(a * b for a, b in zip(v, nv))
        w = [(G - s) / (G - 1) - r * v2 / (2 * p)] + [r * x / p for x in v] + [-r / p]
        F = [r * vn] + [r * x * vn + p * ni for x, ni in zip(v, nv)] + [vn * (E + p)]
        return w, r * vn, F
    if check == "tadmor":
        wl, pl, _ = wpsi(uL)
        wr, pr, _ = wpsi(uR)
        dw = [a - b for a, b in zip(wr, wl)]
        num = abs(sum(a * b for a, b in zip(dw, f)) - (pr - pl))
        den = mp.sqrt(sum(a * a for a in dw)) * mp.sqrt(sum(b * b for b in f)) + abs(pr - pl)
        return float(num / den if den else (mp.inf if num else mp.mpf(0)))
    _, _, F = wpsi(uL)
    nF = mp.sqrt(sum(b * b for b in F))
    dd = mp.sqrt(sum((a - b) ** 2 for a, b in zip(f, F)))
    return float(dd / nF if nF else (mp.inf if dd else mp.mpf(0)))


# ------------------------------------------------------------------------------------------------ Trixi driver
TRIXI_DRIVER = r"""
using StaticArrays
const INP, OUT = ARGS[1], ARGS[2]
hx(x::Float64) = string(reinterpret(UInt64, x), base = 16)
fx(s) = reinterpret(Float64, parse(UInt64, s, base = 16))
function errtext(e)
    e = e isa LoadError ? e.error : e
    m = try first(replace(sprint(showerror, e), "\n" => " "), 300) catch; "" end
    return string(nameof(typeof(e))) * ": " * m
end
res = String[]
Trixi = try
    Base.require(Main, :Trixi)
catch e
    open(io -> print(io, "failed to load\t" * errtext(e)), OUT, "w")
    exit(0)
end
push!(res, "version\t" * string(VERSION) * "\t" * string(pkgversion(Trixi)) * "\t" * pkgdir(Trixi))
for ln in eachline(INP)
    isempty(ln) && continue
    tag, name, sys, ds, dir, ul, ur = split(ln, "|")
    d = parse(Int, ds)
    r = try
        eq = sys == "burgers" ? Base.invokelatest(getglobal(Trixi, :InviscidBurgersEquation1D)) :
             Base.invokelatest(getglobal(Trixi, Symbol("CompressibleEulerEquations$(d)D")), 1.4)
        f = getglobal(Trixi, Symbol(name))
        uL = [fx(h) for h in split(ul)]
        uR = [fx(h) for h in split(ur)]
        N = length(uL)
        a, b = SVector{N,Float64}(uL...), SVector{N,Float64}(uR...)
        dr = startswith(dir, "o:") ? parse(Int, dir[3:end]) : SVector{d,Float64}([fx(h) for h in split(dir[3:end])]...)
        m = Base.invokelatest(which, f, Tuple{typeof(a), typeof(b), typeof(dr), typeof(eq)})
        out = Base.invokelatest(f, a, b, dr, eq)
        "ok\t" * string(basename(string(m.file)), ":", m.line) * "\t" * join([hx(Float64(x)) for x in out], " ")
    catch e
        "threw\t\t" * errtext(e)
    end
    push!(res, tag * "\t" * r)
end
open(io -> print(io, join(res, "\n")), OUT, "w")
"""


def _h(x: float) -> str:
    return struct.pack(">d", x).hex()


def _f(h: str) -> float:
    return struct.unpack(">d", bytes.fromhex(h.rjust(16, "0")))[0]


def trixi_runs(keys: list[dict], tmp: Path) -> dict:
    """One Julia 1.13.4 process for every key: {key id: {"outcome", "points": [...], "method_loc"}}.
    keys: [{"id", "name", "system", "direction"}] (the export's job)."""
    import export_ir as E  # noqa: PLC0415
    import ec_reader  # noqa: PLC0415, F401  (v4/reader on sys.path via translate)
    from ec_reader import SYSTEMS  # noqa: PLC0415
    env = E.RVS.env113(tmp / "env113")
    lines, plan = [], {}
    for k in keys:
        kind, d = SYSTEMS[k["system"]]
        pts = point_set_t(k["system"], d, k["direction"])
        plan[k["id"]] = (k, d, pts)
        for i, p in enumerate(pts):
            dr = f"o:{p['direction']}" if p["n"] is None else "n:" + " ".join(_h(x) for x in p["n"])
            lines.append("|".join([f"{k['id']}#{i}", k["name"], k["system"], str(d), dr,
                                   " ".join(_h(x) for x in p["uL"]), " ".join(_h(x) for x in p["uR"])]))
    (tmp / "driver.jl").write_text(TRIXI_DRIVER)
    (tmp / "in.txt").write_text("\n".join(lines) + "\n")
    out = tmp / "out.txt"
    cp = subprocess.run([str(E.RVS.JULIA113), "--startup-file=no", str(tmp / "driver.jl"), str(tmp / "in.txt"),
                         str(out)], env=env, capture_output=True, text=True, timeout=TIMEOUT)
    if not out.exists():
        err = f"driver ended without a result (exit {cp.returncode}): {cp.stderr[-300:]}"
        return {kid: {"outcome": "threw", "error": err, "points": []} for kid in plan}
    text = out.read_text()
    if text.startswith("failed to load"):
        return {kid: {"outcome": "threw", "error": text, "points": []} for kid in plan}
    got, version = {}, None
    for ln in text.splitlines():
        tag, kind, loc, rest = (ln.split("\t") + ["", "", ""])[:4]
        if tag == "version":
            version = {"julia": kind, "trixi": loc}
            continue
        got[tag] = (kind, loc, rest)
    res = {}
    for kid, (k, d, pts) in plan.items():
        recs, locs, err = [], set(), None
        for i, p in enumerate(pts):
            kind, loc, rest = got.get(f"{kid}#{i}", ("threw", "", "no output"))
            if kind != "ok":
                err = err or rest
                continue
            locs.add(loc)
            f = [_f(h) for h in rest.split()]
            n = p["n"] if p["n"] is not None else tuple(1.0 if j == p["direction"] else 0.0 for j in range(1, d + 1))
            pt = atoms(k["system"], d, p["uL"], p["uR"], p["n"])
            recs.append({"direction": p["direction"], "check": p["check"], "states": p["states"],
                         "atoms": {a: str(v) for a, v in sorted(pt.items())}, "in_domain": in_domain(pt),
                         "residual": residual(k["system"], d, p["check"], p["uL"], p["uR"], n, f)})
        res[kid] = {"outcome": "threw" if err else "ran", "error": err, "points": recs, "method_loc": sorted(locs),
                    "versions": version, "bound": DIFF_BOUND, "point_set": "T"}
    return res


# ------------------------------------------------------------------------------------------------ toys (J0)
def _jb():
    if str(HERE.parent / "v4") not in sys.path:
        sys.path.insert(0, str(HERE.parent / "v4"))
    import julia_blind1 as JB  # noqa: PLC0415
    return JB


def toy_run(toy_dir: Path, system: str, tmp: Path) -> dict:
    """J0's driver and point set P on Julia 1.13.4, one record per point (orientation 1). The caller sets the
    environment (toy_runs: real_vs_slice.env113, once for the whole batch)."""
    import export_ir as E  # noqa: PLC0415
    JB = _jb()
    sets = JB.point_sets(system)
    pairs, nd = sets["P"]
    r = JB.run_process(str(E.RVS.JULIA113), toy_dir, "float64", system, {"P": sets["P"]}, tmp)
    if "sets" not in r or r["sets"]["P"]["outcome"] != "ok":
        return {"outcome": "threw", "error": r.get("error") or r["sets"]["P"].get("error"), "points": [],
                "bound": DIFF_BOUND, "point_set": "P"}
    vals = [[JB._num(x, "float64") for x in f] for f in r["sets"]["P"]["values"]]
    n = 1 if system == "burgers" else 3
    recs = []
    for i, (pr, f) in enumerate(zip(pairs, vals)):
        t, c = JB.residuals(system, [pr], [f], 1 if i < nd else 0, 50)
        pt = atoms(system, 1, pr[:n], pr[n:], None)
        recs.append({"direction": 1, "check": "tadmor" if i < nd else "consistency", "index": i,
                     "atoms": {a: str(v) for a, v in sorted(pt.items())}, "in_domain": in_domain(pt),
                     "residual": t if i < nd else c})
    return {"outcome": "ran", "error": None, "points": recs, "bound": DIFF_BOUND, "point_set": "P"}


def toy_runs(toys: list[tuple[str, Path, str]], parallel: int = 2) -> dict:
    """{toy id: toy_run(...)} for [(id, dir, system)], each in its own temp dir; one environment (env113) for all,
    set once for the batch (julia_blind1.run_process inherits os.environ)."""
    import concurrent.futures as cf  # noqa: PLC0415

    import export_ir as E  # noqa: PLC0415
    import verdict as V  # noqa: PLC0415

    def one(t):
        with tempfile.TemporaryDirectory() as td:
            return t[0], toy_run(t[1], t[2], Path(td))
    with tempfile.TemporaryDirectory() as envdir:
        env = E.RVS.env113(Path(envdir) / "env113")
        with V._environ(env), cf.ThreadPoolExecutor(parallel) as ex:
            return dict(ex.map(one, toys))


def dump(d: dict) -> str:
    return json.dumps(d, sort_keys=True, default=str)
