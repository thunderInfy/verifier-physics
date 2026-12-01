"""Existential forms of the class claims: "some scheme (or method) of the class has the property" (exact).

One check per class kind with a property that each member has or has not:

    tvd_monotone_class_exists                  check monotone_class_exists
    local_max_principle_monotone_class_exists  check max_principle_class_exists
    tvd_limiter_class_exists                   check limiter_class_exists
    ssp_class_preserves_exists                 check ssp_class_exists

The claim reads the same keys as its universal kind (the conditions K, and for the limiter and SSP classes the
rest of the class: nu_max, the zero flag, stages, c) and states: there is a member of K that has the property.
It is decided by ONE member, found here, never supplied by the spec:

  1. a candidate member is built from K and checked to lie in K, exactly;
  2. the member is checked as an instance by the existing checks: the universal check of the kind, run on the
     class whose only members are this one (all parameters fixed by equalities: lam, the flux's difference
     quotients p = a_lo = a_hi and q = b_lo = b_hi; the limiter's value equal to one bound of K on each piece;
     every Shu-Osher coefficient). The universal claim about a one-member class is the instance claim, and its
     VERIFIED is the same Farkas or Sturm certificate, Lean statement included, that the universal check writes.

VERIFIED: a member of K whose instance check is VERIFIED; the member and that check's row are the witness.
The existential is never REFUTED here: that needs every member of K to fail, which is the universal claim of
"not P", a different statement. A member whose instance check is REFUTED is reported and refutes nothing.
"Some member of the class fails P" is not one of these kinds: it is the universal class kind NEGATED (its
REFUTED). Anything else is UNKNOWN; an empty K is `harten_class.EMPTY_CLASS`.

Candidates. Monotone flux: lam fixed in turn at 1/2, 1, 1/4, 1/10, 2 and last 0 (dt = 0, a degenerate member,
said so in the detail), the conditions then linear (else no candidate), an exact LP point of K at each, and the
linear fluxes F(a, b) = p a + q b with p, q at the bound nearest 0 or at either bound. Limiter: phi equal to the
lower bound of every piece, or to the upper one (pieces whose overlaps are single points where the two values
agree; phi = 0 on r <= 0 when K says nothing there). SSP: exact LP points of K (any point, and the points that
maximize each hypothesis of the class theorem).
"""

from __future__ import annotations

from fractions import Fraction

from . import exactlp, harten_class as HC, poly as P, ssp_class as SC, univariate as U
from .checks import NOT_APPLICABLE, REFUTED, UNKNOWN, VERIFIED, result

# existential kind -> (check, the universal kind, its check function name in its module, the property in words)
KINDS = {
    "tvd_monotone_class_exists": ("monotone_class_exists", "tvd_monotone_class", "is TVD"),
    "local_max_principle_monotone_class_exists": ("max_principle_class_exists", "local_max_principle_monotone_class",
                                                  "keeps the local maximum principle"),
    "tvd_limiter_class_exists": ("limiter_class_exists", "tvd_limiter_class", "is TVD for 0 <= nu <= nu_max"),
    "ssp_class_preserves_exists": ("ssp_class_exists", "ssp_class", "keeps every convex property forward Euler "
                                                                    "keeps, for dt <= c dt_FE"),
}
UNIVERSAL = {"tvd_monotone_class": HC.monotone_class, "local_max_principle_monotone_class": HC.max_principle_class,
             "tvd_limiter_class": HC.limiter_class, "ssp_class": SC.ssp_class}
LAMS = (Fraction(1, 2), Fraction(1), Fraction(1, 4), Fraction(1, 10), Fraction(2), Fraction(0))
MAX_MEMBERS = 24


def _claim(kind: str, cfg: dict) -> str:
    """The universal claim's text with "every" turned into "some"."""
    _, base, prop = KINDS[kind]
    every = (HC._limiter_claim(cfg) if base == "tvd_limiter_class" else SC._claim_text(cfg) if base == "ssp_class"
             else HC._monotone_claim(cfg, prop))
    return "some" + every.removeprefix("every")


def _q(x: Fraction) -> str:
    return str(x)


# ---------------------------------------------------------------- candidates, each with its one-member class

