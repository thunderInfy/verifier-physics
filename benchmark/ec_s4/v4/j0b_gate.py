"""J0b: J0 (j0_gate.py, unchanged and still pinned by its entries) extended to the 2D / 3D Euler, shallow-water and
linear-advection systems, and to the normal-direction form of a flux. The rule is fixed by the prereg amendment that
pins this file by sha256; this docstring restates it. A precondition, NOT a proof.

What J0b adds to J0, and nothing else:
  systems   SYSTEMS below: J0's two (euler1d, burgers) and euler2d, euler3d, swe1d, swe2d, advection. Equations
            types are built as J0 builds them, from the key method's declared fourth parameter type as the reader read
            it: Euler T(1.4), shallow water T(9.81), advection T(1.25), Burgers T() (CONSTRUCT).
  points    euler1d / burgers: J0's P unchanged (julia_blind1.point_sets(system)["P"]). The new systems: 24 distinct
            pairs then 4 equal pairs, drawn by random.Random(SEEDS[system]) as julia_f5._pairs draws euler1d's
            (rho, p in [0.5, 2), each velocity component in [-1, 1), h in [0.5, 2), advected u in [-1, 1)), converted to
            conserved Float64 states with gamma = 1.4. 28 points per system, as J0.
  atoms     the reader's (ec_check certificate 'atoms'): Euler rho_S, w<i>_S, p_S and G; shallow water h_S, w<i>_S and g;
            advection u_S and a; Burgers u_S; normal n1..nd. Values: each Float64 of the point (and of the normal, and
            of gamma / gravity / velocity) taken as an exact rational; w_i = m_i / rho (or / h), p = G (E - sum m_i^2 /
            (2 rho)), G = Fraction(1.4) - 1, g = Fraction(9.81), a = Fraction(1.25).
  call form the reader's certificate records which form it read ('direction': 'orientation' or 'normal', from the key
            method's declared third parameter type). Orientation: J0b calls f(u_ll, u_rr, o, equations) at every
            o in 1..d and compares with the certificate's Tadmor reading in direction o. Normal: f(u_ll, u_rr, n,
            equations) with n = SVector{d}(...) at every normal in NORMALS[d], compared with the certificate's Tadmor
            reading in direction 'n' evaluated with n1..nd = n. The form is the certificate's as the row's own stack
            read the key, else another stack's reading of the same key (form_of); none recorded: the orientation form
            (as J0), and a row without a certificate has no exact value. A key that has no method for the form it is called with:
            'threw MethodError' (J0's rule). which() is taken at the called form's argument types.
  the gate  per call, J0's gate (j0_gate.gate) unchanged: J0a / J0c / J0b (differential, Float64 then BigFloat) /
            J0d (N_MIN = 12 counted points, per call). A yes is kept only if every call passes. The reasons of all
            calls are merged: per reason the first call (in call order) that fired it, its detail followed by
            "[at <call>]"; the reported reason is the first in J0's order. On a key with one call (euler1d / burgers orientation form) this is J0's gate exactly, so
            J0's verdict, reason and detail on those rows are reproduced (tested).

    uv run python benchmark/ec_s4/v4/j0b_gate.py run [--only SET ...]    # out/j0b/run/ (resumable), then report
    uv run python benchmark/ec_s4/v4/j0b_gate.py report
    uv run python benchmark/ec_s4/v4/j0b_gate.py --reader STACK SET IDS_JSON   (internal: reader rows, JSON)
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import json
import os
import random
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import j0_gate as JG  # noqa: E402

OUT = HERE / "out" / "j0b"
RUN = OUT / "run"

# system -> (kind, dimension d, components N)
SYSTEMS = {"euler1d": ("euler", 1, 3), "burgers": ("burgers", 1, 1), "euler2d": ("euler", 2, 4),
           "euler3d": ("euler", 3, 5), "swe1d": ("swe", 1, 2), "swe2d": ("swe", 2, 3),
           "advection": ("advection", 1, 1)}
CONSTRUCT = {"euler": 1.4, "swe": 9.81, "advection": 1.25, "burgers": None}   # the equations type's one argument
PARAM_ATOM = {"euler": "G", "swe": "g", "advection": "a"}
SEEDS = {"euler2d": 2026121202, "euler3d": 2026121203, "swe1d": 2026121211, "swe2d": 2026121212,
         "advection": 2026121221}
NORMALS = {1: [(1.0,), (-0.75,), (2.5,)],
           2: [(1.0, 0.0), (0.0, 1.0), (0.6, 0.8), (-1.25, 0.5), (2.0, -3.0)],
           3: [(1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), (0.48, 0.6, 0.64), (-1.5, 0.25, 2.0)]}
EQ_DEFAULT = {"euler1d": "CompressibleEulerEquations1D", "euler2d": "CompressibleEulerEquations2D",
              "euler3d": "CompressibleEulerEquations3D", "swe1d": "ShallowWaterEquations1D",
              "swe2d": "ShallowWaterEquations2D", "advection": "LinearScalarAdvectionEquation1D",
              "burgers": "InviscidBurgersEquation1D"}


# ================================================================================================ points, atoms

def points(system: str) -> list:
    """P for a system: J0's P for euler1d / burgers; else 24 distinct pairs then 4 equal pairs from SEEDS[system]."""
    if system in JG.SYSTEMS:
        return JG.points(system)
    kind, d, _ = SYSTEMS[system]
    rng = random.Random(SEEDS[system])
    g = 1.4

    def draw():
        if kind == "advection":
            return [2 * rng.random() - 1]
        a = 0.5 + 1.5 * rng.random()                         # rho or h
        v = [2 * rng.random() - 1 for _ in range(d)]
        if kind == "swe":
            return [a] + [a * x for x in v]
        p = 0.5 + 1.5 * rng.random()
        return [a] + [a * x for x in v] + [p / (g - 1) + a * sum(x * x for x in v) / 2]
    out = [draw() + draw() for _ in range(24)]
    for _ in range(4):
        u = draw()
        out.append(u + u)
    return out


