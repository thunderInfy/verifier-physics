"""v5 S2: v4's claim, unchanged, on the real values the IR translator produces (translate.py).

The claim (v4 ec_check, M2): per direction (each orientation 1..d, or the symbolic normal n1..nd), (i) consistency:
the flux at (u_L, u_L) minus the physical flux, every component; (ii) Tadmor: sum_k (v_R - v_L)_k F_k - (psi(u_R) -
psi(u_L)). Inputs are v4's: conserved values built from the primitive atoms rho_S, w<i>_S, p_S (Euler) or u_S
(Burgers), gamma = G + 1 symbolic (the equations constructor's IR is run on it), entropy variables and potential
from ec_check. Zero test: the numerator of the exact rational function is the zero polynomial (ec_poly), with
log atoms independent (as in v4).

Per path (a branch the prover cannot decide gives two paths, each with its real predicate): the path is PROVED when
every residual is zero and every denominator it divides by (in the cone of its outputs and conditions) is shown
nonzero on the path: syntactically positive (v4's rule), or a product / quotient / log whose zero set lies in the
zero set of a polynomial P such that the path's conditions give a value g with g != 0 and P divides g's numerator
(so P = 0 would give g = 0). The proof of the key holds when the translation succeeded, no path throws, every path
is proved and the prover met none of its limits (ln / sqrt of a non-monomial, a log argument not shown positive).

The proved statement is about the IR read as exact real arithmetic (Float64 literals as their exact binary values,
every operation exact, branch conditions as real predicates). Whether Float64 execution follows it is the J0
differential's job (verdict.py), not this module's.
"""
from __future__ import annotations

import contextlib
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import translate as T  # noqa: E402

import ec_check as C  # noqa: E402  (v4/reader is on the path via translate)
import ec_interval as I  # noqa: E402
import ec_poly as EP  # noqa: E402
from ec_poly import RF, content_split, divexact, is_const, is_positive_atom, poly_is_syntactically_positive  # noqa: E402
from ec_reader import SYSTEMS  # noqa: E402

STEP_BUDGET = 200_000      # polynomial steps per key, all directions and checks (the 13 Trixi keys use <= 57k)
LOWER = {"lt_float": "<", "le_float": "<=", "eq_float": "==", "ne_float": "!="}


# ------------------------------------------------------------------------------------------------ inputs (v4's)
def state(A, kind: str, d: int, side: str) -> dict:
    if kind == "euler":
        return {"rho": A.atom(f"rho_{side}"), "w": [A.atom(f"w{i}_{side}") for i in range(1, d + 1)],
                "p": A.atom(f"p_{side}")}
    return {"u": A.atom(f"u_{side}")}


def conserved(A, kind: str, st: dict) -> list:
    if kind == "euler":
        rho, w, p = st["rho"], st["w"], st["p"]
        ke = A.const(0)
        for wi in w:
            ke = A.add(ke, A.mul(wi, wi))
        E = A.add(A.div(p, A.atom("G"), "input"), A.mul(A.const(Fraction(1, 2)), A.mul(rho, ke)))
        return [rho] + [A.mul(rho, wi) for wi in w] + [E]
    return [st["u"]]


# ------------------------------------------------------------------------------------------------ obligations
def kids(n: list) -> list:
    if n[0] in ("add", "sub", "mul", "div"):
        return [n[1], n[2]]
    if n[0] in ("neg", "ln", "sqrt", "pow"):
        return [n[1]]
    return []


def denominators(ctx: T.Ctx, roots: list) -> list:
    """Trace nodes divided by, in the cone of `roots` (node ids), in id order."""
    nodes, seen, out, todo = ctx.A.t.nodes, set(), set(), list(roots)
    while todo:
        i = todo.pop()
        if i in seen:
            continue
        seen.add(i)
        n = nodes[i]
        if n[0] == "div":
            out.add(n[2])
        todo += kids(n)
    return sorted(out)


def cond_nonzero_values(conds: list) -> list:
    """(g, why) for every value g the path's conditions keep away from zero."""
    out = []
    for op, a, b, truth, *_ in conds:
        ca, cb = a.rf.const_value(), b.rf.const_value()
        if op == "lt_float" and not truth and cb is not None and cb > 0:
            out.append((a, f"not (g < {cb}) with {cb} > 0"))
        elif op == "le_float" and not truth and cb is not None and cb >= 0:
            out.append((a, f"not (g <= {cb}) with {cb} >= 0"))
        elif op == "lt_float" and truth and ca is not None and ca >= 0:
            out.append((b, f"{ca} < g with {ca} >= 0"))
        elif op == "le_float" and truth and ca is not None and ca > 0:
            out.append((b, f"{ca} <= g with {ca} > 0"))
        elif (op, truth) in (("ne_float", True), ("eq_float", False)) and (ca == 0 or cb == 0):
            out.append((b if ca == 0 else a, "g != 0"))
    return out