def _monotone_members(cfg: dict) -> tuple[list, str | None]:
    """[(member, one-member conditions)] for the monotone-flux family, or ([], why) when none is found or K is
    empty."""
    conds = [HC.parse_condition(t) for t in cfg.get("conditions", [])]
    if not conds:
        raise ValueError("no conditions")
    rows = HC.products(conds)
    lp = [(c0, lin, rel) for _, p, rel in rows for c0, lin in [HC._lin(p)]]
    names = sorted({k for _, lin, _ in lp for k in lin} | {"lam"})
    if exactlp.minimize_affine(lp, (Fraction(0), {}), names)["status"] == "infeasible":
        return [], "empty"
    base = sorted(set(HC.BOUNDS) | {v for q, _ in conds for v in P.variables(q)})
    out, seen = [], []
    for lam, hyp in [(lam, hyp) for hyp in (True, False) for lam in LAMS]:
        for x in _points_at_lam(conds, base, lam, hyp):
            if x in seen:
                continue
            seen.append(x)
            near0 = lambda lo, hi: min(max(Fraction(0), lo), hi)
            for p in dict.fromkeys((x["a_hi"], near0(x["a_lo"], x["a_hi"]), x["a_lo"])):
                for q in dict.fromkeys((x["b_lo"], near0(x["b_lo"], x["b_hi"]), x["b_hi"])):
                    member = {"class parameters": {k: _q(v) for k, v in sorted(x.items())},
                              "flux": f"F(a, b) = {p}*a + {q}*b", "p": _q(p), "q": _q(q), "lam": _q(lam)}
                    if lam == 0 or p == q == 0:
                        member["note"] = ("a degenerate member: " + ("dt = 0" if lam == 0 else "the flux is constant")
                                          + ", so the step is the identity")
                    one = {"conditions": [f"lam = {lam}", f"a_lo = {p}", f"a_hi = {p}", f"b_lo = {q}", f"b_hi = {q}"]}
                    out.append((member, one))
    out.sort(key=lambda m: "note" in m[0])               # stable: non-degenerate members first
    return out, None if out else ("no exact point of the class found with lam fixed at "
                                  + ", ".join(map(str, LAMS)) + " (the conditions are not linear there, or have no "
                                  "point there)")


def _points_at_lam(conds: list, base: list, lam: Fraction, hyp: bool) -> list[dict]:
    """Exact points of K with lam fixed, where that makes K linear, and a_lo <= a_hi, b_lo <= b_hi (else no flux has
    the bounds): the points of widest and of narrowest spread a_hi - b_lo (along a ray when unbounded). With `hyp`
    (and lam > 0) only points that also meet the four hypotheses of the class theorem, linear once lam is fixed."""
    fix = lambda q: P.subst(q, {"lam": P.const(lam)})
    sub = [(fix(q), r) for q, r in conds]
    if any(HC._degree(q) > 1 for q, _ in sub) or (hyp and lam <= 0):
        return []
    rest = [v for v in base if v != "lam"]
    lp = [(*HC._lin(q), r) for q, r in sub]
    lp += [(Fraction(0), {"a_hi": Fraction(1), "a_lo": Fraction(-1)}, ">="),
           (Fraction(0), {"b_hi": Fraction(1), "b_lo": Fraction(-1)}, ">=")]
    if hyp:                       # lam a_lo >= 0, lam b_hi <= 0, lam (a_hi - b_lo) <= 1, with lam > 0
        lp += [(Fraction(0), {"a_lo": Fraction(1)}, ">="), (Fraction(0), {"b_hi": Fraction(-1)}, ">="),
               (Fraction(1), {"a_hi": -lam, "b_lo": lam}, ">=")]
    out = []
    for sign in (-1, 1):
        m = exactlp.minimize_affine(lp, (Fraction(0), {"a_hi": Fraction(sign), "b_lo": Fraction(-sign)}), rest)
        if m["status"] == "infeasible":
            return []
        pts = [m["point"]] if m["status"] == "optimal" else \
            [{v: m["point"][v] + L * m["ray"][v] for v in rest} for L in (1, 4)]
        for pt in pts:
            x = {**{v: pt.get(v, Fraction(0)) for v in rest}, "lam": lam}
            if all(HC._holds(q, r, x) for q, r in conds) and x not in out:
                out.append(x)
    return out


def in_monotone_class(cfg: dict, member: dict) -> bool:
    """The member's parameters meet K exactly and its flux's difference quotients lie in its bounds."""
    x = {k: Fraction(v) for k, v in member["class parameters"].items()}
    p, q = Fraction(member["p"]), Fraction(member["q"])
    return (all(HC._holds(*HC.parse_condition(t), x) for t in cfg.get("conditions", []))
            and x["a_lo"] <= p <= x["a_hi"] and x["b_lo"] <= q <= x["b_hi"] and Fraction(member["lam"]) == x["lam"])