def atom_values(system: str, pt, normal=None) -> dict:
    """The reader's atoms at a point (and normal), every Float64 taken as an exact rational."""
    if system in JG.SYSTEMS:
        vals = JG.atom_values(system, pt)
    else:
        kind, d, n = SYSTEMS[system]
        vals = {PARAM_ATOM[kind]: Fraction(1.4) - 1 if kind == "euler" else Fraction(CONSTRUCT[kind])}
        for side, u in (("L", pt[:n]), ("R", pt[n:2 * n])):
            q = [Fraction(x) for x in u]
            if kind == "advection":
                vals[f"u_{side}"] = q[0]
                continue
            a = q[0]
            m = q[1:1 + d]
            for i, mi in enumerate(m, 1):
                vals[f"w{i}_{side}"] = mi / a
            if kind == "swe":
                vals[f"h_{side}"] = a
            else:
                vals[f"rho_{side}"] = a
                vals[f"p_{side}"] = vals["G"] * (q[1 + d] - sum(mi * mi for mi in m) / (2 * a))
    if normal is not None:
        for i, x in enumerate(normal, 1):
            vals[f"n{i}"] = Fraction(x)
    return vals


def admissible(system: str, pt) -> bool:
    kind, _, _ = SYSTEMS[system]
    v = atom_values(system, pt)
    return all(v[k] > 0 for k in v if k.split("_")[0] in ("rho", "p", "h", "G", "g"))


def calls_of(system: str, direction_kind: str | None) -> list:
    """The calls J0b makes: orientations 1..d, or the listed normals (tuples)."""
    _, d, _ = SYSTEMS[system]
    if direction_kind == "normal":
        return list(NORMALS[d])
    return list(range(1, d + 1))


def call_label(c) -> str:
    return f"orientation {c}" if isinstance(c, int) else "normal (" + ", ".join(repr(x) for x in c) + ")"


# ================================================================================================ exact values

def _reading(cert: dict, direction):
    for r in cert.get("readings") or []:
        if r.get("check") == "tadmor" and r.get("direction") == direction:
            return r["outputs"]
    return None


def _rows(cert, nodes, outs, system, normal):
    mp = JG._mp()
    rows = []
    for pt in points(system):
        try:
            with mp.workprec(JG.PREC):
                vals, mags, allv = JG.evaluate_trace(nodes, atom_values(system, pt, normal), outs)
                row = {"e": [mp.nstr(JG._f(v), 75, min_fixed=1, max_fixed=0) for v in vals],
                       "M": [mp.nstr(JG._f(m), 6, min_fixed=1, max_fixed=0) for m in mags]}
        except JG.NoExact as e:
            rows.append({"error": str(e)})
            continue
        try:
            ok, why = JG.hypotheses_hold(cert, nodes, allv, outs)
            row["holds"], row["fails"] = ok, why[:3]
        except JG.NoExact as e:
            row["holds"], row["holds_error"] = None, str(e)
        rows.append(row)
    return {"points": rows}


def exact_at_points(cert: dict, system: str) -> dict:
    """Reader side of J0b for one certificate: {'direction_kind', 'calls': [{'call', 'exact'}]}; each 'exact' is
    J0's {'points': [...]} or {'error': ...}. euler1d / burgers in the orientation form: J0's exact_at_points itself."""
    dk = cert.get("direction")
    if dk not in ("orientation", "normal"):
        return {"direction_kind": None, "error": "the certificate records no call form (orientation / normal)"}
    out = {"direction_kind": dk, "calls": []}
    nodes = cert.get("trace")
    for c in calls_of(system, dk):
        if system in JG.SYSTEMS and dk == "orientation":
            ex = JG.exact_at_points(cert, system)
        else:
            outs = _reading(cert, c if isinstance(c, int) else "n")
            if not nodes or outs is None:
                which = f"direction {c}" if isinstance(c, int) else "direction 'n'"
                ex = {"error": f"no reading in the certificate (no trace / no Tadmor reading in {which})"}
            else:
                ex = _rows(cert, nodes, outs, system, None if isinstance(c, int) else c)
        out["calls"].append({"call": list(c) if not isinstance(c, int) else c, "exact": ex})
    return out