def poly_nonzero(P: dict, conds: list):
    """Why the polynomial P is nonzero on the path, or None."""
    if not P:
        return None
    lc, mono, q = content_split(P)
    if not all(is_positive_atom(a) for a, _ in mono):
        return None
    if is_const(q):
        return "a nonzero constant times a positive monomial"
    for g, why in cond_nonzero_values(conds):
        if not all(poly_is_syntactically_positive(dict(k)) for k in g.rf.den):
            continue
        if divexact(g.rf.num, q) is not None:
            return f"P divides the numerator of g, and {why}"
    return None


def nonzero(ctx: T.Ctx, node: int, conds: list, depth=0):
    """Why trace node `node` is nonzero on the path, or None."""
    A = ctx.A
    n = A.t.nodes[node]
    if n[0] == "atom":
        return "positive atom" if is_positive_atom(n[1]) else None
    if n[0] == "const":
        return "nonzero constant" if Fraction(n[1]) != 0 else None
    y = ctx.sc.get(node)
    if y is None or depth > 50:
        return None
    if y.rf.is_zero():
        return None
    if A.positive(y):
        return "syntactically positive"
    if n[0] == "neg":
        return nonzero(ctx, n[1], conds, depth + 1)
    if n[0] == "mul":
        a, b = nonzero(ctx, n[1], conds, depth + 1), nonzero(ctx, n[2], conds, depth + 1)
        return f"product: ({a}) and ({b})" if a and b else None
    if n[0] == "div":
        a = nonzero(ctx, n[1], conds, depth + 1)
        return f"quotient, numerator: {a}" if a else None
    if n[0] == "ln" and n[1] in ctx.sc:
        q = ctx.sc[n[1]]
        w = poly_nonzero((q.rf - RF.const(1)).num, conds)
        return f"log of q with q != 1: {w}" if w else None
    return poly_nonzero(y.rf.num, conds)


# ------------------------------------------------------------------------------------------------ the claim
def fmt_cond(c) -> dict:
    """A path's branch literal: the real comparison a op b, its truth on the path, and where the IR makes it (loc:
    the comparison's and the GotoIfNot's statements, the method, the comparison as the IR writes it)."""
    op, a, b, truth = c[:4]
    return {"op": LOWER[op], "ir_op": op, "a": a.node, "b": b.node, "truth": truth,
            "loc": c[4] if len(c) > 4 else None}


def judge_path(ctx: T.Ctx, check: str, outs: list, conds: list, f: list, vL, vR, dpsi) -> dict:
    A = ctx.A
    if len(outs) != len(f):
        raise T.Refuse("result", f"the flux has {len(outs)} components, the system {len(f)}", "ROOT")
    if check == "consistency":
        res = [A.sub(a, b) for a, b in zip(outs, f)]
    else:
        acc = None
        for a, b, Fk in zip(vL, vR, outs):
            t = A.mul(A.sub(b, a), Fk)
            acc = t if acc is None else A.add(acc, t)
        res = [A.sub(acc, dpsi)]
    for r in res:
        T.keep(ctx, r)
    roots = [x.node for x in outs] + [c[1].node for c in conds] + [c[2].node for c in conds]
    obl = []
    for dn in denominators(ctx, roots):
        why = nonzero(ctx, dn, conds)
        obl.append({"node": dn, "nonzero": why})
    zero = [r.rf.is_zero() for r in res]
    return {"check": check, "conds": [fmt_cond(c) for c in conds], "outputs": [x.node for x in outs],
            "residual_nodes": [r.node for r in res], "residuals_zero": zero,
            "obligations_open": [o["node"] for o in obl if not o["nonzero"]],
            "obligations": len(obl), "obligation_reasons": sorted({o["nonzero"] for o in obl if o["nonzero"]}),
            "proved": all(zero) and all(o["nonzero"] for o in obl)}


@contextlib.contextmanager
def step_budget(n: int, used: list):
    """v4's polynomial arithmetic calls ec_poly.tick() once per elementary step; here it counts them and raises
    ec_poly.Deadline after n. A count, not a clock: the same key gives the same outcome on any machine."""
    orig = EP.tick

    def tick():
        used[0] += 1
        if used[0] > n:
            raise EP.Deadline()
    EP.tick = tick
    try:
        yield
    finally:
        EP.tick = orig


def prove_key(exp: dict, base_log_113: bool = True, keep_ctx: bool = False, budget: int = STEP_BUDGET) -> dict:
    """Translate one exported key and check v4's claim on every path, within `budget` polynomial steps. Pure."""
    used = [0]
    with step_budget(budget, used):
        try:
            out = _prove_key(exp, base_log_113, keep_ctx)
        except EP.Deadline:
            job = exp["job"]
            out = {"key": job["id"], "set": job["set"], "system": job["system"], "direction": job["direction"],
                   "julia": exp["julia"], "ir_sha256": exp["ir_sha256"], "export_sha256": exp["export_sha256"],
                   "preferences": exp.get("preferences"), "options": {"base_log_113": base_log_113},
                   "readings": [], "throws": [], "refusal": None, "limits": [f"step budget {budget} exhausted"],
                   "pruned_guards": [], "used": {}, "status": "prover budget", "paths": 0, "paths_proved": 0,
                   "proof_holds": False}
    out["steps"] = min(used[0], budget)
    return out


