"""v5 S2c command line (prereg 20261212T141956Z): a proved bound |r| <= B on the log-mean series paths, and the
verdict VERIFIED-WITH-BOUND. Dev sets only; nothing here is a result.

    uv run python benchmark/ec_s4/v5/s2c.py trixi   # 13 Trixi keys + the BigFloat sanity check -> dev113/s2c_trixi.json
    uv run python benchmark/ec_s4/v5/s2c.py toys    # bound outcomes on the dev toys (no differential) -> dev113/s2c_dev.json
    uv run python benchmark/ec_s4/v5/s2c.py report  # dev113/S2C.md from the two JSON files

The Float64 differential is S2b's committed record (dev113/s2b_trixi.json, point set T on Julia 1.13.4), read, not
rerun. The sanity check (part 7) runs Julia 1.13.4 with real Trixi once for all keys: the flux in BigFloat (1024
bits) and in Float64 at the sample states and the near pairs of point set T. Resumable: per-key results are cached
in /tmp/ec_s4_v5_s2c_cache (delete it to start over).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import differential as D  # noqa: E402
import export_ir as E  # noqa: E402
import export_lines as EL  # noqa: E402
import hyp as H  # noqa: E402
import prove as P  # noqa: E402
import s2 as S2  # noqa: E402
import s2b as S2B  # noqa: E402
import series_bound as SB  # noqa: E402
import translate as T  # noqa: E402
import verdict as V  # noqa: E402

from ec_reader import SYSTEMS  # noqa: E402

TRIXI_JSON = E.DEV113 / "s2c_trixi.json"
DEV_JSON = E.DEV113 / "s2c_dev.json"
REPORT_MD = E.DEV113 / "S2C.md"
CACHE = Path("/tmp/ec_s4_v5_s2c_cache")
BIG_PREC = 1024
SAMPLE_U = (Fraction(1, 10 ** 5), Fraction(1, 10 ** 8), Fraction(1, 10 ** 12))
SAMPLE_W = (0.1, -0.2, 0.3)
NEAR_PAIRS = (("A", "A2"), ("A2", "A"), ("B", "B2"), ("B2", "B"))
ILLUSTRATION = "illustration of a proved formula, not evidence"
SANITY = "sanity check, not evidence"


# ------------------------------------------------------------------------------------------------ points
def sample_rho_r(u: Fraction) -> float:
    """rho_R (a Float64) with ((rho_R - 1)/(rho_R + 1))^2 close to u; the exact U is recomputed from it."""
    s = math.sqrt(float(u))
    return (1 + s) / (1 - s)


def sample_points(d: int) -> list[dict]:
    """Part 5: rho_L = p_L = p_R = 1, rho_R from U, velocities SAMPLE_W[:d] both sides (conserved values in Float64
    as differential.conserved)."""
    out = []
    w = list(SAMPLE_W[:d])
    for u in SAMPLE_U:
        rr = sample_rho_r(u)
        out.append({"name": f"U~{float(u):.0e}", "uL": _cons(1.0, w, 1.0), "uR": _cons(rr, w, 1.0)})
    return out


def _cons(rho: float, w: list, p: float) -> list[float]:
    ke = 0.0
    for x in w:
        ke = ke + x * x
    return [rho] + [rho * x for x in w] + [p / (D.GAMMA - 1) + rho * ke / 2]


def near_points(d: int) -> list[dict]:
    return [{"name": f"{a},{b}", "uL": D.conserved(a, d, "euler"), "uR": D.conserved(b, d, "euler")}
            for a, b in NEAR_PAIRS]


def directions(job: dict, d: int) -> list:
    return list(range(1, d + 1)) if job["direction"] == "orientation" else [tuple(n) for n in D.NORMALS[d]]


def reading_dir(dr):
    return dr if isinstance(dr, int) else "n"


def exact_point(d: int, uL, uR, dr) -> dict:
    return D.atoms("euler", d, uL, uR, None if isinstance(dr, int) else dr)


# ------------------------------------------------------------------------------------------------ exact residual
def residual_exact(d: int, pt: dict, F: list, dr, dps: int = 360):
    """r = sum_k (v_R - v_L)_k F_k - (psi_R - psi_L), the claim's entropy variables and potential (ec_check), at the
    exact point pt, with F given exactly (Fractions); mpmath at dps digits (logs)."""
    import mpmath as mp  # noqa: PLC0415
    with mp.workdps(dps):                    # mpmath's global precision is restored afterwards
        return _residual_exact(mp, d, pt, F, dr)


def _residual_exact(mp, d: int, pt: dict, F: list, dr):
    def q(x):
        x = Fraction(x)
        return mp.mpf(x.numerator) / x.denominator
    G = q(pt["G"])
    gam = G + 1
    n = [q(1 if i == dr else 0) for i in range(1, d + 1)] if isinstance(dr, int) else [q(x) for x in dr]

    def vpsi(S):
        rho, p = q(pt[f"rho_{S}"]), q(pt[f"p_{S}"])
        w = [q(pt[f"w{i}_{S}"]) for i in range(1, d + 1)]
        s = mp.log(p) - gam * mp.log(rho)
        ke = sum(x * x for x in w)
        v = [(gam - s) / G - rho * ke / (2 * p)] + [rho * x / p for x in w] + [-rho / p]
        return v, rho * sum(a * b for a, b in zip(w, n))
    vL, pL = vpsi("L")
    vR, pR = vpsi("R")
    return sum((b - a) * q(f) for a, b, f in zip(vL, vR, F)) - (pR - pL)


# ------------------------------------------------------------------------------------------------ Julia (sanity)
SANITY_DRIVER = r"""
using StaticArrays
setprecision(BigFloat, PREC)
const INP, OUT = ARGS[1], ARGS[2]
fx(s) = reinterpret(Float64, parse(UInt64, s, base = 16))
hx(x::Float64) = string(reinterpret(UInt64, x), base = 16)
rat(x::BigFloat) = (r = Rational{BigInt}(x); string(numerator(r)) * "/" * string(denominator(r)))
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
push!(res, "version\t" * string(VERSION) * "\t" * string(pkgversion(Trixi)) * "\t" * string(precision(BigFloat)))
x0, y0 = BigFloat(1), BigFloat(1) + BigFloat(2)^-20
lm = Base.invokelatest(getglobal(Trixi, :ln_mean), x0, y0)
ilm = Base.invokelatest(getglobal(Trixi, :inv_ln_mean), x0, y0)
push!(res, "lncheck\t" * rat(lm) * "\t" * rat(ilm))
for ln in eachline(INP)
    isempty(ln) && continue
    tag, name, ds, dir, ul, ur = split(ln, "|")
    d = parse(Int, ds)
    r = try
        f = getglobal(Trixi, Symbol(name))
        ctor = getglobal(Trixi, Symbol("CompressibleEulerEquations$(d)D"))
        eqb = Base.invokelatest(ctor, BigFloat(1.4))
        eqf = Base.invokelatest(ctor, 1.4)
        uL = [fx(h) for h in split(ul)]
        uR = [fx(h) for h in split(ur)]
        N = length(uL)
        if startswith(dir, "o:")
            drb = drf = parse(Int, dir[3:end])
        else
            nv = [fx(h) for h in split(dir[3:end])]
            drb, drf = SVector{d,BigFloat}(BigFloat.(nv)...), SVector{d,Float64}(nv...)
        end
        ob = Base.invokelatest(f, SVector{N,BigFloat}(BigFloat.(uL)...), SVector{N,BigFloat}(BigFloat.(uR)...), drb, eqb)
        of = Base.invokelatest(f, SVector{N,Float64}(uL...), SVector{N,Float64}(uR...), drf, eqf)
        "ok\t" * join([rat(x) for x in ob], " ") * "\t" * join([hx(x) for x in of], " ")
    catch e
        "threw\t" * errtext(e) * "\t"
    end
    push!(res, tag * "\t" * r)
