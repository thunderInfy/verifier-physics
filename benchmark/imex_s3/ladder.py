"""IMEX stage 3 (3b), prereg addendum (u): RUN the ladder L1-L4 from the committed plan, once, recorded as it falls.

    uv run python benchmark/imex_s3/ladder.py             # writes out/LADDER_run1.json and out/LADDER_run1.md
    uv run python benchmark/imex_s3/ladder.py --check     # rerun; compare with the committed files (timing ignored)
    uv run python benchmark/imex_s3/ladder.py --render    # rewrite LADDER_run1.md from the committed JSON

GOVERNING TEXT. benchmark/prereg/*-imex-s3-addendum-u.md; benchmark/imex_s3/out/LADDER_PLAN.json holds every choice
(benchmark/imex_s3/ladder_plan.py, committed before this file ran). This script reads the plan and never recomputes
a choice: it re-derives the tied system from the plan's view only to evaluate it, and checks that it is the system
the plan was computed on (sha256 of the canonical residual polynomials).

RUNGS, per laddered key, in order, each once, all recorded:
  L1  NOT RUN: conflict C1 of the plan (the stage 2 routine is not the float64 printed-box Krawczyk of (u)(1)/(2)).
  L2  plan status READY: the exact Krawczyk step of (u)(2) on the plan's square subsystem (kept conditions, free
      variables, fixed values): X = the printed half-ulp box of the free variables, mid = its centre (the printed
      values), Y = the float64 inverse of the exact midpoint Jacobian (plan reading A2: Python-float Gauss-Jordan with
      partial pivoting, entries rounded to float64 first, result converted exactly to Fractions), K(X) = mid -
      Y f(mid) + (I - Y J(X))(X - mid) with Fraction endpoints, J(X) the natural interval extension of the expanded
      derivative polynomials over X x {fixed} (rk_box._pevali, exact). Success iff K(X) is strictly inside X
      (componentwise, both ends). 1 step; no inflation, iteration, shrinking or other subset. Otherwise UNKNOWN with
      the plan's reason.
  L3  plan status READY: the same step on the plan's c-tied system at the plan's fixed point, then the post-check
      (each eliminated A_E[i][1] over X x {fixed} inside its own half-ulp box). Success = CONDITIONAL [c-tie]
      VERIFIED; any failure = UNKNOWN with (u)(3)'s reason; never REFUTED. Otherwise UNKNOWN with the plan's reason.
  L4  identify.decide_imex_b with tie="text" (stage 2's defaults: D, H_max, limits), then
      identify_recheck.recheck on the tied view.
LIMITS ((u)(5)). L2/L3: 600 s of wall time per key per rung for the exact arithmetic (exceeded = UNKNOWN 'time');
the wall time of every rung is recorded under "wall_seconds", outside every certificate and hash.

CERTIFICATES. Every L2/L3 Krawczyk evaluation (success or not) writes a certificate: the tied input (the view), the
tag [tie:text] and the tie classes, all conditions, kept/dependent with the identity coefficients, the variables,
fixed values, free variables, X, mid, Y, f(mid), K(X), "inside"; L3 adds the eliminations, the fixed-point record
and the post-check, and the tag CONDITIONAL [c-tie]. Each is re-checked by benchmark/imex_s3/ladder_recheck.py
(imports neither imex_box nor this file). A VERIFIED whose re-check fails is reported as UNKNOWN 'certificate
failed re-check: ...', never as VERIFIED. Certificate hash = sha256 of the canonical JSON (sort_keys, compact
separators, ensure_ascii=False), timing fields removed (TIMING_FIELDS; none is written inside a certificate).

THE RECORD. sha256 of INPUTS.json, RERUN_TIE.json, LADDER_PLAN.json, the addenda and every module and script used.
No commit id.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import time
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
S2 = ROOT / "benchmark" / "imex_s2"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "exploratory"))

from physverify import identify, identify_recheck, imex_box, literal_expr, rk_box  # noqa: E402
from physverify.schemes.checks import UNKNOWN, VERIFIED  # noqa: E402

import ladder_plan  # noqa: E402
import ladder_recheck  # noqa: E402

INPUTS = S2 / "out" / "INPUTS.json"
RERUN = HERE / "out" / "RERUN_TIE.json"
PLAN = HERE / "out" / "LADDER_PLAN.json"
OUT = HERE / "out"
RUN_JSON = OUT / "LADDER_run1.json"
RUN_MD = OUT / "LADDER_run1.md"
TIME_LIMIT = 600.0                      # (u)(5): s of wall time per key per rung for exact arithmetic
TIMING_FIELDS = ("elapsed", "seconds", "time", "wall_seconds")
CTIE_TAG = "CONDITIONAL [c-tie]"
SCRIPTS = ("ladder.py", "ladder_plan.py", "ladder_recheck.py")


class TimeUp(Exception):
    pass


def _rel(p: Path) -> str:
    return str(p.resolve().relative_to(ROOT))


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def clean(x):
    """JSON round trip, timing fields dropped at any depth."""
    x = json.loads(json.dumps(x, ensure_ascii=False, default=str))

    def walk(v):
        if isinstance(v, dict):
            return {k: walk(w) for k, w in v.items() if k not in TIMING_FIELDS}
        if isinstance(v, list):
            return [walk(w) for w in v]
        return v
    return walk(x)


def cert_sha(cert) -> str | None:
    if cert is None:
        return None
    return hashlib.sha256(json.dumps(clean(cert), sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False).encode("utf-8")).hexdigest()


# ---------------------------------------------------------------- the exact Krawczyk step of (u)(2)

def float_inverse(M: list[list[Fraction]]) -> list[list[Fraction]] | None:
    """Plan reading A2: each entry rounded to float64, Gauss-Jordan with partial pivoting in Python floats, the
    result converted exactly; None if a pivot is 0 or an entry is not finite."""
    n = len(M)
    a = [[float(v) for v in row] + [1.0 if i == j else 0.0 for j in range(n)] for i, row in enumerate(M)]
    for k in range(n):
        piv = max(range(k, n), key=lambda r: abs(a[r][k]))
        if a[piv][k] == 0.0:
            return None
        a[k], a[piv] = a[piv], a[k]
        d = a[k][k]
        a[k] = [v / d for v in a[k]]
        for r in range(n):
            if r != k and a[r][k] != 0.0:
                f = a[r][k]
                a[r] = [x - f * y for x, y in zip(a[r], a[k])]
    out = [row[n:] for row in a]
    if not all(math.isfinite(v) for row in out for v in row):
        return None
    return [[Fraction(v) for v in row] for row in out]


def krawczyk_exact(polys: list[dict], names: list[str], free: list[str], point: dict, half: dict,
                   deadline: float) -> dict:
    """One exact Krawczyk step. polys: rk_box polynomials over variable indices = positions in `names`; point: the
    full point {name: Fraction} (free variables at their box centre, every other at its fixed value); half: the
    half-widths of the free variables. Returns {"Y", "f_mid", "K", "X", "inside"} as exact strings, or
    {"failure": reason}. Raises TimeUp past the deadline."""
    idx = {nm: i for i, nm in enumerate(names)}
    F = [idx[nm] for nm in free]
    x = [point[nm] for nm in names]

    def tick():
        if time.monotonic() > deadline:
            raise TimeUp()
    J = []
    for P in polys:
        tick()
        J.append([rk_box._peval(rk_box._pderiv(P, i), x) for i in F])
    Y = float_inverse(J)
    if Y is None:
        return {"failure": "float64 midpoint Jacobian not invertible"}
    X = [(x[i] - half[names[i]], x[i] + half[names[i]]) for i in F]
    Xfull = [(v, v) for v in x]
    for i, iv in zip(F, X):
        Xfull[i] = iv
    f = []
    for P in polys:
        tick()
        f.append(rk_box._peval(P, x))
    JX = []
    for P in polys:
        row = []
        for i in F:
            tick()
            row.append(rk_box._pevali(rk_box._pderiv(P, i), Xfull))
        JX.append(row)
    m = len(F)
    K = []
    for a in range(m):
        tick()
        yf = sum(Y[a][r] * f[r] for r in range(m))
        acc = (x[F[a]] - yf, x[F[a]] - yf)
        for j in range(m):
            Maj = (Fraction(int(a == j)), Fraction(int(a == j)))
            for r in range(m):
                Maj = rk_box._iadd(Maj, rk_box._iscale(-Y[a][r], JX[r][j]))
            h = half[names[F[j]]]
            acc = rk_box._iadd(acc, rk_box._imul(Maj, (-h, h)))
        K.append(acc)
    inside = all(X[a][0] < K[a][0] and K[a][1] < X[a][1] for a in range(m))
    return {"Y": [[str(v) for v in row] for row in Y], "f_mid": [str(v) for v in f],
            "X": {names[i]: [str(lo), str(hi)] for i, (lo, hi) in zip(F, X)},
            "K": {names[i]: [str(lo), str(hi)] for i, (lo, hi) in zip(F, K)}, "inside": inside,
            "_X": X, "_Xfull": Xfull}


# ---------------------------------------------------------------- the rungs

def _system(pk: dict):
    prob = ladder_plan.problem(pk["view"], pk["p"])
    labels = [lab for lab, _g, _r in prob.conditions]
    polys = [g for _lab, g, _r in prob.conditions]
    if ladder_plan.system_sha(prob, polys) != pk["system_sha256"] or labels != pk["conditions"]:
        raise RuntimeError(f"{pk['key']}: the re-derived tied system is not the plan's")
    return prob, labels, polys


def _base_cert(pk: dict, rung: str, sel: dict) -> dict:
    return {"rung": rung, "kind": "imex_ladder_exact_krawczyk", "key": pk["key"], "p": pk["p"],
            "input": pk["view"], "tie": pk["tie"], "conditions": pk["conditions"],
            "kept": sel["kept"], "dependent": [{"condition": d["condition"], "coefficients": d["coefficients"]}
                                               for d in sel["dependent"]],
            "variables": [v["name"] for v in pk["variables"]]}


def _finish(out: dict, cert: dict, success_verdict: str, fail_reason: str) -> dict:
    ok, why = ladder_recheck.recheck(cert)
    out["certificate"] = cert
    out["cert_sha256"] = cert_sha(cert)
    out["recheck"] = {"ok": ok, "why": why}
    if cert["verdict"] == VERIFIED and not ok:
        out.update(verdict=UNKNOWN, reason=f"certificate failed re-check: {why}")
    elif cert["verdict"] == VERIFIED:
        out.update(verdict=success_verdict, reason=None)
    else:
        out.update(verdict=UNKNOWN, reason=fail_reason)
    return out


def run_l2(pk: dict) -> dict:
    t0 = time.monotonic()
    u = pk["u2"]
    out = {"rung": "L2", "plan_status": u["status"]}
    if u["status"] != "READY":
        out.update(verdict=UNKNOWN, reason=u["reason"], certificate=None, cert_sha256=None, recheck=None,
                   krawczyk_evaluated=False, wall_seconds=time.monotonic() - t0)
        return out
    prob, labels, polys = _system(pk)
    kept = [polys[labels.index(lab)] for lab in u["kept"]]
    point = {nm: Fraction(v) for nm, v in u["fixed"].items()}
    point.update({nm: Fraction(v) for nm, v in u["mid"].items()})
    half = {nm: Fraction(next(x["half_width"] for x in pk["variables"] if x["name"] == nm)) for nm in u["free"]}
    try:
        kr = krawczyk_exact(kept, prob.names, u["free"], point, half, t0 + TIME_LIMIT)
    except TimeUp:
        out.update(verdict=UNKNOWN, reason="time", certificate=None, cert_sha256=None, recheck=None,
                   krawczyk_evaluated=True, wall_seconds=time.monotonic() - t0)
        return out
    out["krawczyk_evaluated"] = True
    if "failure" in kr:
        out.update(verdict=UNKNOWN, reason=kr["failure"], certificate=None, cert_sha256=None, recheck=None,
                   wall_seconds=time.monotonic() - t0)
        return out
    cert = _base_cert(pk, "L2", u)
    cert.update(free=u["free"], fixed=u["fixed"], mid=u["mid"], X=kr["X"], Y=kr["Y"], f_mid=kr["f_mid"],
                K=kr["K"], inside=kr["inside"], verdict=VERIFIED if kr["inside"] else UNKNOWN,
                meaning="(u)(4): a point of the printed box satisfies all tied order conditions up to p exactly "
                        "(unique root of the kept system in X with the fixed values; the dependent conditions are "
                        "residual identities); it does not mean the printed table has order p")
    _finish(out, cert, VERIFIED, "the Krawczyk image is not strictly inside X")
    out["wall_seconds"] = time.monotonic() - t0
    return out


def run_l3(pk: dict) -> dict:
    t0 = time.monotonic()
    t = pk["L3"]
    out = {"rung": "L3", "plan_status": t["status"], "tag": CTIE_TAG}
    if t["status"] != "READY":
        out.update(verdict=UNKNOWN, reason=t["reason"], certificate=None, cert_sha256=None, recheck=None,
                   krawczyk_evaluated=False, wall_seconds=time.monotonic() - t0)
        return out
    prob, labels, polys = _system(pk)
    idx = {nm: i for i, nm in enumerate(prob.names)}
    subst = {}
    for e in t["eliminations"]:
        if e.get("eliminated"):
            L = {}
            for mono, c in e["expression"].items():
                key = tuple(sorted(((idx[f.partition("^")[0]], int(f.partition("^")[2] or 1))
                                    for f in mono.split("*")), key=lambda q: q[0])) if mono != "1" else ()
                L[key] = Fraction(c)
            subst[idx[e["eliminated"]]] = L
    sp = []
    for P in polys:
        for v, L in subst.items():
            P = ladder_plan.substitute(P, v, L)
        sp.append(P)
    if ladder_plan.system_sha(prob, sp) != t["system_sha256"]:
        raise RuntimeError(f"{pk['key']}: the re-derived c-tied system is not the plan's")
    kept = [sp[labels.index(lab)] for lab in t["kept"]]
    point = {nm: Fraction(v) for nm, v in t["fixed"].items()}
    point.update({nm: Fraction(v) for nm, v in t["mid"].items()})
    for v in subst:
        point[prob.names[v]] = Fraction(0)          # absent from the substituted system; never read
    half = {nm: Fraction(next(x["half_width"] for x in pk["variables"] if x["name"] == nm)) for nm in t["free"]}
    try:
        kr = krawczyk_exact(kept, prob.names, t["free"], point, half, t0 + TIME_LIMIT)
        out["krawczyk_evaluated"] = True
        if "failure" in kr:
            out.update(verdict=UNKNOWN, reason=kr["failure"], certificate=None, cert_sha256=None, recheck=None,
                       wall_seconds=time.monotonic() - t0)
            return out
        post = {"enclosures": {}, "inside": {}}
        if kr["inside"]:
            for v, L in subst.items():
                if time.monotonic() > t0 + TIME_LIMIT:
                    raise TimeUp()
                enc = rk_box._pevali(L, kr["_Xfull"])
                lo, hi = prob.center[v] - prob.half[v], prob.center[v] + prob.half[v]
                post["enclosures"][prob.names[v]] = [str(enc[0]), str(enc[1])]
                post["inside"][prob.names[v]] = lo <= enc[0] and enc[1] <= hi
            post["passes"] = all(post["inside"].values())
        else:
            post = None
    except TimeUp:
        out.update(verdict=UNKNOWN, reason="time", certificate=None, cert_sha256=None, recheck=None,
                   krawczyk_evaluated=True, wall_seconds=time.monotonic() - t0)
        return out
    cert = _base_cert(pk, "L3", t)
    cert.update(assumption="T2: c_E = c_I (addendum (t)(3)); " + CTIE_TAG,
                eliminations=[e for e in t["eliminations"] if e.get("eliminated")],
                fixed_point_rows=t["rows"], free=t["free"], fixed=t["fixed"], mid=t["mid"], X=kr["X"], Y=kr["Y"],
                f_mid=kr["f_mid"], K=kr["K"], inside=kr["inside"], post_check=post,
                verdict=VERIFIED if kr["inside"] and post and post["passes"] else UNKNOWN)
    reason = ("the Krawczyk image is not strictly inside X" if not kr["inside"] else
              "c-tie leaves the box (post-check)")
    _finish(out, cert, f"{CTIE_TAG} VERIFIED", reason)
    out["wall_seconds"] = time.monotonic() - t0
    return out


def run_l4(pk: dict, lit: dict) -> dict:
    t0 = time.monotonic()
    un = pk["tie"]["unnamed"]
    v = identify.decide_imex_b(lit["literals"], lit["A_E"], lit["b_E"], lit["A_I"], lit["b_I"], pk["p"],
                               tie="text", unnamed=un)
    rc = identify_recheck.recheck(pk["view"], v)
    cert = v.get("certificate")
    assumed = (cert or {}).get("assumed")
    return {"rung": "L4", "verdict": v["verdict"], "reason": v.get("reason"), "text": v.get("text"),
            "n_variables": (cert or {}).get("n_variables"),
            "unidentified": len((cert or {}).get("unidentified") or []),
            "identified": None if assumed is None else len(assumed),
            "identified_names": [x["variable"] for x in assumed or []],
            "certificate": clean(cert), "cert_sha256": cert_sha(cert),
            "recheck": {"status": rc["status"], "reason": rc["reason"]},
            "tagged": (v.get("text") or "").endswith(literal_expr.TIE_TAG),
            "wall_seconds": time.monotonic() - t0}


def run_key(pk: dict, lit: dict) -> dict:
    rungs = {"L1": {"rung": "L1", "verdict": "NOT RUN", "reason": pk["L1"]["reason"], "certificate": None,
                    "cert_sha256": None, "recheck": None, "wall_seconds": 0.0}}
    rungs["L2"] = run_l2(pk)
    rungs["L3"] = run_l3(pk)
    rungs["L4"] = run_l4(pk, lit)
    return {"key": pk["key"], "scheme": pk["scheme"], "p": pk["p"], "rungs": rungs}


# ---------------------------------------------------------------- grading (t)(5) and (u)(7), mechanical

GRADE_RULE = ("A prediction with several parts is a HIT iff every part holds, a MISS iff some gradable part fails, "
              "and NOT GRADABLE iff no gradable part fails but some part is about a rung that was not run. Both "
              "keys of a duplicated scheme must agree; if they do not, the item is NOT GRADABLE.")


def _same(keys, f):
    vals = [f(k) for k in keys]
    return vals[0] if all(v == vals[0] for v in vals) else "DISAGREE"


def grades(keys: list[dict], plan: dict) -> list[dict]:
    dbm = [k for k in keys if k["scheme"] == "DBM453"]
    ars = [k for k in keys if k["scheme"] == "ARS343"]
    pdbm = [k for k in plan["keys"] if k["scheme"] == "DBM453"]
    out = []
    # (5a)
    out.append({"item": "(5a)", "prediction": "DBM453 under (1), reading (a), float64 interval Krawczyk on a maximal "
                                              "independent subset of the tied conditions (10 of them): UNKNOWN",
                "p": 0.8, "outcome": "L1 " + _same(dbm, lambda k: k["rungs"]["L1"]["verdict"]) + " (conflict C1)",
                "grade": "NOT GRADABLE"})
    # (5b)
    v = _same(dbm, lambda k: k["rungs"]["L2"]["verdict"])
    out.append({"item": "(5b)", "prediction": "Same, with exact rational interval arithmetic and any variable subset: "
                                              "VERIFIED as 'a point of the box lies on the tied solution set'",
                "p": 0.35, "outcome": f"L2 {v} (the run used the (u)(2) subset only, as (u)(5) fixes)",
                "grade": "NOT GRADABLE" if v == "DISAGREE" else ("HIT" if v == VERIFIED else "MISS")})
    # (5c)
    v = _same(dbm, lambda k: k["rungs"]["L3"]["verdict"])
    r = _same(dbm, lambda k: k["rungs"]["L3"]["reason"])
    dep7 = _same(pdbm, lambda k: [d["identity"] for d in k["L3"].get("dependent", [])])
    out.append({"item": "(5c)", "prediction": "DBM453 under (1) plus T2, syzygy route ((i) dependent conditions "
                                              "residual identities, (ii) fixed point committed before Krawczyk, "
                                              "(iii) Krawczyk on 5 conditions in 5 variables): CONDITIONAL [c-tie] "
                                              "VERIFIED",
                "p": 0.6, "outcome": f"L3 {v}" + (f" ({r})" if r else "") + "; (i) every dependent condition a residual "
                                     f"identity: {all(dep7) if dep7 != 'DISAGREE' else dep7}",
                "grade": "NOT GRADABLE" if v == "DISAGREE" else ("HIT" if v == f"{CTIE_TAG} VERIFIED" else "MISS")})
    # (5d)
    n_id = _same(dbm, lambda k: k["rungs"]["L4"]["identified"])
    out.append({"item": "(5d)", "prediction": "DBM453 under (1), reading (b): 0 of the tied literal variables "
                                              "identified", "p": 0.7,
                "outcome": f"L4: {n_id} identified of " + str(_same(dbm, lambda k: k["rungs"]["L4"]["n_variables"])),
                "grade": "NOT GRADABLE" if n_id in ("DISAGREE", None) else ("HIT" if n_id == 0 else "MISS")})
    # (5e)
    l2v = _same(ars, lambda k: k["rungs"]["L2"]["verdict"])
    l2r = _same(ars, lambda k: k["rungs"]["L2"]["reason"])
    pars = [k for k in plan["keys"] if k["scheme"] == "ARS343"]
    all_id = _same(pars, lambda k: not k["u2"]["non_identity"])
    l4v = _same(ars, lambda k: k["rungs"]["L4"]["verdict"])
    a42 = _same(ars, lambda k: "a42" in k["rungs"]["L4"]["identified_names"])
    parts = {
        "L1 UNKNOWN": "NOT GRADABLE (L1 NOT RUN, conflict C1)",
        "L2 UNKNOWN": "holds" if l2v == UNKNOWN else "fails",
        "L2 reason 'overdetermined, dependences not identities'":
            "fails (every dependence is a residual identity)" if all_id is True else "holds",
        "L4 a42 not identified": "holds" if a42 is False else "fails",
        "L4 UNKNOWN": "holds" if l4v == UNKNOWN else "fails"}
    g = "MISS" if any(x.startswith("fails") for x in parts.values()) else (
        "NOT GRADABLE" if any(x.startswith("NOT") for x in parts.values()) else "HIT")
    out.append({"item": "(5e)", "prediction": "ARS343 (#16, #53) under (1): L1 and L2 UNKNOWN ('overdetermined, "
                                              "dependences not identities'), p = 0.9. L4: a42 not identified, so "
                                              "UNKNOWN, p = 0.8.", "p": "0.9 (L1/L2); 0.8 (L4)",
                "outcome": f"L1 NOT RUN; L2 {l2v} ({l2r}); L4 {l4v}, a42 identified: {a42}", "parts": parts,
                "grade": g})
    if any(x == "DISAGREE" for x in (l2v, l4v, a42)):
        out[-1]["grade"] = "NOT GRADABLE"
    return out


def not_graded(keys: list[dict], plan: dict) -> list[dict]:
    dbm = [k for k in keys if k["scheme"] == "DBM453"]
    pdbm = [k for k in plan["keys"] if k["scheme"] == "DBM453"]
    pre = _same(pdbm, lambda k: k["L3"].get("pre_check", {}).get("passes"))
    return [
        {"expectation": "L1 DBM453 UNKNOWN (near-singular minor)",
         "outcome": "L1 " + _same(dbm, lambda k: k["rungs"]["L1"]["verdict"]) + " (conflict C1)"},
        {"expectation": "L3 the step most likely to decide",
         "outcome": "DBM453 L3 " + str(_same(dbm, lambda k: k["rungs"]["L3"]["verdict"])) + ", reason: "
                    + str(_same(dbm, lambda k: k["rungs"]["L3"]["reason"]))},
        {"expectation": "the closed-form fixed point in (3) passes the pre-check (exploratory row-sum test)",
         "outcome": "the closed form is not defined for DBM453 (row 2 has a nonzero gap and no non-pivot private "
                    f"variable); the pre-check on the partial fixed point (row 2 unmoved, diagnostic only): {pre}"},
        {"expectation": "feasibility does not imply Krawczyk success", "outcome": "no L3 Krawczyk step was run"},
    ]


# ---------------------------------------------------------------- build / render

def build() -> dict:
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    inputs = {k["key"]: k for k in json.loads(INPUTS.read_text(encoding="utf-8"))["keys"]}
    keys = []
    for pk in plan["keys"]:
        rec = run_key(pk, inputs[pk["key"]]["literal"])
        keys.append(json.loads(json.dumps(rec, ensure_ascii=False, default=str)))
        print(f"{pk['key']:34} {pk['scheme']:7} " + " ".join(f"{r}:{v['verdict']}" for r, v in rec["rungs"].items()),
              flush=True)
    dup = {}
    for k in keys:
        dup.setdefault(k["scheme"], []).append(k)
    dups = []
    for sch, ks in dup.items():
        if len(ks) > 1:
            per = {r: [(k["rungs"][r]["verdict"], k["rungs"][r]["reason"]) for k in ks] for r in ks[0]["rungs"]}
            cert = {r: [k["rungs"][r]["cert_sha256"] for k in ks] for r in ks[0]["rungs"]}
            dups.append({"scheme": sch, "keys": [k["key"] for k in ks],
                         "verdicts_agree": all(len(set(v)) == 1 for v in per.values()),
                         "cert_hashes_per_rung": cert,
                         "note": "L2/L3 certificates carry the key name, so their hashes differ between duplicates "
                                 "even when every other field agrees; L4 certificates do not"})
    pt, pu = ladder_plan.prereg("t"), ladder_plan.prereg("u")
    return {"what": "IMEX stage 3 ladder, run 1 (prereg addendum (u)), from the committed plan",
            "record": {"inputs": {_rel(p): _sha(p) for p in (INPUTS, RERUN, PLAN, pt, pu)},
                       "modules_sha256": {m: _sha(ROOT / "physverify" / m) for m in ladder_plan.MODULES},
                       "scripts_sha256": {s: _sha(HERE / s) for s in SCRIPTS}},
            "time_limit_seconds": TIME_LIMIT, "timing_fields_removed": list(TIMING_FIELDS),
            "keys": keys, "duplicates": dups, "grade_rule": GRADE_RULE,
            "grades": grades(keys, plan), "not_graded": not_graded(keys, plan)}


def _h(x):
    return "-" if not x else x[:12]


def render(run: dict) -> str:
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    pk = {k["key"]: k for k in plan["keys"]}
    L = ["# IMEX stage 3 ladder, run 1 (prereg addendum (u))", "",
         "Generated by `benchmark/imex_s3/ladder.py` from the committed plan `LADDER_PLAN.json` (`ladder_plan.py`); "
         "the data is `LADDER_run1.json`. Each rung ran once per key, in the order L1, L2, L3, L4, all recorded. "
         "Wall times are recorded but are not part of any certificate or hash.", "",
         "## Inputs", ""]
    L += [f"- `{p}` sha256 `{h}`" for p, h in run["record"]["inputs"].items()]
    L += [f"- `physverify/{m}` sha256 `{h}`" for m, h in run["record"]["modules_sha256"].items()]
    L += [f"- `benchmark/imex_s3/{s}` sha256 `{h}`" for s, h in run["record"]["scripts_sha256"].items()]
    L += ["", "## L1", "", "NOT RUN on every key: conflict C1 of the plan (the stage 2 Krawczyk routine is "
          "exact-rational on a 1e-12 sub-box around a Newton point, not the float64 outward-rounded printed-box "
          "Krawczyk that (u)(1)/(2) describe). Reported, not resolved.", "",
          "## Per key and rung", "",
          "Certificate hashes are the first 12 hex digits (full ones in the JSON): sha256 of canonical JSON (sort_keys, "
          "compact separators, ensure_ascii=False), timing fields removed: " + ", ".join(run["timing_fields_removed"])
          + ". Re-check: ladder_recheck.py for L2/L3 (also run on Krawczyk attempts that failed), identify_recheck.py "
          "for L4.", "",
          "| key | scheme | rung | n | m | m' | kept / dependent | identities | free variables | verdict | reason | "
          "cert sha256 | re-check | wall s |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k in run["keys"]:
        p = pk[k["key"]]
        u, t = p["u2"], p["L3"]
        for r, v in k["rungs"].items():
            if r in ("L1", "L2"):
                n, m, mp = u["n"], u["m"], u["m_prime"]
                kd = f"{u['kept_count']} / {u['dependent_count']}"
                ids = "all" if not u["non_identity"] else "not: " + ", ".join(u["non_identity"])
                fr = ", ".join(u["free"] or []) or "-"
            elif r == "L3":
                n, m = len(t.get("variables", [])), u["m"]
                mp = t.get("m_prime", "-")
                kd = f"{t.get('kept_count', '-')} / {t.get('dependent_count', '-')}"
                ids = "all" if not t.get("non_identity") else "not: " + ", ".join(t["non_identity"])
                fr = ", ".join(t.get("free") or []) or "-"
            else:
                n, m, mp, kd, ids, fr = v.get("n_variables"), "-", "-", "-", "-", "-"
            rc = v.get("recheck")
            rcs = "-" if rc is None else (rc.get("status") or ("ok" if rc.get("ok") else f"FAILED: {rc.get('why')}"))
            L.append(f"| {k['key']} | {k['scheme']} | {r} | {n} | {m} | {mp} | {kd} | {ids} | {fr} | {v['verdict']} | "
                     f"{v.get('reason') or '-'} | {_h(v.get('cert_sha256'))} | {rcs} | "
                     f"{round(v.get('wall_seconds') or 0.0, 2)} |")
    L += ["", "L4 detail (reading (b)): identified = tied literal variables identified of n.", ""]
    for k in run["keys"]:
        v = k["rungs"]["L4"]
        L.append(f"- {k['key']} ({k['scheme']}): {v['verdict']}; identified {v['identified']} of {v['n_variables']}"
                 f"{' (' + ', '.join(v['identified_names']) + ')' if v['identified_names'] else ''}; tag "
                 f"[tie:text]: {v['tagged']}")
    L += ["", "Krawczyk detail (L2/L3 where a step was evaluated):", ""]
    for k in run["keys"]:
        for r in ("L2", "L3"):
            c = k["rungs"][r].get("certificate")
            if not c:
                continue
            L.append(f"- {k['key']} ({k['scheme']}) {r}: inside {c['inside']}")
            for nm in c["free"]:
                x, kk = c["X"][nm], c["K"][nm]
                L.append(f"  - {nm}: X = [{float(Fraction(x[0])):.17g}, {float(Fraction(x[1])):.17g}], K = "
                         f"[{float(Fraction(kk[0])):.17g}, {float(Fraction(kk[1])):.17g}] (floats are renderings; "
                         "exact in the JSON)")
    L += ["", "## Duplicated keys", ""]
    for d in run["duplicates"]:
        L.append(f"- {d['scheme']} {' / '.join(d['keys'])}: verdicts and reasons agree on every rung: "
                 f"{d['verdicts_agree']}. {d['note']}.")
    L += ["", "## Grade table (prereg addendum (t)(5a)-(5e), as written; no calibration claim, (t)(6))", "",
          run["grade_rule"], "",
          "| item | prediction (CEO) | p | outcome | grade |", "|---|---|---|---|---|"]
    for g in run["grades"]:
        out = g["outcome"]
        if "parts" in g:
            out += "; parts: " + "; ".join(f"{a}: {b}" for a, b in g["parts"].items())
        L.append(f"| {g['item']} | {g['prediction']} | {g['p']} | {out} | {g['grade']} |")
    L += ["", "(5b) says 'any variable subset'; the run used the (u)(2) subset only ((u)(5): no retries with other "
          "subsets), and (5b) is graded as written on that one subset.", "",
          "## (u)(7) expectations (the CTO's; not graded)", "",
          "| expectation | outcome |", "|---|---|"]
    L += [f"| {x['expectation']} | {x['outcome']} |" for x in run["not_graded"]]
    return "\n".join(L) + "\n"


def write(run: dict) -> None:
    RUN_JSON.write_text(json.dumps(run, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    RUN_MD.write_text(render(run), encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--render", action="store_true")
    a = ap.parse_args(argv)
    if a.render:
        RUN_MD.write_text(render(json.loads(RUN_JSON.read_text(encoding="utf-8"))), encoding="utf-8")
        return 0
    if not a.check and RUN_JSON.exists():
        print(f"{RUN_JSON} exists: run 1 is written once (use --check to compare a rerun)")
        return 1
    run = build()
    if a.check:
        old = json.loads(RUN_JSON.read_text(encoding="utf-8"))
        bad = [k for k in ("keys", "duplicates", "grades", "not_graded") if clean(old[k]) != clean(run[k])]
        print("DIFFERENT: " + ", ".join(bad) if bad else "same")
        return 1 if bad else 0
    write(run)
    print(RUN_JSON)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