# ================================================================================================ reader side

def reader_rows(stack: str, set_: str, ids: list) -> list:
    """J0's reader_rows (same calls of each stack, same fields), plus the certificate's call form and J0b's exact
    values for every system J0b builds."""
    _, judge, check, combine = JG._stack(stack)
    rows = []
    for id_ in ids:
        src = JG.key_source(set_, id_)
        row = {"set": set_, "id": id_, "stack": stack}
        if "none" in src:
            rows.append(row | {"error": src["none"]})
            continue
        k = src["key"]
        try:
            if src["runner"] == "frozen":
                r = check(src["files"], k["path"], k["system"], name=k["name"], reading=k["reading"])
                verdict = r["verdict"]
            elif stack == "frozen":
                r = check(src["files"], k["path"], k["system"], name=k["name"], reading=k["reading"],
                          direction=k["direction"])
                verdict = combine(judge(src["files"], src["ext"]), r)["verdict"]
            else:
                kw = {"ext": src["ext"]}
                if src["runner"] == "toys":
                    kw["claim"] = k.get("claim", "reals")
                    if stack == "a4" and k.get("domain") is not None:
                        kw["domain"] = k["domain"]
                r = check(src["files"], k["path"], k["system"], name=k["name"], reading=k["reading"],
                          direction=k["direction"], **kw)
                verdict = combine(judge(src["files"], src["ext"]), r)["verdict"]
        except Exception as e:      # noqa: BLE001  (recorded; J0b then has no exact value)
            rows.append(row | {"error": f"reader raised {type(e).__name__}: {e}"})
            continue
        rows.append(row | cert_fields(r, verdict, k["name"], k["system"]))
    return rows


def cert_fields(r: dict, verdict: str, flux: str, system: str) -> dict:
    cert = r.get("certificate") or {}
    m = (cert.get("key") or {}).get("method") or {}
    params = m.get("params") or []
    row = {"verdict_now": verdict, "reader_now": r["verdict"], "method_loc": m.get("loc"),
           "eq_type": params[3][1] if len(params) > 3 else None, "flux": flux, "system": system,
           "inlined": cert.get("inlined") or [], "direction_kind": cert.get("direction")}
    if system in SYSTEMS:
        row["exact_b"] = exact_at_points(cert, system)
    return row


def reader_sub(stack: str, set_: str, ids: list) -> list:
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(ids, f)
        p = f.name
    try:
        cp = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "--reader", stack, set_, p],
                            capture_output=True, text=True)
    finally:
        os.unlink(p)
    if cp.returncode != 0:
        raise RuntimeError(f"reader {stack} {set_} failed: {cp.stderr[-2000:]}")
    return json.loads(cp.stdout.splitlines()[-1])


# ================================================================================================ Julia side