end
open(io -> print(io, join(res, "\n")), OUT, "w")
"""


def _h(x: float) -> str:
    return D._h(x)


def sanity_plan(exps: list) -> tuple[list[str], dict]:
    lines, plan = [], {}
    for exp in exps:
        job = exp["job"]
        kind, d = SYSTEMS[job["system"]]
        if kind != "euler":
            continue
        for dr in directions(job, d):
            for pt in sample_points(d) + near_points(d):
                tag = f"{job['id']}#{len(plan)}"
                plan[tag] = (job["id"], d, dr, pt)
                drs = f"o:{dr}" if isinstance(dr, int) else "n:" + " ".join(_h(x) for x in dr)
                lines.append("|".join([tag, job["name"], str(d), drs, " ".join(_h(x) for x in pt["uL"]),
                                       " ".join(_h(x) for x in pt["uR"])]))
    return lines, plan


def run_sanity_julia(exps: list, cache: Path) -> dict:
    out = cache / "sanity_julia.txt"
    lines, plan = sanity_plan(exps)
    if not out.exists():
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            env = E.RVS.env113(tmp / "env113")
            (tmp / "driver.jl").write_text(SANITY_DRIVER.replace("PREC", str(BIG_PREC)))
            (tmp / "in.txt").write_text("\n".join(lines) + "\n")
            cp = subprocess.run([str(E.RVS.JULIA113), "--startup-file=no", str(tmp / "driver.jl"),
                                 str(tmp / "in.txt"), str(tmp / "out.txt")], env=env, capture_output=True, text=True,
                                timeout=D.TIMEOUT)
            if not (tmp / "out.txt").exists():
                raise SystemExit(f"sanity driver ended without a result (exit {cp.returncode}): {cp.stderr[-500:]}")
            out.write_text((tmp / "out.txt").read_text())
    got = {}
    for ln in out.read_text().splitlines():
        parts = ln.split("\t")
        got[parts[0]] = parts[1:]
    return {"plan": plan, "got": got}


def ln_check(got: dict) -> dict:
    """Part 7: Trixi's BigFloat ln_mean / inv_ln_mean on (1, 1 + 2^-20) against (x+y)/Q(U) and Q(U)/(x+y) with the
    IR's Float64 coefficients, exactly (relative difference; BigFloat rounding at 1024 bits is ~1e-308)."""
    lm, ilm = (Fraction(s) for s in got["lncheck"])
    x, y = Fraction(1), 1 + Fraction(1, 2 ** 20)
    U = ((y - x) / (y + x)) ** 2
    q = [Fraction(2), Fraction(2 / 3), Fraction(2 / 5), Fraction(2 / 7)]
    Q = sum(c * U ** k for k, c in enumerate(q))
    want_lm, want_ilm = (x + y) / Q, Q / (x + y)
    qr = [Fraction(2, 2 * k + 1) for k in range(4)]
    Qr = sum(c * U ** k for k, c in enumerate(qr))
    return {"ln_mean_rel_diff_float64_coeffs": float(abs(lm - want_lm) / want_lm),
            "inv_ln_mean_rel_diff_float64_coeffs": float(abs(ilm - want_ilm) / want_ilm),
            "ln_mean_rel_diff_rational_coeffs": float(abs(lm - (x + y) / Qr) / want_lm),
            "constants_are_the_float64_values": bool(abs(lm - want_lm) / want_lm < Fraction(1, 10 ** 290)
                                                     and abs(ilm - want_ilm) / want_ilm < Fraction(1, 10 ** 290))}


