"""The round-3 recogniser (benchmark/ARTIFACT_PREREG.md s13.3): a step map -> RK-FORM, AFFINE-BUT-INCONSISTENT,
REJECTED (class + raise site) or UNKNOWN.

PAIRS. The map is probed at three (t, h) pairs, h = 2^-m (m = 3, 4, 5), t dyadic: (1/2, 1/8), (3/4, 1/16), (5/8, 1/32),
passed as forms.ExactNum (a Fraction whose arithmetic with floats stays exact, so t + c*h is exact for any double c)
or, where the map is declared to need floats, as floats (exact for these dyadic values). Each pair is one strict
probe run (probe.py). An entry is inexact when an inexact float touched it (forms.py), for c through the time
argument.

REJECTED, from a raise (forms.py gives op, class and site). A branch on an Opaque (BRANCH_ON_OPAQUE) is named here,
from what the map does after the branch, by two continuation passes at the pair that raised (every branch on an
Opaque answered True, then False; at most BUDGET f calls each); the calls after the first answered branch are 'post'
calls and the times of the calls before it the 'pre' times:
* implicit solve: the Opaque came from y-free forms (a difference of states) and some post call is at a pre time
  with a state argument that uses a k_j produced at that same time (or is opaque): an iteration;
* adaptive step control: the Opaque came from y-free forms and some post call is at a time that is not a pre time
  (or an opaque time): the step was redone or resized;
* data-dependent branch: otherwise.
The site of a rejection is the raise site; for a nonlinear value that reached f or the output it is the site of its
first nonlinear op (the raise point is kept as stop_site).
Without a raise: if the three runs differ in the number of f calls or in the support of any call's state argument or
of the output (path instability): REJECTED data-dependent branch (no raise site). If any coefficient divided by h
(a_ij = [k_j in stage i]/h, b_j = [k_j in the output]/h) or any y-coefficient differs between pairs: REJECTED
h-dependent coefficients (no raise site). Array states: every component must use only its own y_i and k_j,i with the
same coefficients in every component, else REJECTED other ('not componentwise').
An exception of the map that is not a probe raise (it cannot run on forms): UNKNOWN with its text.

READ. A_ij, b_j from the forms; c from the time arguments: tau_i = alpha_i t + c_i h is solved from pairs 1 and 2 and
checked at pair 3 (two pairs only determine a line). c is passed to rk_round2 only if every alpha_i = 1 and the check
holds; else c is 'not observed' and the reason is kept.

CONTRACT (declared per map, an input): 'state' (the map returns y_next: output y-coefficient 1) or 'increment' (it
returns y_next - y: output y-coefficient 0). Every stage argument is a state (y-coefficient 1). A y-coefficient
against the contract, or a stage using a k_j not yet produced: AFFINE-BUT-INCONSISTENT (a CANDIDATE, not a
rejection); A, b, c and the y-coefficients are still reported. Where an inexact float touched a y-coefficient
(1/3 + 2/3 as doubles sum to 1 - 2^-54) a note says whether every y-coefficient is within ulp(1)/2 of its target; the
verdict does not change (s13.3: 'not exactly 1').

TABLE KIND. Every entry is a physverify.rk_round2 Entry of kind COMPUTED; radius 0 where no inexact float touched it
(forms.py: a float whose repr is not exactly the double), else ulp/2 of the entry (rk_round2's default for one
correctly rounded operation; the code may have done more, the report says so). rk_round2.verdicts (pinned,
imported) gives the autonomous and non-autonomous verdicts for p = 1..4. They hold for the executed path at the probed
inputs only.
"""

from __future__ import annotations

import math
from fractions import Fraction

import numpy as np

from .forms import ADAPTIVE, BRANCH, BRANCH_ON_OPAQUE, IMPLICIT, OTHER
from .probe import OPAQUE, probe_once

PAIRS = ((Fraction(1, 2), Fraction(1, 8)), (Fraction(3, 4), Fraction(1, 16)), (Fraction(5, 8), Fraction(1, 32)))
BUDGET = 40
ORDERS = range(1, 5)
RK_FORM = "RK-FORM"
ABI = "AFFINE-BUT-INCONSISTENT"
REJECTED = "REJECTED"
UNKNOWN = "UNKNOWN"
H_DEPENDENT = "h-dependent coefficients"


def _norm(arr):
    """One component-free form ({'y' or ('k', j): Fraction}, inexact set) from an object array of LinearForms, or the
    string 'not componentwise'."""
    got = None
    for idx in np.ndindex(*arr.shape):
        e = arr[idx]
        d, ix = {}, set()
        for b, v in e.coef.items():
            if b == "y":
                key = "y"
            elif b[0] == "y":
                if tuple(b[1:]) != idx:
                    return "not componentwise"
                key = "y"
            else:
                if tuple(b[2:]) != idx:
                    return "not componentwise"
                key = ("k", b[1])
            d[key] = v
            if b in e.inexact:
                ix.add(key)
        if got is None:
            got = (d, ix)
        elif got[0] != d:
            return "not componentwise"
        else:
            got[1].update(ix)
    return got if got is not None else ({}, set())


