"""The round-3 recogniser (benchmark/ARTIFACT_PREREG.md s13.3, with the 2026-12-04 amendment on floating-point
coefficients): a step map -> RK-FORM, AFFINE-BUT-INCONSISTENT, REJECTED (class + raise site) or UNKNOWN.

TWO PARTS. collect(step) runs the probe and returns a TRACE, a JSON-serialisable record of the probed calls;
analyse(trace, contract) turns a trace into the verdict. recognise = analyse(collect(...)). The Julia probe
(benchmark/stepmap/julia/StepProbe.jl) emits the same trace format, so both languages share analyse(), judge.py and
the scorers.

PAIRS. The map is probed at three (t, h) pairs, h = 2^-m (m = 3, 4, 5), t dyadic: (1/2, 1/8), (3/4, 1/16), (5/8, 1/32),
passed as forms.ExactNum (a Fraction whose arithmetic with floats stays exact, so t + c*h is exact for any double c)
or, where the map is declared to need floats, as floats (exact for these dyadic values). Each pair is one strict
probe run (probe.py); collection stops at the first pair that does not run through.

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
returns y_next - y: output y-coefficient 0). Every stage argument is a state (y-coefficient 1).

Y-RULE (amendment items (1)-(4)). Each y-coefficient (every stage and the output) carries the floating-point
metadata of forms.py, the worst over the three pairs and over components: EXACT (n = 0) or FLOATING (n >= 1, bound
gamma_n * S; n = None: FLOATING with no countable bound). EXACT: consistent iff exactly the target (the 13.3 rule
unchanged). FLOATING with a bound: CONSISTENT-WITHIN-BOUND iff |y-coefficient - target| <= bound, else inconsistent.
FLOATING without a bound: consistent only if exactly the target (no bound is claimed). A y-coefficient that is not
consistent, or a stage using a k_j not yet produced: AFFINE-BUT-INCONSISTENT (a CANDIDATE, not a rejection); A, b, c
and the y-coefficients are still reported. Otherwise RK-FORM; its table_kind is COMPUTED-WITHIN-BOUND if any
y-coefficient is FLOATING (the map then never prints VERIFIED: attach_verdicts replaces a VERIFIED label of
rk_round2 by COMPUTED-WITHIN-BOUND and says so), else COMPUTED. Stated limit (item (4)): a real consistency defect
smaller than the bound (about n * 1e-16 relative) cannot be detected.

TABLE KIND. Every entry is a physverify.rk_round2 Entry of kind COMPUTED; radius 0 where the entry is EXACT, else
the entry's own rigorous bound gamma_n * S (the caller's error analysis that rk_round2's docstring asks for; it
dominates rk_round2's default ulp/2, which assumes one rounding: S >= |entry| and gamma_1 > u). For c the bound is
that of the stage time tau divided by h (worst over the pairs). An entry with no countable bound (n = None) gets
rk_round2's default ulp/2 and the result says so. rk_round2 itself is not changed. rk_round2.verdicts (pinned,
imported) gives the autonomous and non-autonomous verdicts for p = 1..4. They hold for the executed path at the
probed inputs only.
"""

from __future__ import annotations

import math
from fractions import Fraction

from .forms import ADAPTIVE, BRANCH, BRANCH_ON_OPAQUE, IMPLICIT, OTHER, Meta, bound, meta_worst
from .probe import OPAQUE, enc_run, probe_once

PAIRS = ((Fraction(1, 2), Fraction(1, 8)), (Fraction(3, 4), Fraction(1, 16)), (Fraction(5, 8), Fraction(1, 32)))
BUDGET = 40
ORDERS = range(1, 5)
RK_FORM = "RK-FORM"
ABI = "AFFINE-BUT-INCONSISTENT"
REJECTED = "REJECTED"
UNKNOWN = "UNKNOWN"
H_DEPENDENT = "h-dependent coefficients"
EXACT = "EXACT"
FLOATING = "FLOATING"
CWB = "COMPUTED-WITHIN-BOUND"
CONSISTENT = "CONSISTENT"
CONSISTENT_WB = "CONSISTENT-WITHIN-BOUND"
INCONSISTENT = "INCONSISTENT"


# ---------------------------------------------------------------- collect (Python probe)

def _time_float(t, as_float):
    return float(t) if as_float else t