# ------------------------------------------------------------------------------------------------ one key
def find_path(ctx, kb: dict, dr, pt: dict):
    """(record, 'series' | 'proved') of the Tadmor path whose region holds exactly at pt."""
    for rec in kb["paths"]:
        if rec["check"] != "tadmor" or rec["direction"] != reading_dir(dr):
            continue
        ok = True
        for c in rec["conds_raw"]:
            a, b = H.eval_rf(ctx.sc[c["a"]].rf, pt), H.eval_rf(ctx.sc[c["b"]].rf, pt)
            if a is None or b is None or H.holds(c["op"], a, b) != c["truth"]:
                ok = False
                break
        if ok:
            return rec
    return None


def path_json(ctx, rec: dict, proof: dict, lines) -> dict:
    out = {k: rec[k] for k in ("direction", "check", "path", "status")} | {
        "region": " and ".join(c["text"] for c in rec["conds"])}
    if rec["status"] != "proved":
        out["reason"] = rec["reason"]
        return out
    b = rec["bound"]
    terms = []
    for t in b["terms"]:
        lm = b["means"][t["j"]]
        loc = lm["literal"]["loc"]
        site = H.site_text(H.call_site(loc, proof.get("method_targets", {}), lines)) if loc else None
        terms.append({"j": t["j"], "K": t["K"], "U": H.rf_text(ctx.sc[lm["U"]].rf),
                      "x": H.rf_text(ctx.sc[lm["x"]].rf), "y": H.rf_text(ctx.sc[lm["y"]].rf),
                      "V": T.exact_decimal(lm["V"]), "q": [T.exact_decimal(q) for q in lm["q"]],
                      "q_hex": [float(q).hex() for q in lm["q"]], "coef_diff": [str(c) for c in t["coef_diff"]],
                      "s_K": str(SB.s_k(t["K"])), "g": H.rf_text(t["g"]), "g_den_reasons": t["den_reasons"],
                      "site": site, "crossover": _cross(t, lm)})
    out["terms"] = terms
    out["text"] = SB.path_text(ctx, rec)
    return out