def _prove_key(exp: dict, base_log_113: bool, keep_ctx: bool) -> dict:
    job = exp["job"]
    kind, d = SYSTEMS[job["system"]]
    ctx = T.new_ctx(exp["ir"], base_log_113)
    A = ctx.A
    out = {"key": job["id"], "set": job["set"], "system": job["system"], "direction": job["direction"],
           "julia": exp["julia"], "ir_sha256": exp["ir_sha256"], "export_sha256": exp["export_sha256"],
           "preferences": exp.get("preferences"), "options": {"base_log_113": base_log_113},
           "readings": [], "throws": [], "refusal": None}
    try:
        eqv = T.equations_value(ctx, exp)
        dirs = list(range(1, d + 1)) if job["direction"] == "orientation" else ["n"]
        for dr in dirs:
            nvec = ([A.atom(f"n{i}") for i in range(1, d + 1)] if dr == "n"
                    else [A.const(1 if i == dr else 0) for i in range(1, d + 1)])
            darg = nvec if dr == "n" else dr
            stL, stR = state(A, kind, d, "L"), state(A, kind, d, "R")
            uL, uR = conserved(A, kind, stL), conserved(A, kind, stR)
            for x in uL + uR + nvec:
                T.keep(ctx, x)
            f = C.physical_flux(A, kind, stL, nvec)
            vL, vR = C.entropy_vars(A, kind, stL), C.entropy_vars(A, kind, stR)
            dpsi = A.sub(C.potential(A, kind, stR, nvec), C.potential(A, kind, stL, nvec))
            for check, (a, b) in (("consistency", (uL, uL)), ("tadmor", (uL, uR))):
                paths = []
                for o in T.translate_call(ctx, exp, a, b, darg, eqv):
                    if o[0] == "throw":
                        out["throws"].append({"direction": dr, "check": check, "why": o[1],
                                              "conds": [fmt_cond(c) for c in o[2]]})
                        continue
                    p = judge_path(ctx, check, o[1], o[2], f, vL, vR, dpsi)
                    p["direction"] = dr
                    paths.append(p)
                out["readings"].append({"direction": dr, "check": check, "paths": paths})
    except T.Refuse as e:
        out["refusal"] = {"cat": e.cat, "detail": e.detail, "where": e.where}
    out["limits"] = sorted(set(ctx.limits))
    out["pruned_guards"] = sorted(set(ctx.pruned))
    out["method_targets"] = dict(sorted(ctx.targets.items()))
    out["used"] = dict(sorted(ctx.stats.items()))
    out["status"] = ("refused" if out["refusal"] else "throw path" if out["throws"] else "translated")
    paths = [p for r in out["readings"] for p in r["paths"]]
    out["paths"] = len(paths)
    out["paths_proved"] = sum(p["proved"] for p in paths)
    out["proof_holds"] = (out["status"] == "translated" and bool(paths) and all(p["proved"] for p in paths)
                          and not out["limits"])
    if keep_ctx:
        out["_ctx"] = ctx
    return out


# ------------------------------------------------------------------------------------------------ witness (S3 plumbing)
def iv_truth(op: str, a, b):
    """True / False when the interval comparison is certain, else None."""
    if a is None or b is None:
        return None
    if op == "<":
        return True if a.hi < b.lo else (False if a.lo >= b.hi else None)
    if op == "<=":
        return True if a.hi <= b.lo else (False if a.lo > b.hi else None)
    if op == "==":
        return False if (a.hi < b.lo or b.hi < a.lo) else (True if a.is_point() and b.is_point() and a.lo == b.lo
                                                           else None)
    t = iv_truth("==", a, b)
    return None if t is None else not t


def search_witness(res: dict, ctx: T.Ctx, limit_points: int | None = None):
    """A candidate point (v4's N5 points, both gammas) where some path that is not proved has a residual whose
    interval excludes 0 AND every condition of that path certainly holds. None if none is found. The point is a
    candidate for REFUTED only: Julia has to evaluate it and confirm (verdict.py)."""
    kind, d = SYSTEMS[res["system"]]
    nodes = ctx.A.t.nodes
    todo = [p for r in res["readings"] for p in r["paths"] if not all(p["residuals_zero"])]
    if not todo:
        return None
    cands = C.all_candidates(kind, d, res["direction"] == "normal")
    for k, (pas, i, gamma, pt) in enumerate(cands):
        if limit_points is not None and k >= limit_points:
            break
        for p in todo:
            want = [c["a"] for c in p["conds"]] + [c["b"] for c in p["conds"]] + p["residual_nodes"]
            vals = I.eval_trace(nodes, pt, want)
            nc = len(p["conds"])
            ok = all(iv_truth(c["op"], vals[j], vals[nc + j]) == c["truth"] for j, c in enumerate(p["conds"]))
            if not ok:
                continue
            for r, v in zip(p["residual_nodes"], vals[2 * nc:]):
                if v is not None and not v.contains_zero():
                    return {"pass": pas, "index": i, "gamma": str(gamma), "direction": p["direction"],
                            "check": p["check"], "point": {a: str(x) for a, x in sorted(pt.items())},
                            "enclosure": [str(v.lo), str(v.hi)]}
    return None