def collect(step, shape=None, glue=(), as_float=False) -> dict:
    """The trace of a map: strict runs at the pairs (stopping at the first that does not run through) and, if that
    one raised a branch on an Opaque, the two continuation passes there."""
    tr = {"language": "python", "pairs": []}
    for t, h in PAIRS:
        r = probe_once(step, _time_float(t, as_float), _time_float(h, as_float), shape, glue=glue)
        d = enc_run(r)
        d["t"], d["h"] = str(t), str(h)
        tr["pairs"].append(d)
        if d["status"] != "ok":
            if d["status"] == "raise" and d["raise"]["class"] == BRANCH_ON_OPAQUE:
                tr["continuation"] = []
                for ans in (True, False):
                    c = probe_once(step, _time_float(t, as_float), _time_float(h, as_float), shape, "continue", ans,
                                   glue, BUDGET)
                    cd = enc_run(c)
                    cd["answer"] = ans
                    tr["continuation"].append(cd)
            break
    return tr


# ---------------------------------------------------------------- decode a trace

def _dec_basis(b):
    return "y" if b == ["y"] else tuple([b[0], *b[1:]])


def _dec_meta(m):
    return Meta(m[0], Fraction(m[1]), m[2])


def _dec_value(v):
    """'opaque' or (shape, [ {basis: (Fraction, Meta)} in C order ])."""
    if isinstance(v, str):
        return v
    return (tuple(v["shape"]), [{_dec_basis(b): (Fraction(c), _dec_meta(m)) for b, c, m in e} for e in v["elems"]])


def _indices(shape):
    if not shape:
        return [()]
    out = [()]
    for n in shape:
        out = [i + (k,) for i in out for k in range(n)]
    return out


def _norm(val):
    """One component-free form ({'y' or ('k', j): Fraction}, {key: Meta}) from a decoded value, or the string 'not
    componentwise'."""
    shape, elems = val
    got = None
    for idx, e in zip(_indices(shape), elems):
        d, m = {}, {}
        for b, (v, meta) in e.items():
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
            m[key] = meta
        if got is None:
            got = (d, m)
        elif got[0] != d:
            return "not componentwise"
        else:
            for k, meta in m.items():
                got[1][k] = meta_worst(got[1][k], meta)
    return got if got is not None else ({}, {})


def _support(f):
    return tuple(sorted(f[0], key=str))


# ---------------------------------------------------------------- analyse

def _name_branch(cont):
    """(iteration?, new time?, evidence) from the two continuation passes (module docstring)."""
    evidence = []
    for c in cont:
        ans = c["answer"]
        if not c["opaque_branches"]:
            evidence.append({"answer": ans, "post_calls": 0, "note": "no branch on an opaque value in this pass"})
            continue
        first = c["opaque_branches"][0]
        times = [x["time"] if x["time"] == OPAQUE else Fraction(x["time"]) for x in c["calls"]]
        pre = set(times[:first])
        post = c["calls"][first:]
        it = ad = False
        for call, tau in zip(post, times[first:]):
            if tau == OPAQUE or tau not in pre:
                ad = True
                continue
            state = _dec_value(call["state"])
            if isinstance(state, str):
                it = True
                continue
            forms = _norm(state)
            if isinstance(forms, str):
                continue
            if any(k != "y" and times[k[1] - 1] == tau for k in forms[0]):
                it = True
        evidence.append({"answer": ans, "post_calls": len(post), "iteration": it, "new_time": ad,
                         "budget_hit": c["budget"]})
    it = any(e.get("iteration") for e in evidence)
    ad = any(e.get("new_time") for e in evidence)
    return it, ad, evidence


def _reject(cls, op, site, **kw):
    return {"verdict": REJECTED, "class": cls, "op": op, "site": site, **kw}


def _yrule(where, g, target, meta: Meta) -> dict:
    gap = abs(g - target)
    row = {"where": where, "value": str(g), "target": str(target), "gap": str(gap), "n": meta.n, "S": str(meta.S)}
    if not meta.floating:
        row.update(kind=EXACT, bound="0", status=CONSISTENT if gap == 0 else INCONSISTENT)
        return row
    bd = bound(meta)
    if bd is None:
        row.update(kind=FLOATING, bound=None, status=CONSISTENT_WB if gap == 0 else INCONSISTENT,
                   note="no countable bound (a library solve on a floating matrix): consistent only if exact")
        return row
    row.update(kind=FLOATING, bound=str(bd), status=CONSISTENT_WB if gap <= bd else INCONSISTENT)
    return row