def _cross(t: dict, lm: dict):
    c = SB.crossover(t["K"], t["coef_diff"], lm["V"])
    return None if c is None else {"lo": str(c[0]), "hi": str(c[1]), "lo_float": float(c[0]), "hi_float": float(c[1])}


def one_key(exp: dict, diff: dict, lines, sanity: dict | None) -> dict:
    job = exp["job"]
    kind, d = SYSTEMS[job["system"]]
    res, v2b = S2B.judge(exp, diff, lines=lines)
    kb = SB.key_bounds(res) if (res["status"] == "translated" and not res["limits"] and not res["proof_holds"]) else None
    v = V.verdict_s2c(res, v2b, kb, diff)
    ctx = res["_ctx"]
    row = {"key": job["id"], "system": job["system"], "s2b_verdict": v2b["verdict"], "verdict": S2B._clean(v),
           "paths": [path_json(ctx, r, res, lines) for r in (kb or {"paths": []})["paths"]]}
    if kb is None or kind != "euler":
        return row
    samples, checks = [], []
    for dr in directions(job, d):
        for sp in sample_points(d):
            pt = exact_point(d, sp["uL"], sp["uR"], dr)
            rec = find_path(ctx, kb, dr, pt)
            U0 = ((pt["rho_R"] - pt["rho_L"]) / (pt["rho_R"] + pt["rho_L"])) ** 2
            e = SB.evaluate(ctx, rec, pt) if rec and rec["status"] == "proved" else None
            samples.append({"direction": str(dr), "state": sp["name"], "U_rho": float(U0), "path": rec and rec["path"],
                            "B": e and e["B"], "B_trunc": e and e["B_trunc"], "B_coef": e and e["B_coef"]})
    if sanity is not None:
        for tag, (kid, dd, dr, sp) in sanity["plan"].items():
            if kid != job["id"]:
                continue
            g = sanity["got"].get(tag, ["threw", "no output", ""])
            pt = exact_point(d, sp["uL"], sp["uR"], dr)
            rec = find_path(ctx, kb, dr, pt)
            item = {"direction": str(dr), "state": sp["name"], "path": rec and rec["path"]}
            if g[0] != "ok":
                item["julia"] = "threw: " + g[1]
                checks.append(item)
                continue
            Fb = [Fraction(s) for s in g[1].split()]
            Ff = [Fraction(D._f(h)) for h in g[2].split()]
            rb = residual_exact(d, pt, Fb, dr)
            rf = residual_exact(d, pt, Ff, dr)
            item |= {"r_bigfloat": float(abs(rb)), "r_float64": float(abs(rf))}
            if rec is None:
                item["note"] = "point on a proved path (r = 0 in reals); no bound to check"
            else:
                e = SB.evaluate(ctx, rec, pt)
                item |= {"B": e["B"], "B_trunc": e["B_trunc"], "B_coef": e["B_coef"],
                         "bigfloat_below_B": bool(abs(rb) <= e["B_hi"]),
                         "float64_below_B": bool(abs(rf) <= e["B_hi"])}
            checks.append(item)
    row["samples"] = samples
    row["sanity"] = checks
    return row


# ------------------------------------------------------------------------------------------------ commands
def _s2b_diffs() -> tuple[dict, str]:
    raw = S2B.TRIXI_JSON.read_bytes()
    rows = json.loads(raw)["rows"]
    return ({r["key"]: {"outcome": "ran", "error": None, "points": r["differential_points"], "bound": V.DIFF_BOUND,
                        "point_set": "T"} for r in rows}, hashlib.sha256(raw).hexdigest())