def _support(f):
    return tuple(sorted(f[0], key=str))


def _time_float(t, as_float):
    return float(t) if as_float else t


def _name_branch(step, pair, shape, glue, as_float):
    """The class of a branch on an Opaque, from two continuation passes (module docstring)."""
    t, h = pair
    evidence = []
    for ans in (True, False):
        r = probe_once(step, _time_float(t, as_float), _time_float(h, as_float), shape, "continue", ans, glue,
                       BUDGET)
        run = r["run"]
        if not run.opaque_branches:
            evidence.append({"answer": ans, "post_calls": 0, "note": "no branch on an opaque value in this pass"})
            continue
        first = run.opaque_branches[0]
        times = [c[1] for c in run.calls]
        pre = set(times[:first])
        post = run.calls[first:]
        it = ad = False
        for state, tau, _ in post:
            if tau == OPAQUE or tau not in pre:
                ad = True
                continue
            if isinstance(state, str):
                it = True
                continue
            forms = _norm(state)
            if isinstance(forms, str):
                continue
            if any(k != "y" and times[k[1] - 1] == tau for k in forms[0]):
                it = True
        evidence.append({"answer": ans, "post_calls": len(post), "iteration": it, "new_time": ad,
                         "budget_hit": r["budget"]})
    it = any(e.get("iteration") for e in evidence)
    ad = any(e.get("new_time") for e in evidence)
    return it, ad, evidence


def _reject(cls, op, site, **kw):
    return {"verdict": REJECTED, "class": cls, "op": op, "site": site, **kw}


def _entry(RR, v, inexact):
    if not inexact:
        return RR.Entry(v, RR.COMPUTED, Fraction(0))
    return RR.Entry(v, RR.COMPUTED, Fraction(math.ulp(float(v))) / 2 if v else Fraction(math.ulp(0.0)) / 2)


def _profile(ver) -> dict:
    out = {"table_kind": ver["table_kind"], "orders": {}}
    for p, v in ver["orders"].items():
        out["orders"][p] = {"autonomous": v["autonomous"]["label"], "nonautonomous": v["nonautonomous"]["label"]}
    if ver.get("stage_times"):
        out["stage_times"] = [r["label"] for r in ver["stage_times"]]
    if ver.get("nonautonomous_order"):
        n = ver["nonautonomous_order"]
        out["nonautonomous_exact_order"] = n["exact_order"]
        out["nonautonomous_within_bound_order"] = n["within_bound_order"]
    return out


def fs(x):
    return None if x is None else str(x)