def _radius(meta: Meta | None, scale=Fraction(1)):
    """The rk_round2 radius string of an entry: '0' exact, str(gamma_n S / scale) floating, 'uncounted' (n None)."""
    if meta is None or not meta.floating:
        return "0"
    bd = bound(meta)
    return "uncounted" if bd is None else str(bd / scale)


def analyse(trace: dict, contract="state") -> dict:
    """The verdict for one map from its trace (module docstring)."""
    if contract not in ("state", "increment"):
        raise ValueError("contract is 'state' or 'increment'")
    reads = []
    for pi, p in enumerate(trace["pairs"]):
        if p["status"] == "raise":
            d = p["raise"]
            if d["class"] == BRANCH_ON_OPAQUE:
                it, ad, ev = _name_branch(trace["continuation"])
                cls = IMPLICIT if (d["ydiff"] and it) else ADAPTIVE if (d["ydiff"] and ad) else BRANCH
                return _reject(cls, d["op"], d["site"], origin=d["origin"], pair=pi, continuation=ev,
                               used_float=p["used_float"])
            site = d["origin"]["site"] if d["origin"] else d["site"]
            return _reject(d["class"], d["op"], site, stop_site=d["site"], origin=d["origin"], detail=d["detail"],
                           pair=pi, used_float=p["used_float"])
        if p["status"] != "ok":
            return {"verdict": UNKNOWN, "error": p.get("error", p["status"]), "pair": pi}
        stages = [_norm(_dec_value(c["state"])) for c in p["calls"]]
        out = _norm(_dec_value(p["out"]))
        if any(isinstance(x, str) for x in stages + [out]):
            return _reject(OTHER, "a component uses another component's y or k", None, detail="not componentwise",
                           pair=pi)
        reads.append({"t": Fraction(p["t"]), "h": Fraction(p["h"]), "stages": stages,
                      "times": [Fraction(c["time"]) for c in p["calls"]],
                      "time_meta": [_dec_meta(c["time_meta"]) for c in p["calls"]], "out": out,
                      "used_float": p["used_float"]})
    if len(reads) != len(PAIRS):
        raise ValueError("trace has fewer than three pairs and no stopping pair")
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

    def worst(get):
        """The worst Meta over the pairs, with S divided by h for a k-coefficient (the read entry is coef / h)."""
        m = None
        for r in reads:
            x = get(r)
            if x is None:
                continue
            key, meta = x
            if key != "y":
                meta = Meta(meta.n, meta.S / r["h"], meta.fp)
            m = meta if m is None else meta_worst(m, meta)
        return m

    def stage_meta(i, key):
        return worst(lambda r: (key, r["stages"][i][1][key]) if key in r["stages"][i][1] else None)

    def out_meta(key):
        return worst(lambda r: (key, r["out"][1][key]) if key in r["out"][1] else None)

    used_float = any(r["used_float"] for r in reads)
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
    c_radius = []
    for i in range(s):
        rad = Fraction(0)
        for r in reads:
            x = _radius(r["time_meta"][i], r["h"])
            if x == "uncounted":
                rad = "uncounted"
                break
            rad = max(rad, Fraction(x))
        c_radius.append(str(rad))
    gamma = [row.get("y", Fraction(0)) for row in rows]
    gamma_out = outd.get("y", Fraction(0))
    A = [[row.get(("k", j + 1), Fraction(0)) for j in range(s)] for row in rows]
    b = [outd.get(("k", j + 1), Fraction(0)) for j in range(s)]
    want = 1 if contract == "state" else 0
    zero = Meta(0, 0, False)
    yrule = [_yrule(f"stage {i + 1}", g, Fraction(1), stage_meta(i, "y") or zero) for i, g in enumerate(gamma)]
    yrule.append(_yrule("output", gamma_out, Fraction(want), out_meta("y") or zero))
    problems = []
    for i, row in enumerate(yrule[:-1]):
        if row["status"] == INCONSISTENT:
            problems.append(f"stage {i + 1}: y-coefficient {gamma[i]}, not 1" +
                            (f" (FLOATING, gap {float(Fraction(row['gap'])):.3g} > bound "
                             f"{float(Fraction(row['bound'])):.3g})" if row["kind"] == FLOATING and row["bound"]
                             else ""))
    if yrule[-1]["status"] == INCONSISTENT:
        row = yrule[-1]
        problems.append(f"output: y-coefficient {gamma_out}, not {want} (contract '{contract}')" +
                        (f" (FLOATING, gap {float(Fraction(row['gap'])):.3g} > bound "
                         f"{float(Fraction(row['bound'])):.3g})" if row["kind"] == FLOATING and row["bound"] else ""))
    for i in range(s):
        for j in range(i, s):
            if A[i][j] != 0:
                problems.append(f"stage {i + 1} uses k_{j + 1}, not yet produced")
    y_floating = any(r["kind"] == FLOATING for r in yrule)
    radius = {"A": [[_radius(stage_meta(i, ("k", j + 1))) for j in range(s)] for i in range(s)],
              "b": [_radius(out_meta(("k", j + 1))) for j in range(s)], "c": c_radius}
    res = {"verdict": ABI if problems else RK_FORM,
           "table_kind": None if problems else (CWB if y_floating else "COMPUTED"),
           "contract": contract, "stages": s,
           "A": [[str(x) for x in row] for row in A], "b": [str(x) for x in b],
           "c": None if c_note else [str(x) for x in c], "c_read": [str(x) for x in c], "alpha": [str(a) for a in alpha],
           "c_note": c_note, "gamma": [str(g) for g in gamma], "gamma_out": str(gamma_out),
           "y_rule": yrule, "radius": radius,
           "inexact": {k: ([[x != "0" for x in row] for row in v] if k == "A" else [x != "0" for x in v])
                       for k, v in radius.items()},
           "used_float": used_float, "problems": problems,
           "scope": "the executed path at the three probed (t, h) pairs only"}
    return res