def _limiter_members(cfg: dict) -> tuple[list, str | None]:
    pieces = HC.parse_pieces(cfg)                     # raises ValueError when malformed
    Fraction(cfg["nu_max"])
    if HC._empty_at(pieces) is not None:
        return [], "empty"
    raw = [dict(p) for p in cfg.get("pieces", [])]
    if cfg.get("zero_for_nonpositive_r"):
        raw.append({"on": "(-inf, 0]", "lo": "0", "hi": "0"})
    neg = (HC.INF, False, Fraction(0), True)
    out, why = [], []
    for side, other in (("hi", "lo"), ("lo", "hi")):
        chosen = [str(p.get(side, p.get(other, "0"))) for p in raw]
        vals = [HC.parse_bound(b) for b in chosen]
        ivs = [HC.parse_interval(p["on"]) for p in raw]
        ok = True                                     # one value per r: pieces meet in single points, and agree there
        for a in range(len(raw)):
            for b in range(len(raw)):
                J = HC.intersect(ivs[a], ivs[b])
                if a >= b or J is None:
                    continue
                if J[0] is HC.INF or J[2] is HC.INF or J[0] != J[2]:
                    ok = False
                    why.append(f"pieces {raw[a]['on']} and {raw[b]['on']} overlap on more than a point")
                elif HC._ev_bound(vals[a], J[0]) != HC._ev_bound(vals[b], J[0]):
                    ok = False
                    why.append(f"phi = the {side} bounds disagrees at r = {J[0]}")
        if not ok:
            continue
        one = {"pieces": [{"on": p["on"], "lo": b, "hi": b} for p, b in zip(raw, chosen)], "nu_max": cfg["nu_max"]}
        if not any(HC.intersect(I, neg) is not None for I in ivs):
            one["zero_for_nonpositive_r"] = True         # K says nothing on r <= 0: phi = 0 there is in K
        member = {"phi": {p["on"]: b for p, b in zip(raw, chosen)}, "nu_max": str(cfg["nu_max"])}
        if one.get("zero_for_nonpositive_r") and not cfg.get("zero_for_nonpositive_r"):
            member["phi"]["(-inf, 0]"] = "0"
        out.append((member, one))
    return out, None if out else "; ".join(dict.fromkeys(why)) or "no candidate limiter"


def in_limiter_class(cfg: dict, one: dict) -> bool:
    """Every value the one-member class allows lies within K: on each piece of the member and each piece of K
    that meets it, K's lower bound <= the member's value <= K's upper bound (Sturm on the overlap)."""
    K, M = HC.parse_pieces(cfg), HC.parse_pieces(one)
    for I, lo, _ in M:
        for J, k_lo, k_hi in K:
            L = HC.intersect(I, J)
            if L is None:
                continue
            for a, b in ((lo, k_lo), (k_hi, lo)):        # value >= K's lo, K's hi >= value
                if b is None:
                    continue
                d = U.add(U.mul(a[0], b[1]), U.mul(b[0], a[1]), -1)
                if not HC.nonneg_on(d, L)["nonneg"]:
                    return False
    return True


def _ssp_members(cfg: dict) -> tuple[list, str | None]:
    s, c = cfg.get("stages"), Fraction(cfg["c"])
    if not isinstance(s, int) or s < 1 or c <= 0:
        raise ValueError("stages must be an integer >= 1 and c > 0")
    vs = SC.names(s)
    conds = [q for f in cfg.get("families", []) for q in SC.family(f, s, c)]
    conds += [SC.parse_condition(t, set(vs)) for t in cfg.get("conditions", [])]
    if exactlp.minimize_affine(conds, (Fraction(0), {}), vs)["status"] == "infeasible":
        return [], "empty"
    hyps = [(t0, t, ">=") for _, (t0, t) in SC.targets(s, c)]
    most = (Fraction(0), {v: Fraction(-1) for v in vs if v.startswith("beta")})     # the largest total step
    out = []
    # first the points of K that also meet the class theorem's hypotheses (largest steps first), then any point
    for rows, g in ((conds + hyps, most), (conds + hyps, (Fraction(0), {})), (conds, most), (conds, (Fraction(0), {}))):
        m = exactlp.minimize_affine(rows, g, vs)
        if m["status"] == "infeasible":
            continue
        pt = m["point"] if m["status"] == "optimal" else {v: m["point"][v] + m["ray"][v] for v in vs}
        x = {v: pt.get(v, Fraction(0)) for v in vs}
        if not all(exactlp.holds(q, x) for q in conds):
            continue                                    # a strict condition the LP point meets only weakly
        member = {"coefficients": {v: _q(x[v]) for v in vs}}
        if all(xv == 0 for v, xv in x.items() if v.startswith("beta")):
            member["note"] = "a degenerate member: every beta is 0, so the method never calls F and u^{n+1} = u^n"
        if all(member["coefficients"] != mb["coefficients"] for mb, _ in out):
            out.append((member, {"stages": s, "c": cfg["c"], "conditions": [f"{v} = {x[v]}" for v in vs]}))
    out.sort(key=lambda m: "note" in m[0])
    return out, None if out else "no exact point of the class meets its strict conditions"