DRIVER = r"""
using StaticArrays
setprecision(BigFloat, 256)
const PKG, OUT, KIND, FLUX, EQT, PARAM, INP, CALLS = ARGS[1], ARGS[2], ARGS[3], ARGS[4], ARGS[5], ARGS[6], ARGS[7], ARGS[8]
const N, D = parse(Int, ARGS[9]), parse(Int, ARGS[10])
const FORM = ARGS[11]
w(s) = open(io -> print(io, s), OUT, "w")
function errtext(e)
    while e isa LoadError || (e isa CompositeException && !isempty(e.exceptions))
        e = e isa LoadError ? e.error : e.exceptions[1]
    end
    m = try
        first(replace(sprint(showerror, e), "\n" => " ", "\t" => " "), 4000)
    catch
        ""
    end
    return string(nameof(typeof(e))) * ": " * m
end
hx(x::Float64) = string(reinterpret(UInt64, x), base = 16)
fx(s) = reinterpret(Float64, parse(UInt64, s, base = 16))
function out(x, mode)
    if mode == "float64"
        x isa Float64 && return hx(x)
        return "t:" * string(nameof(typeof(x))) * ":" * (x isa Real ? hx(Float64(x)) : "")
    end
    x isa BigFloat && return "b:" * string(x)
    return "t:" * string(nameof(typeof(x))) * ":" * (x isa Real ? string(BigFloat(x)) : "")
end
pts = [split(l) for l in eachline(INP) if !isempty(l)]
calls = [split(l) for l in eachline(CALLS) if !isempty(l)]
lines = String[]
loaded = try
    include(joinpath(PKG, "src", "ToyPkg.jl"))
    true
catch e
    w("failed to load\t" * errtext(e))
    false
end
if loaded
    for (mode, conv) in (("float64", x -> x), ("bigfloat", x -> BigFloat(x)))
        eq = try
            T = getfield(ToyPkg, Symbol(EQT))
            KIND == "burgers" ? Base.invokelatest(T) : Base.invokelatest(T, conv(fx(PARAM)))
        catch e
            push!(lines, mode * "\tconstruct\tthrew\t" * errtext(e))
            continue
        end
        f = try
            getfield(ToyPkg, Symbol(FLUX))
        catch e
            push!(lines, mode * "\tconstruct\tthrew\t" * errtext(e))
            continue
        end
        R = typeof(conv(1.0))
        wh = try
            m = FORM == "normal" ? which(f, Tuple{SVector{N, R}, SVector{N, R}, SVector{D, R}, typeof(eq)}) :
                                   which(f, Tuple{SVector{N, R}, SVector{N, R}, Int, typeof(eq)})
            "ok\t" * string(m.file) * ":" * string(m.line)
        catch e
            "threw\t" * errtext(e)
        end
        push!(lines, mode * "\twhich\t" * wh)
        for (c, cl) in enumerate(calls)
            dir = cl[1] == "o" ? parse(Int, cl[2]) : SVector{D}([conv(fx(h)) for h in cl[2:end]]...)
            for (i, p) in enumerate(pts)
                r = try
                    v = [conv(fx(h)) for h in p]
                    ul, ur = SVector{N}(v[1:N]...), SVector{N}(v[N+1:2N]...)
                    fl = Base.invokelatest(f, ul, ur, dir, eq)
                    length(fl) == N || error("flux has $(length(fl)) components, expected $N")
                    "ok\t" * join([out(x, mode) for x in fl], " ")
                catch e
                    "threw\t" * errtext(e)
                end
                push!(lines, mode * "\t" * string(c) * ":" * string(i) * "\t" * r)
            end
        end
    end
    w("ran\n" * join(lines, "\n"))
end
"""


def run_julia(jl, pkg: Path, system: str, flux: str, eqt: str, form: str | None, tmp: Path) -> dict:
    """One Julia process for one package and call form: load, build, which() at the form's argument types, the
    flux at every call and point in Float64, then in BigFloat. {'outcome': 'ran', 'calls': [{'call', 'float64':
    {'which' | 'which_error' | 'construct', 'points'}, 'bigfloat': {...}}]} or {'outcome', 'error'}."""
    kind, d, n = SYSTEMS[system]
    form = "normal" if form == "normal" else "orientation"
    pkg = Path(pkg).resolve()                     # Julia's include() resolves a relative path against the driver's
    calls = calls_of(system, form)
    drv = tmp / "j0b_driver.jl"
    drv.write_text(DRIVER, encoding="utf-8")
    inp = tmp / "points.in"
    inp.write_text("".join(" ".join(JG._hex(x) for x in p) + "\n" for p in points(system)))
    cin = tmp / "calls.in"
    cin.write_text("".join((f"o {c}" if isinstance(c, int) else "n " + " ".join(JG._hex(x) for x in c)) + "\n"
                           for c in calls))
    res = tmp / "result.out"
    param = JG._hex(CONSTRUCT[kind]) if CONSTRUCT[kind] is not None else "0"
    try:
        cp = subprocess.run([jl, "--startup-file=no", str(drv), str(pkg), str(res), kind, flux, eqt, param, str(inp),
                             str(cin), str(n), str(d), form],
                            capture_output=True, text=True, timeout=JG.TIMEOUT, env=JG.julia_env())
    except subprocess.TimeoutExpired:
        return {"outcome": "threw", "error": f"Timeout: no result after {JG.TIMEOUT} s"}
    if not res.exists():
        tail = [ln for ln in cp.stderr.splitlines() if ln.strip()][-3:]
        return {"outcome": "threw", "error": f"ProcessDied: exit {cp.returncode}: " + JG._strip(" | ".join(tail), pkg)}
    text = res.read_text()
    if not text.startswith("ran\n"):
        k, _, err = text.partition("\t")
        return {"outcome": k, "error": JG._strip(err, pkg)}
    head = {"float64": {}, "bigfloat": {}}
    pts = {"float64": {}, "bigfloat": {}}
    for ln in text[4:].splitlines():
        mode, what, rest = ln.split("\t", 2)
        o = head[mode]
        if what == "construct":
            o["construct"] = JG._strip(rest.split("\t", 1)[1], pkg)
        elif what == "which":
            k, _, v = rest.partition("\t")
            if k == "ok":
                f, _, line = v.rpartition(":")
                try:
                    rel = os.path.relpath(os.path.normpath(f), pkg)
                except ValueError:
                    rel = f
                o["which"] = f"{rel}:{line}"
            else:
                o["which_error"] = JG._strip(v, pkg)
        else:
            c, i = (int(x) for x in what.split(":"))
            k, _, v = rest.partition("\t")
            pts[mode][(c, i)] = {"ok": v.split()} if k == "ok" else {"threw": JG._strip(v, pkg)}
    npt = len(points(system))
    out = {"outcome": "ran", "form": form, "calls": []}
    for ci, c in enumerate(calls, 1):
        one = {"call": list(c) if not isinstance(c, int) else c}
        for mode in ("float64", "bigfloat"):
            one[mode] = dict(head[mode]) | {"points": [pts[mode].get((ci, i), {"threw": "Missing: no result for this "
                                                                                         "point"})
                                                       for i in range(1, npt + 1)]}
        out["calls"].append(one)
    return out