def cmd_trixi(cache: Path) -> int:
    cache.mkdir(parents=True, exist_ok=True)
    paths = S2.exports("trixi")
    exps = [(p, T.load_export(p)) for p in paths]
    diffs, dsha = _s2b_diffs()
    sanity = run_sanity_julia([e for _, e in exps], cache)
    rows = []
    for p, exp in exps:
        kid = exp["job"]["id"]
        f = cache / (kid.replace(":", "_") + ".json")
        if f.exists():
            rows.append(json.loads(f.read_text()))
            continue
        row = one_key(exp, diffs[kid], EL.load_lines(p), sanity)
        f.write_text(json.dumps(row, sort_keys=True, default=str))
        rows.append(row)
        print(f"{kid}: {row['s2b_verdict']} -> {row['verdict']['verdict']}", flush=True)
    head = sanity["got"].get("version", [])
    TRIXI_JSON.write_text(json.dumps({
        "what": "v5 S2c on the 13 in-stage Trixi keys (dev; not a result). Generated by benchmark/ec_s4/v5/s2c.py "
                "trixi; do not edit by hand.",
        "differential": f"S2b's committed record dev113/s2b_trixi.json, sha256 {dsha} (point set T, not rerun)",
        "sanity_versions": {"julia": head[0] if head else None, "trixi": head[1] if len(head) > 1 else None,
                            "bigfloat_precision": head[2] if len(head) > 2 else None},
        "ln_check": ln_check(sanity["got"]), "vwb_sentence": SB.VWB_SENTENCE, "rows": rows},
        indent=1, sort_keys=True, default=str) + "\n")
    print(f"wrote {TRIXI_JSON.relative_to(E.IRI.ROOT)}")
    return 0


def cmd_toys(cache: Path) -> int:
    cache.mkdir(parents=True, exist_ok=True)
    inv = {(r["set"], r["id"]): r for r in json.loads((E.DEV113 / "inventory113.json").read_text())["rows"]}
    labels = S2.julia_labels()
    rows = []
    for (s, tid), ir in sorted(inv.items()):
        p = E.IR113 / s / f"{s}__{tid.replace('/', '_').replace(':', '_')}.json.gz"
        if ir["walk"] != "ok" or not p.exists():
            continue
        f = cache / f"toy__{s}__{tid.replace('/', '_').replace(':', '_')}.json"
        if f.exists():
            rows.append(json.loads(f.read_text()))
            continue
        res = P.prove_key(T.load_export(p), keep_ctx=True)
        if res["status"] != "translated" or res["limits"] or res["proof_holds"]:
            continue
        kb = SB.key_bounds(res)
        row = {"set": s, "id": tid, "julia_label_110": labels.get((s, tid)), "paths_proved": res["paths_proved"],
               "failing": len(kb["paths"]), "bounded": sum(r["status"] == "proved" for r in kb["paths"]),
               "reasons": sorted({r["reason"] for r in kb["paths"] if r["status"] != "proved"})}
        row["outcome"] = ("bound on every failing path" if row["bounded"] == row["failing"] else
                          "bound on some failing paths" if row["bounded"] else "bound on none")
        f.write_text(json.dumps(row, sort_keys=True))
        rows.append(row)
        print(f"{s}/{tid}: {row['outcome']} ({row['julia_label_110']})", flush=True)
    DEV_JSON.write_text(json.dumps({"what": "v5 S2c series-bound outcomes on the dev toys with a failing path (dev; not "
                                            "a result; no differential). Generated by benchmark/ec_s4/v5/s2c.py "
                                            "toys; do not edit by hand.", "rows": rows},
                                   indent=1, sort_keys=True) + "\n")
    print(f"wrote {DEV_JSON.relative_to(E.IRI.ROOT)}")
    return 0


def cmd_report() -> int:
    import s2c_report as R  # noqa: PLC0415
    REPORT_MD.write_text(R.render(json.loads(TRIXI_JSON.read_text()), json.loads(DEV_JSON.read_text())))
    print(f"wrote {REPORT_MD.relative_to(E.IRI.ROOT)}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("trixi", "toys", "report"))
    ap.add_argument("--cache", type=Path, default=CACHE)
    a = ap.parse_args(argv)
    if a.cmd == "report":
        return cmd_report()
    return cmd_trixi(a.cache) if a.cmd == "trixi" else cmd_toys(a.cache)


if __name__ == "__main__":
    sys.exit(main())