def recognise(step, contract="state", shape=None, glue=(), as_float=False, verdicts=True) -> dict:
    """The verdict for one map (module docstring). step(t, y, h, f) -> y_next or the increment."""
    if contract not in ("state", "increment"):
        raise ValueError("contract is 'state' or 'increment'")
    res = analyse(collect(step, shape, glue, as_float), contract)
    if verdicts and res["verdict"] in (RK_FORM, ABI):
        attach_verdicts(res)
    return res


# ---------------------------------------------------------------- rk_round2

def _entry(RR, v: Fraction, radius: str):
    if radius == "0":
        return RR.Entry(v, RR.COMPUTED, Fraction(0))
    if radius == "uncounted":
        return RR.Entry(v, RR.COMPUTED, Fraction(math.ulp(float(v))) / 2 if v else Fraction(math.ulp(0.0)) / 2)
    return RR.Entry(v, RR.COMPUTED, Fraction(radius))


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


def attach_verdicts(res: dict) -> dict:
    """res['rk_round2'] = the rk_round2 profile of a read (A strictly lower triangular, s >= 1); else nothing.
    Separate so that a probe run in another interpreter (a repository's venv, Julia) can be judged here from its
    JSON. A map whose table_kind is COMPUTED-WITHIN-BOUND (a FLOATING y-coefficient) never prints VERIFIED: such a
    label becomes COMPUTED-WITHIN-BOUND and 'verified_suppressed' lists where."""
    from .. import rk_round2 as RR
    A, b, c, _, _ = read_table(res)
    s = len(b)
    if s == 0 or any(A[i][j] != 0 for i in range(s) for j in range(i, s)):
        return res
    rad = res["radius"]
    Ae = [[_entry(RR, A[i][j], rad["A"][i][j]) for j in range(s)] for i in range(s)]
    be = [_entry(RR, b[j], rad["b"][j]) for j in range(s)]
    ce = None if c is None else [_entry(RR, ci, rad["c"][i]) for i, ci in enumerate(c)]
    try:
        prof = _profile(RR.verdicts(Ae, be, ce, orders=ORDERS))
    except Exception as e:      # noqa: BLE001 (rk_round2 refuses, e.g. a radius too wide for a decimal box)
        res["rk_round2"] = {"error": f"{type(e).__name__}: {e}"}
        return res
    if res.get("table_kind") == CWB:
        sup = []
        for p, o in prof["orders"].items():
            for side in ("autonomous", "nonautonomous"):
                if o[side] == "VERIFIED":
                    o[side] = CWB
                    sup.append(f"{p} {side}")
        prof["verified_suppressed"] = sup
        prof["table_kind_y_rule"] = CWB
    res["rk_round2"] = prof
    return res


def read_table(res: dict):
    """(A, b, c, gamma, gamma_out) as Fractions from a recogniser result (for comparison with a key)."""
    F = Fraction
    return ([[F(x) for x in row] for row in res["A"]], [F(x) for x in res["b"]],
            None if res["c"] is None else [F(x) for x in res["c"]], [F(g) for g in res["gamma"]], F(res["gamma_out"]))