# ================================================================================================ the gate

def gate(verdict: str, system: str | None, reader: dict, julia: dict | None, mat: str | None = None) -> dict:
    """J0b on one recorded verdict: J0's gate per call, merged (module docstring). `reader`: a J0b reader row
    (method_loc, exact_b); `julia`: run_julia's result."""
    if verdict not in JG.YES:
        return {"verdict": verdict, "reason": None, "reasons": [], "j0": "not applied"}
    fired = {}
    if mat is not None:
        fired["not materialisable"] = mat
    if system not in SYSTEMS:
        fired["no points"] = f"system {system!r}: the harness builds {sorted(SYSTEMS)} only"
    if fired:
        return JG._out(verdict, fired, {})
    assert len(points(system)) == len(JG.points("euler1d"))       # JG.gate's only other use of the system
    ex = reader.get("exact_b")
    if reader.get("error"):
        per_call = None
        err = {"error": reader["error"]}
    elif not ex or "error" in ex:
        per_call = None
        err = {"error": (ex or {}).get("error") or "no exact values"}
    else:
        per_call, err = ex["calls"], None
    form = (ex or {}).get("direction_kind") or (julia or {}).get("form")   # the run's: another stack's reading
    calls = calls_of(system, form)
    if per_call is not None:
        assert [c["call"] if isinstance(c["call"], int) else tuple(c["call"]) for c in per_call] == calls
    jcalls = None
    if julia is not None and julia.get("outcome") == "ran":
        jcalls = julia["calls"]
        assert len(jcalls) == len(calls)
    det = {"calls": len(calls), "form": form or "orientation (no form recorded)"}
    merged, counted, big, single = {}, [], [], None
    for ci, c in enumerate(calls):
        rd = {"method_loc": reader.get("method_loc")} | (err if per_call is None else {"exact": per_call[ci]["exact"]})
        if julia is None or julia.get("outcome") != "ran":
            jr = julia
        else:
            jr = {"outcome": "ran", "float64": jcalls[ci]["float64"], "bigfloat": jcalls[ci]["bigfloat"]}
        g = JG.gate(verdict, "euler1d", rd, jr)
        single = g
        counted.append(g.get("counted"))
        if g.get("bigfloat_only_points"):
            big.append([ci + 1, g["bigfloat_only_points"]] if len(calls) > 1 else g["bigfloat_only_points"])
        if "which" in g:
            det["which"] = g["which"]
        for r in g["reasons"]:
            if r["reason"] not in merged:
                merged[r["reason"]] = r["detail"] if len(calls) == 1 else f"{r['detail']} [at {call_label(c)}]"
    if len(calls) == 1:                         # J0's fields exactly (bigfloat_only_points only where J0 sets it)
        det["counted"] = counted[0]
        if "bigfloat_only_points" in single:
            det["bigfloat_only_points"] = single["bigfloat_only_points"]
    else:
        det["counted"] = min(x for x in counted if x is not None) if any(x is not None for x in counted) else None
        det["counted_per_call"] = counted
        det["bigfloat_only_points"] = big
    if not merged:
        return {"verdict": verdict, "reason": None, "reasons": [], "j0": "passed"} | det
    return JG._out(verdict, merged, det)


# ================================================================================================ scope and run

def run_reader_side(rows, only=None):
    RUN.mkdir(parents=True, exist_ok=True)
    want = {}
    for s in rows:
        if (only and s["set"] not in only) or s["set"].startswith("r2"):
            continue
        want.setdefault((s["stack"], s["set"]), set()).add(s["id"])
    for (stack, set_), ids in sorted(want.items()):
        p = RUN / f"reader__{stack}__{set_}.json"
        have = {r["id"]: r for r in json.loads(p.read_text())} if p.exists() else {}
        todo = sorted(ids - set(have))
        for j in range(0, len(todo), 40):
            got = reader_sub(stack, set_, todo[j:j + 40])
            have |= {r["id"]: r for r in got}
            p.write_text(json.dumps([have[k] for k in sorted(have)], separators=(",", ":")) + "\n")
            print("reader", stack, set_, len(have), "/", len(ids), flush=True)