def recognise(step, contract="state", shape=None, glue=(), as_float=False, verdicts=True) -> dict:
    """The verdict for one map (module docstring). step(t, y, h, f) -> y_next or the increment."""
    if contract not in ("state", "increment"):
        raise ValueError("contract is 'state' or 'increment'")
    reads = []
    for pi, (t, h) in enumerate(PAIRS):
        r = probe_once(step, _time_float(t, as_float), _time_float(h, as_float), shape, glue=glue)
        if r["raise"] is not None:
            e = r["raise"]
            d = e.as_dict()
            if e.cls == BRANCH_ON_OPAQUE:
                it, ad, ev = _name_branch(step, (t, h), shape, glue, as_float)
                cls = IMPLICIT if (e.ydiff and it) else ADAPTIVE if (e.ydiff and ad) else BRANCH
                return _reject(cls, e.op, e.site, origin=e.origin, pair=pi, continuation=ev, used_float=r["run"].used_float)
            site = e.origin["site"] if e.origin else e.site
            return _reject(e.cls, e.op, site, stop_site=e.site, origin=e.origin, detail=e.detail, pair=pi,
                           used_float=r["run"].used_float)
        if r["error"] is not None:
            return {"verdict": UNKNOWN, "error": r["error"], "pair": pi}
        run = r["run"]
        stages = [_norm(c[0]) for c in run.calls]
        out = _norm(r["out"])
        if any(isinstance(x, str) for x in stages + [out]):
            return _reject(OTHER, "a component uses another component's y or k", None, detail="not componentwise",
                           pair=pi)
        reads.append({"t": t, "h": h, "stages": stages, "times": [c[1] for c in run.calls], "time_exact": [c[2] for c in run.calls], "out": out,
                      "used_float": run.used_float})
    shapes = [(len(r["stages"]), [_support(s) for s in r["stages"]], _support(r["out"])) for r in reads]
    if any(s != shapes[0] for s in shapes[1:]):
        return _reject(BRANCH, "path instability: the trace differs between (t, h) pairs", None,
                       traces=[{"calls": s[0], "supports": [list(map(str, x)) for x in s[1]]} for s in shapes])
    s = shapes[0][0]

    def scaled(r):
        rows = [{k: (v if k == "y" else v / r["h"]) for k, v in st[0].items()} for st in r["stages"]]
        return rows, {k: (v if k == "y" else v / r["h"]) for k, v in r["out"][0].items()}
    sc = [scaled(r) for r in reads]
    if any(x != sc[0] for x in sc[1:]):
        return _reject(H_DEPENDENT, "a coefficient divided by h differs between (t, h) pairs", None,
                       per_pair=[{"stages": [{str(k): str(v) for k, v in row.items()} for row in x[0]],
                                  "out": {str(k): str(v) for k, v in x[1].items()}} for x in sc])
    rows, outd = sc[0]
    inexact_rows = [set().union(*(r["stages"][i][1] for r in reads)) for i in range(s)]
    inexact_out = set().union(*(r["out"][1] for r in reads))
    used_float = any(r["used_float"] for r in reads)
    c_inexact = [not all(r["time_exact"][i] for r in reads) for i in range(s)]
    # c: tau_i = alpha_i t + c_i h from pairs 1-2, checked at pair 3
    c, alpha, c_note = [], [], None
    (t1, h1), (t2, h2), (t3, h3) = [(r["t"], r["h"]) for r in reads]
    det = t1 * h2 - t2 * h1
    for i in range(s):
        tau = [r["times"][i] for r in reads]
        a = (tau[0] * h2 - tau[1] * h1) / det
        ci = (t1 * tau[1] - t2 * tau[0]) / det
        if a * t3 + ci * h3 != tau[2]:
            c_note = f"stage {i + 1}: time argument not alpha t + c h across the three pairs"
        alpha.append(a)
        c.append(ci)
    if c_note is None and any(a != 1 for a in alpha):
        c_note = f"time argument does not follow t (alpha = {[str(a) for a in alpha]})"
    gamma = [row.get("y", Fraction(0)) for row in rows]
    gamma_out = outd.get("y", Fraction(0))
    A = [[row.get(("k", j + 1), Fraction(0)) for j in range(s)] for row in rows]
    b = [outd.get(("k", j + 1), Fraction(0)) for j in range(s)]
    problems = []
    for i, g in enumerate(gamma):
        if g != 1:
            problems.append(f"stage {i + 1}: y-coefficient {g}, not 1")
    want = 1 if contract == "state" else 0
    if gamma_out != want:
        problems.append(f"output: y-coefficient {gamma_out}, not {want} (contract '{contract}')")
    for i in range(s):
        for j in range(i, s):
            if A[i][j] != 0:
                problems.append(f"stage {i + 1} uses k_{j + 1}, not yet produced")
    y_inexact = any("y" in x for x in inexact_rows) or "y" in inexact_out
    half_ulp_1 = Fraction(math.ulp(1.0)) / 2
    within = [abs(g - 1) <= half_ulp_1 for g in gamma] + [abs(gamma_out - want) <= half_ulp_1]
    res = {"verdict": ABI if problems else RK_FORM,
           "y_coefficient_note": None if not problems or not y_inexact else (
               "an inexact float touched a y-coefficient; every y-coefficient is within ulp(1)/2 of its target"
               if all(within) else "an inexact float touched a y-coefficient; some y-coefficient is off by more "
               "than ulp(1)/2") , "contract": contract, "stages": s,
           "A": [[str(x) for x in row] for row in A], "b": [str(x) for x in b],
           "c": None if c_note else [str(x) for x in c], "c_read": [str(x) for x in c], "alpha": [str(a) for a in alpha],
           "c_note": c_note, "gamma": [str(g) for g in gamma], "gamma_out": str(gamma_out),
           "inexact": {"A": [[("k", j + 1) in inexact_rows[i] for j in range(s)] for i in range(s)],
                       "b": [("k", j + 1) in inexact_out for j in range(s)], "c": c_inexact},
           "used_float": used_float, "problems": problems,
           "scope": "the executed path at the three probed (t, h) pairs only"}
    if verdicts:
        attach_verdicts(res)
    return res


def attach_verdicts(res: dict) -> dict:
    """res['rk_round2'] = the rk_round2 profile of a read (A strictly lower triangular, s >= 1); else nothing.
    Separate so that a probe run in another interpreter (a repository's venv) can be judged here from its JSON."""
    from .. import rk_round2 as RR
    A, b, c, _, _ = read_table(res)
    s = len(b)
    if s == 0 or any(A[i][j] != 0 for i in range(s) for j in range(i, s)):
        return res
    Ae = [[_entry(RR, A[i][j], res["inexact"]["A"][i][j]) for j in range(s)] for i in range(s)]
    be = [_entry(RR, b[j], res["inexact"]["b"][j]) for j in range(s)]
    ce = None if c is None else [_entry(RR, ci, res["inexact"]["c"][i]) for i, ci in enumerate(c)]
    res["rk_round2"] = _profile(RR.verdicts(Ae, be, ce, orders=ORDERS))
    return res


def read_table(res: dict):
    """(A, b, c, gamma, gamma_out) as Fractions from a recogniser result (for comparison with a key)."""
    F = Fraction
    return ([[F(x) for x in row] for row in res["A"]], [F(x) for x in res["b"]],
            None if res["c"] is None else [F(x) for x in res["c"]], [F(g) for g in res["gamma"]], F(res["gamma_out"]))