def in_ssp_class(cfg: dict, member: dict) -> bool:
    s, c = cfg["stages"], Fraction(cfg["c"])
    vs = SC.names(s)
    x = {v: Fraction(member["coefficients"][v]) for v in vs}
    conds = [q for f in cfg.get("families", []) for q in SC.family(f, s, c)]
    conds += [SC.parse_condition(t, set(vs)) for t in cfg.get("conditions", [])]
    return all(exactlp.holds(q, x) for q in conds)


# ---------------------------------------------------------------- the check

def exists(spec: dict, kind: str) -> dict:
    check, base, _ = KINDS[kind]
    cfg = spec.get("claims", {}).get(kind)
    if cfg is None:
        return result(check, NOT_APPLICABLE, f"existential form of {base}", f"no class claim (claims.{kind})")
    claim = _claim(kind, cfg)
    try:
        if base in ("tvd_monotone_class", "local_max_principle_monotone_class"):
            members, why = _monotone_members(cfg)
            inside = lambda member, one: in_monotone_class(cfg, member)
        elif base == "tvd_limiter_class":
            members, why = _limiter_members(cfg)
            inside = lambda member, one: in_limiter_class(cfg, one)
        else:
            members, why = _ssp_members(cfg)
            inside = lambda member, one: in_ssp_class(cfg, member)
    except (KeyError, ValueError, TypeError, ZeroDivisionError, P.Undecided) as ex:
        return result(check, UNKNOWN, claim, f"malformed class conditions: {ex}")
    if why == "empty":
        return result(check, HC.EMPTY_CLASS, claim, "the conditions have no solution: the class is empty, so no "
                                                    "member exists and the claim is ill-posed")
    tried = []
    key = "ssp_class" if base == "ssp_class" else base
    for member, one in members[:MAX_MEMBERS]:
        if not inside(member, one):
            tried.append("a candidate is not in the class (a bug in class_exists.py)")
            continue
        r = UNIVERSAL[base]({"claims": {key: one}})
        if r["status"] == VERIFIED:
            note = f" ({member['note']})" if "note" in member else ""
            return result(check, VERIFIED, claim,
                          f"a member of the class has the property{note}: the instance check ({r['check']} on the "
                          f"class whose only member is it) is VERIFIED: {r['detail']}",
                          {"member": member, "one-member class": one,
                           "instance check": {k: r.get(k) for k in ("check", "status", "claim", "detail", "witness")}},
                          r.get("assumptions"))
        tried.append(f"{member}: {r['status']}" + (" (this member fails; that refutes nothing here)"
                                                   if r["status"] == REFUTED else ""))
    return result(check, UNKNOWN, claim,
                  "no member found that has the property, and the existential is never refuted here (that needs "
                  "every member to fail): " + (why or "; ".join(tried[:6]) or "no candidate"))


def monotone_class_exists(spec: dict) -> dict:
    return exists(spec, "tvd_monotone_class_exists")


def max_principle_class_exists(spec: dict) -> dict:
    return exists(spec, "local_max_principle_monotone_class_exists")


def limiter_class_exists(spec: dict) -> dict:
    return exists(spec, "tvd_limiter_class_exists")


def ssp_class_exists(spec: dict) -> dict:
    return exists(spec, "ssp_class_preserves_exists")


CHECKS = {"tvd_monotone_class_exists": monotone_class_exists,
          "local_max_principle_monotone_class_exists": max_principle_class_exists,
          "tvd_limiter_class_exists": limiter_class_exists, "ssp_class_preserves_exists": ssp_class_exists}