def load_reader_side() -> dict:
    out = {}
    for p in sorted(RUN.glob("reader__*.json")):
        for r in json.loads(p.read_text()):
            out[(r["stack"], r["set"], r["id"])] = r
    return out


def form_of(readers: dict, s: dict) -> str | None:
    """The call form of a key: the certificate's, as the row's own stack read it, else another stack's."""
    for stk in (s["stack"], "a6", "a4", "frozen"):
        r = readers.get((stk, s["set"], s["id"]))
        if r and r.get("direction_kind"):
            return r["direction_kind"]
    return None


def eq_type_of(readers: dict, s: dict, system: str) -> str:
    for stk in (s["stack"], "a6", "a4", "frozen"):
        r = readers.get((stk, s["set"], s["id"]))
        if r and r.get("eq_type"):
            return r["eq_type"].split("{")[0]
    return EQ_DEFAULT[system]


def julia_name(x: dict) -> str:
    return f"{x['content_sha256']}__{x['flux']}__{x['eq_type']}__{x['system']}__{x['form'] or 'orientation'}"


def run_julia_side(rows, only=None):
    jl = JG.julia_bin()
    if not jl:
        raise SystemExit("no Julia")
    env = JG.julia_env_record(jl)
    if not env:
        raise SystemExit("StaticArrays not loadable in the J0 depot")
    ver = f"{env['julia_version']} StaticArrays {env['staticarrays_version']}"
    jdir = RUN / "julia"
    jdir.mkdir(parents=True, exist_ok=True)
    readers = load_reader_side()
    work = Path(tempfile.mkdtemp(prefix="j0b-pkg-"))
    pp = RUN / "packages.json"
    pkgs = {tuple(x["k"]): x for x in json.loads(pp.read_text())} if pp.exists() else {}
    todo = {}
    for s in rows:
        if (only and s["set"] not in only) or s["set"].startswith("r2"):
            continue
        k = (s["set"], s["id"], s["record"], s["stack"])
        if k not in pkgs:
            info = JG.prepare_package(s, work)
            x = {"k": list(k)} | {a: b for a, b in info.items() if a != "dir"}
            if info.get("files") is not None:
                x["content_sha256"] = JG.content_sha256(info["files"], info["wrapper_sha256"])
            if info["mat"] is None and info.get("system") in SYSTEMS:
                x["eq_type"] = eq_type_of(readers, s, info["system"])
                x["form"] = form_of(readers, s)
            pkgs[k] = x | {"_dir": info.get("dir")}
        x = pkgs[k]
        if x["mat"] is None and x.get("system") in SYSTEMS:
            name = julia_name(x)
            if not (jdir / f"{name}.json").exists() and name not in todo:
                if not x.get("_dir"):
                    x["_dir"] = JG.prepare_package(s, work)["dir"]
                todo[name] = x
    pp.write_text(json.dumps([{a: b for a, b in v.items() if a != "_dir"} for _, v in sorted(pkgs.items())],
                             separators=(",", ":")) + "\n")
    print("packages", len(pkgs), "julia runs to do", len(todo), flush=True)

    def one(item):
        name, x = item
        with tempfile.TemporaryDirectory(prefix="j0b-run-") as td:
            res = run_julia(jl, Path(x["_dir"]), x["system"], x["flux"], x["eq_type"], x["form"], Path(td))
        (jdir / f"{name}.json").write_text(json.dumps(JG.julia_result_record(ver, env, res), separators=(",", ":"))
                                           + "\n")
        print("julia", x["k"][0], x["k"][1], res["outcome"], res.get("error", "")[:80], flush=True)

    with cf.ThreadPoolExecutor(JG.MAX_JULIA) as ex:
        list(ex.map(one, sorted(todo.items())))


def load_julia_side() -> dict:
    pp = RUN / "packages.json"
    if not pp.exists():
        return {}
    out = {}
    for x in json.loads(pp.read_text()):
        j = env = None
        if x["mat"] is None and x.get("system") in SYSTEMS:
            p = RUN / "julia" / f"{julia_name(x)}.json"
            if p.exists():
                obj = json.loads(p.read_text())
                j, env = obj["julia"], dict(obj["env"]) | {"source": "recorded by the run (env)"}
        out[tuple(x["k"])] = {"package": x, "julia": j, "env": env}
    return out


def results(rows=None) -> list:
    """J0b on every scope row (JG.scope()) from the run files."""
    rows = rows if rows is not None else JG.scope()
    rd, jd = load_reader_side(), load_julia_side()
    out = []
    for s in rows:
        r = rd.get((s["stack"], s["set"], s["id"])) or {"error": "no reader row"}
        j = jd.get((s["set"], s["id"], s["record"], s["stack"]))
        if s["set"].startswith("r2"):
            mat, system, jr = "round 2: generated in memory by review_r2/r2_run.py; no bytes on record", None, None
        elif j is None:
            mat, system, jr = None, r.get("system"), None
        else:
            mat, system, jr = j["package"]["mat"], j["package"].get("system"), j.get("julia")
        g = gate(s["verdict"], system, r, jr, mat)
        env = j["env"] if j is not None and j.get("env") else JG.pinned_env(
            "not materialisable" if mat else ("no points" if system not in SYSTEMS else "no Julia result"))
        out.append(s | {"j0b": g, "system": system, "form": (r.get("exact_b") or {}).get("direction_kind"),
                        "verdict_now": r.get("verdict_now"), "method_loc": r.get("method_loc"),
                        "julia_outcome": None if jr is None else jr.get("outcome"), "julia_env": env})
    return out


def j0b_dir(pkg: Path, stack: str, verdict: str, reader_pkg: Path | None = None) -> dict:
    """J0b on a package directory with KEY.json (no record): the stack's reading of `reader_pkg` (default: the same
    package) against Julia on `pkg`. For tests and fixtures."""
    rrow = reader_sub(stack, "dir", [str(reader_pkg or pkg)])[0]
    key = json.loads((pkg / "KEY.json").read_text())["key"]
    jl = JG.julia_bin()
    jr = None
    if jl and key["system"] in SYSTEMS:
        eqt = (rrow.get("eq_type") or EQ_DEFAULT[key["system"]]).split("{")[0]
        with tempfile.TemporaryDirectory(prefix="j0b-dir-") as td:
            jr = run_julia(jl, pkg, key["system"], key["name"], eqt, rrow.get("direction_kind"), Path(td))
    return {"reader": rrow, "julia": jr, "gate": gate(verdict, key["system"], rrow, jr)}


# ================================================================================================ report

def _reason(v: str, reason: str | None) -> str:
    return "kept" if reason is None else reason


def compare(j0_rows: list, b_rows: list) -> dict:
    """Before (J0, out/j0/j0_results.json) / after (J0b) per set and stack, rows and distinct cases; changed rows."""
    assert len(j0_rows) == len(b_rows)
    table = collections.OrderedDict()
    changed = []
    for a, b in zip(j0_rows, b_rows):
        assert (a["set"], a["id"], a["stack"], a["group"]) == (b["set"], b["id"], b["stack"], b["group"])
        before = _reason(a["j0_verdict"], a["j0_reason"])
        after = _reason(b["j0b"]["verdict"], b["j0b"]["reason"])
        t = table.setdefault(f"{a['set']} / {a['stack']}", {"rows": 0, "cases": set(), "before": collections.Counter(),
                                                             "after": collections.Counter(),
                                                             "cases_kept_before": set(), "cases_kept_after": set()})
        t["rows"] += 1
        t["cases"].add(a["id"])
        t["before"][before] += 1
        t["after"][after] += 1
        if before == "kept":
            t["cases_kept_before"].add(a["id"])
        if after == "kept":
            t["cases_kept_after"].add(a["id"])
        if (before == "kept") != (after == "kept") or before != after:
            changed.append({"set": a["set"], "id": a["id"], "stack": a["stack"], "group": a["group"],
                            "verdict": a["verdict"], "system": b["system"], "form": b["form"], "j0": before,
                            "j0_detail": a["j0_detail"], "j0b": after, "j0b_detail": b["j0b"].get("reason_detail"),
                            "false_yes_before": a.get("false_yes_before"), "c3_truth": a.get("c3_truth"),
                            "record_julia_label": a.get("record_julia_label")})
    out = {}
    for k, t in table.items():
        out[k] = {"rows": t["rows"], "cases": len(t["cases"]),
                  "kept_before": t["before"]["kept"], "kept_after": t["after"]["kept"],
                  "cases_kept_before": len(t["cases_kept_before"]), "cases_kept_after": len(t["cases_kept_after"]),
                  "refused_before": dict(sorted((r, n) for r, n in t["before"].items() if r != "kept")),
                  "refused_after": dict(sorted((r, n) for r, n in t["after"].items() if r != "kept"))}
    return {"table": out, "changed": changed}


def _fmt(d: dict) -> str:
    return ", ".join(f"{k.replace('J0: ', '')} {v}" for k, v in d.items()) or "-"


def markdown(cmp: dict, b_rows: list, title: str, intro: list) -> str:
    L = [f"# {title}", ""] + intro + ["",
         "| set / stack | yes rows | cases | J0 kept rows (cases) | J0b kept rows (cases) | J0 refused by reason | "
         "J0b refused by reason |", "|---|---|---|---|---|---|---|"]
    tot = collections.Counter()
    for k, t in cmp["table"].items():
        L.append(f"| {k} | {t['rows']} | {t['cases']} | {t['kept_before']} ({t['cases_kept_before']}) | "
                 f"{t['kept_after']} ({t['cases_kept_after']}) | {_fmt(t['refused_before'])} | "
                 f"{_fmt(t['refused_after'])} |")
        for a in ("rows", "kept_before", "kept_after"):
            tot[a] += t[a]
    L += ["", f"All: {tot['rows']} yes rows; J0 keeps {tot['kept_before']}, J0b keeps {tot['kept_after']}.", ""]
    by = collections.Counter(r["j0b"]["reason"] for r in b_rows if r["j0b"]["j0"] == "refused")
    L.append("J0b reasons (first per refused row): " + ", ".join(f"{a}: {n}" for a, n in sorted(by.items())) + ".")
    th = collections.Counter(r["j0b"]["reason"].split(" ", 2)[-1] for r in b_rows
                             if (r["j0b"].get("reason") or "").startswith("J0: threw"))
    if th:
        L.append("Exception types (threw): " + ", ".join(f"{a} {n}" for a, n in sorted(th.items())) + ".")
    sy = collections.Counter((r["system"], r["form"], r["j0b"]["j0"]) for r in b_rows if r["system"] in SYSTEMS)
    L += ["", "Rows on a system J0b builds, by system, call form and outcome: "
          + "; ".join(f"{s} {f or '-'} {o}: {n}" for (s, f, o), n in sorted(sy.items(), key=str)) + "."]
    L += ["", f"## Rows whose J0b outcome differs from J0's ({len(cmp['changed'])})", "",
          "| set | id | stack | group | recorded | system | form | J0 | J0b | J0b detail | false yes by record |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for c in cmp["changed"]:
        L.append(f"| {c['set']} | {c['id']} | {c['stack']} | {c['group']} | {c['verdict']} | {c['system']} | "
                 f"{c['form']} | {c['j0']} | {c['j0b']} | {(c['j0b_detail'] or '').replace('|', '/')[:200]} | "
                 f"{c['false_yes_before']} |")
    return "\n".join(L) + "\n"


def _report_physical() -> str:
    import j0_report as RP  # noqa: PLC0415
    return RP.PHYSICAL


def write(b_rows: list, out: Path = OUT) -> dict:
    j0 = json.loads((JG.OUT / "j0_results.json").read_text())["rows"]
    cmp = compare(j0, b_rows)
    intro = ["J0b = J0 (`j0_gate.py`, unchanged) extended to euler2d, euler3d, swe1d, swe2d and advection, and to the "
             "normal-direction call form (`j0b_gate.py`, rule in its docstring and prereg entry). A precondition, "
             "NOT a proof: it runs the flux at 28 fixed points per system and at every orientation 1..d or at a fixed "
             "list of normals, and compares with the reader's exact reading there; behaviour off those points and "
             "normals, other gamma / gravity / advection-velocity values, and callee-level method choice are not "
             "checked.", "",
             "Before = J0 as recorded (`out/j0/j0_results.json`); after = J0b on the same rows (same scope, same "
             "record per row). Kept rows (distinct case ids in brackets). Round 2 (r2A / r2B / r2C) here is the old "
             "in-memory run (no bytes on record): not materialisable for both; the stored round 2 is reported apart.",
             "", "VERIFIED-UNDER (every count and row below; reporting rule, amendment 20261211T134848Z part 5): "
             + _report_physical()]
    text = markdown(cmp, b_rows, "J0b on every set J0 covers", intro)
    out.mkdir(parents=True, exist_ok=True)
    (out / "J0B_RESULTS.md").write_text(text)
    rows = [{k: v for k, v in r.items() if k not in ("verdicts",)} for r in b_rows]
    (out / "j0b_results.json").write_text(json.dumps({"summary": cmp["table"], "changed": cmp["changed"],
                                                      "rows": rows}, indent=0, default=str) + "\n")
    return cmp


# ================================================================================================ CLI

def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", choices=("run", "reader", "julia", "report"))
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--reader", nargs=3)
    a = ap.parse_args(argv)
    if a.reader:
        stack, set_, p = a.reader
        ids = json.loads(Path(p).read_text())
        import contextlib  # noqa: PLC0415
        import io  # noqa: PLC0415
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rows = reader_rows(stack, set_, ids)
        print(json.dumps(rows, default=str, separators=(",", ":")))
        return 0
    rows = JG.scope()
    if a.cmd in ("run", "reader"):
        run_reader_side(rows, a.only)
    if a.cmd in ("run", "julia"):
        run_julia_side(rows, a.only)
    if a.cmd in ("run", "report"):
        cmp = write(results(rows))
        print(json.dumps(cmp["table"], indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
