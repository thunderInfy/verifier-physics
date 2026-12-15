"""Exact rational search for a point that separates two statements, and the Lean obligation that checks it.

Domain witness: values of the parameters where one domain holds and the other fails. Candidates (`candidates`):
0, +-1, +-1/2, +-2, the root of every hypothesis that is affine in one parameter (a range endpoint) and that root
+-1/100 and +-1/7, so the endpoints, nu = 0, "just outside" and negative lam are all tried; for several parameters,
their product. The first point in a fixed order is kept, one per direction.

Body witness: a parameter point inside both domains where one body holds and the other fails. Each body kind has an
exact decider at a fixed parameter point (`decide`), which returns the truth value and, where it can, the Lean proof
of it:
  NonnegComb H       linear H: holds iff every weight H(unit k) >= 0 (proof: nonnegComb_of with the weights; refuted
                     by not_nonnegComb k); a nonlinear H fails, without a Lean proof;
  LocalMaxPrinciple  refuted by a stencil with H outside [min, max] (searched over small integer stencils);
  TVD                refuted by a periodic state whose total variation grows (searched over small grids);
  Conserves D g      refuted by a periodic state whose step changes the sum;
  MonotoneOn3 C H    refuted by two ordered triples in C with H decreasing;
  ∀ q, D q → L = R   refuted by a state; held when L = R at the parameter point is proved by the leaf battery.
Truth of a TVD / LMP / Conserves / MonotoneOn3 body is never proved here: where the reference is not negated it comes
from the reference statement itself (the obligation is then `R → ...`, and R is checked by reference.py's sanity run).
A witness found in Python only is never a verdict (equiv.py: UNDECIDED).
"""

from __future__ import annotations

import itertools
from fractions import Fraction

import leanterm as T
import structure as S

BASE = [Fraction(0), Fraction(1), Fraction(-1), Fraction(1, 2), Fraction(-1, 2), Fraction(2), Fraction(-2)]
OFFSETS = [Fraction(0), Fraction(1, 100), Fraction(-1, 100), Fraction(1, 7), Fraction(-1, 7)]
WORDS = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight"}
MAX_BODY_POINTS = 6


# ---------------------------------------------------------------- domains

def _root(h, name: str):
    """The root in `name` of a hypothesis `a ≤ b` / `a < b` / `a = b` affine in it (others fixed at 1), or None."""
    if h[0] != "bin" or h[1] not in ("≤", "<", "=", "≠"):
        return None
    d = ("bin", "-", h[3], h[2])
    try:
        others = {x: Fraction(1) for x in T.free(d) - {name}}
        f = [T.ev(d, {**others, name: Fraction(x)}) for x in (0, 1, 2)]
    except (T.Undecidable, ZeroDivisionError, TypeError):
        return None
    if not all(isinstance(v, Fraction) for v in f) or f[2] - f[1] != f[1] - f[0] or f[1] == f[0]:
        return None
    return -f[0] / (f[1] - f[0])


def candidates(names: list[str], hyps: list) -> list[dict]:
    per = []
    for n in names:
        vals = set(BASE)
        for h in hyps:
            r = _root(h, n)
            if r is not None:
                vals |= {r + o for o in OFFSETS}
        per.append(sorted(vals, key=lambda v: (abs(v), v)))
    return [dict(zip(names, vs)) for vs in itertools.product(*per)]


def holds(hyps: list, point: dict) -> bool | None:
    try:
        return all(T.ev(h, point) for h in hyps)
    except (T.Undecidable, TypeError):
        return None


def at(t, point: dict):
    return T.subst(t, {n: T.num(v) for n, v in point.items()})


def dom_text(hyps: list, point: dict) -> str:
    return T.pr(at(T.conj(hyps), point))


def domain_witnesses(names: list[str], hf: list, hr: list) -> dict:
    """{"ref_only": point, "fresh_only": point}: the first point of each kind, and, where the first one has a
    parameter at 0, also the first point of that kind with every parameter nonzero (`ref_only_nonzero`, ...), so a
    domain that differs only at lam = 0 is told apart from one that leaves out a whole interval."""
    out = {}
    for p in candidates(names, hf + hr):
        f, r = holds(hf, p), holds(hr, p)
        if f is None or r is None or f == r:
            continue
        kind = "ref_only" if r else "fresh_only"
        if kind not in out:
            out[kind] = p
        elif all(v != 0 for v in p.values()) and any(v == 0 for v in out[kind].values()):
            out.setdefault(kind + "_nonzero", p)
    return out


def domain_obligation(name: str, names: list[str], hyps_in: list, hyps_out: list, point: dict):
    stmt = f"({dom_text(hyps_in, point)}) ∧ ¬ ({dom_text(hyps_out, point)})"
    return name, stmt, f"constructor\n· norm_num [{S.SETMEM}]\n· norm_num [{S.SETMEM}]"


# ---------------------------------------------------------------- bodies

def kind(body) -> str | None:
    if body[0] == "app":
        h = T.head(body)
        if h in ("NonnegComb", "TVD", "LocalMaxPrinciple", "Conserves", "MonotoneOn3"):
            return h
    if body[0] == "bind" and body[1] == "forall":
        inner = body[3]
        while inner[0] == "bin" and inner[1] == "→":
            inner = inner[3]
        if inner[0] == "bin" and inner[1] == "=":
            return "identity"
    return None


def _vec(vals) -> str:
    return "![" + ", ".join(T.pr(T.num(v)) for v in vals) + "]"


def _fn(body, i: int = 0):
    return T.ev(body[2][i], {})


def _call(f, vals):
    """f applied to a stencil (memoized per stencil: the searches below revisit the same few hundred stencils)."""
    memo = _MEMO.setdefault(id(f), (f, {}))[1]
    key = tuple(vals)
    if key not in memo:
        memo[key] = f(lambda k, v=key: v[int(k) % len(v)])
    return memo[key]


_MEMO: dict = {}          # id(f) -> (f, {stencil: value}); f is kept so its id is not reused while cached


STENCILS = [list(map(Fraction, w)) for w in itertools.product((0, 1, 2), repeat=5)]


def _nonneg(body):
    """(holds, proof of it or None)."""
    f = _fn(body)
    unit = [[Fraction(int(j == k)) for j in range(5)] for k in range(5)]
    c = [_call(f, u) for u in unit]
    for w in ([1, 2, 3, 5, 7], [Fraction(-1, 2), 3, -2, 1, 4], [0, 0, 0, 0, 0]):
        w = [Fraction(x) for x in w]
        if _call(f, w) != sum(ci * wi for ci, wi in zip(c, w)):
            return False, None
    neg = [k for k in range(5) if c[k] < 0]
    if neg:
        return False, f"exact not_nonnegComb {neg[0]} (by norm_num [unitVec, Fin.ext_iff])"
    cs = " ".join(T.pr(T.num(x)) for x in c)
    return True, (f"refine nonnegComb_of {cs} (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num) ?_\n"
                  "intro w\nbeta_reduce\nfirst | ring1 | (norm_num; ring1) | (simp; ring1) | (norm_num; done) | (field_simp; ring1)")


def _lmp(body):
    f = _fn(body)
    for w in STENCILS:
        m, M = min(w), max(w)
        v = _call(f, w)
        if v < m or v > M:
            return False, (f"intro h\nhave := h {_vec(w)} {T.pr(T.num(m))} {T.pr(T.num(M))} "
                           "(by intro k; fin_cases k <;> norm_num)\nsimp only [Matrix.cons_val] at this\nall_goals norm_num at this")
    return None, None


def _states():
    for n in (3, 4, 5, 6):
        for vals in itertools.product((0, 1, 2), repeat=n):
            yield [Fraction(v) for v in vals]


def _tv(u):
    n = len(u)
    return sum(abs(u[(i + 1) % n] - u[i]) for i in range(n))


def _step(f, u):
    n = len(u)
    return [_call(f, [u[(i - 2) % n], u[(i - 1) % n], u[i], u[(i + 1) % n], u[(i + 2) % n]]) for i in range(n)]


def _tvd(body):
    f = _fn(body)
    for u in _states():
        if _tv(_step(f, u)) > _tv(u):
            n = len(u)
            unfold = (f"simp only [TV, step, Fin.sum_univ_{WORDS[n]}, Fin.isValue, Fin.reduceSub, Fin.reduceAdd, "
                      "Matrix.cons_val] at this")
            return False, f"intro h\nhave := h {n} {_vec(u)}\n{unfold}\nall_goals norm_num at this"
    return None, None


def _conserves(body):
    D, g = _fn(body, 0), _fn(body, 1)
    m = _dim(body)
    for n in (1, 2, 3, 4):
        for vals in itertools.product((0, 1, 2), repeat=n * m):
            if m > 1 and any(vals[i * m] == 0 for i in range(n)):
                continue
            cells = [[Fraction(x) for x in vals[i * m:(i + 1) * m]] for i in range(n)]
            us = [(lambda k, c=c: c[int(k)]) for c in cells]
            if not all(D(x) for x in us):
                continue
            s = sum(g(us[(i - 2) % n])(us[(i - 1) % n])(us[i])(us[(i + 1) % n])(us[(i + 2) % n]) for i in range(n))
            if s != 0:
                u = "![" + ", ".join(_vec(c) for c in cells) + "]"
                dom = "(fun _ => trivial)" if body[2][0][3] == ("id", "True") else \
                    "(by intro i; fin_cases i <;> norm_num)"
                return False, (f"intro h\nhave := h {n - 1} {u} {dom}\nsimp [stepSum, Fin.sum_univ_succ] at this\n"
                               "all_goals norm_num at this")
    return None, None


def _dim(body) -> int:
    ty = body[2][0][2][0][1]
    if ty and ty[0] == "bin" and ty[2][0] == "app" and ty[2][2] and ty[2][2][0][0] == "num":
        return int(ty[2][2][0][1])
    return 1


def _mono3(body):
    C, H = _fn(body, 0), _fn(body, 1)
    pts = [Fraction(x) for x in (-1, 0, Fraction(1, 2), 1, 2)]
    for a, b, c in itertools.product(pts, repeat=3):
        for j in range(3):
            for d in (Fraction(1, 2), Fraction(1)):
                s0 = [a, b, c]
                s1 = [x + (d if i == j else 0) for i, x in enumerate(s0)]
                if all(C(x) for x in s0 + s1) and H(s0[0])(s0[1])(s0[2]) > H(s1[0])(s1[1])(s1[2]):
                    args = " ".join(T.pr(T.num(x)) for x in s0 + s1)
                    return False, f"intro h\nhave := h {args}" + " (by norm_num)" * 9 + "\nall_goals norm_num at this"
    return None, None


def _identity(body):
    binder = body
    names = T.bound_names(binder)
    if len(names) != 1:
        return None, None
    m = 1
    ty = binder[2][0][1]
    if ty is not None and ty[0] == "bin" and ty[2][0] == "app" and ty[2][2][0][0] == "num":
        m = int(ty[2][2][0][1])
    for vals in itertools.product((Fraction(1), Fraction(2), Fraction(1, 3), Fraction(-1)), repeat=m):
        q = lambda k, v=vals: v[int(k)]
        env = {names[0]: q}
        inner, hyps = binder[3], []
        while inner[0] == "bin" and inner[1] == "→":
            hyps.append(inner[2])
            inner = inner[3]
        try:
            if not all(T.ev(h, env) for h in hyps):
                continue
            if T.ev(inner[2], env) != T.ev(inner[3], env):
                return False, (f"intro h\nhave := h {_vec(vals)}" + " (by norm_num)" * len(hyps)
                               + "\nall_goals norm_num at this")
        except (T.Undecidable, TypeError):
            return None, None
    return True, f"intro {names[0]}" + " _" * _arrows(binder[3]) + f"\n{S.EQ}"


def _arrows(t) -> int:
    n = 0
    while t[0] == "bin" and t[1] == "→":
        n, t = n + 1, t[3]
    return n


PROVABLE = ("NonnegComb", "identity")        # the kinds whose truth at a point decide() can prove in Lean
DECIDERS = {"NonnegComb": _nonneg, "LocalMaxPrinciple": _lmp, "TVD": _tvd, "Conserves": _conserves,
            "MonotoneOn3": _mono3, "identity": _identity}


def decide(body, point: dict):
    """(truth or None, Lean proof of that truth or None) of the body at a parameter point."""
    k = kind(body)
    if k is None:
        return None, None
    _MEMO.clear()
    try:
        return DECIDERS[k](at(body, point))
    except (T.Undecidable, TypeError, IndexError, KeyError, ZeroDivisionError):
        return None, None


def body_witness(names: list[str], hf: list, hr: list, bf, br, ref_true: bool) -> dict | None:
    """The first point in both domains where the bodies differ and both sides are shown: {"point", "fresh",
    "ref", "proof_fresh", "proof_ref", "ref_from_statement"}, or {"python_only": ...} when only Python shows it."""
    tried, python_only = 0, None
    if not ref_true and kind(br) not in PROVABLE:
        return None            # neither side's truth can be shown in Lean here: no witness is possible
    for p in candidates(names, hf + hr):
        if not (holds(hf, p) and holds(hr, p)):
            continue
        tried += 1
        if tried > MAX_BODY_POINTS:
            break
        vf, pf = decide(bf, p)
        if vf is None:
            continue
        if vf is False and pf and ref_true:          # the reference body holds here: R says so (R is checked)
            return {"point": p, "fresh": False, "ref": True, "proof_fresh": pf, "proof_ref": None}
        vr, pr_ = decide(br, p)
        if vf is False and vr is not False:
            if pf and vr is True and pr_:
                return {"point": p, "fresh": False, "ref": True, "proof_fresh": pf, "proof_ref": pr_}
            python_only = python_only or {"point": p, "fresh": False, "why": "a side has no Lean proof"}
        if vf is True and vr is False:
            if pf and pr_:
                return {"point": p, "fresh": True, "ref": False, "proof_fresh": pf, "proof_ref": pr_}
            python_only = python_only or {"point": p, "fresh": True, "why": "a side has no Lean proof"}
    return {"python_only": python_only} if python_only else None


def body_obligation(name: str, names: list[str], hf: list, hr: list, bf, br, ref_stmt: str, nref_hyps: int,
                    w: dict):
    """`(R →) Dr0 ∧ Df0 ∧ X ∧ ¬ Y` with X the body that holds at the point and Y the one that fails."""
    p = w["point"]
    holds_b, fails_b = (br, bf) if w["ref"] else (bf, br)
    holds_proof = w["proof_ref"] if w["ref"] else w["proof_fresh"]
    fails_proof = w["proof_fresh"] if w["ref"] else w["proof_ref"]
    core = (f"({dom_text(hr, p)}) ∧ ({dom_text(hf, p)}) ∧ ({T.pr(at(holds_b, p))}) ∧ ¬ ({T.pr(at(fails_b, p))})")
    dom = f"norm_num [{S.SETMEM}]"
    if holds_proof is None:
        args = " ".join(f"({T.pr(T.num(p[n]))})" for n in names) + f" (by norm_num [{S.SETMEM}])" * nref_hyps
        third, stmt, intro = f"exact hR {args}", f"({ref_stmt}) → {core}", "intro hR\n"
    else:
        third, stmt, intro = None, core, ""
    lines = [intro + "refine ⟨?_, ?_, ?_, ?_⟩", f"· {dom}", f"· {dom}"]
    lines += _block(third or holds_proof) + _block(fails_proof)
    return name, stmt, "\n".join(lines)


def _block(proof: str) -> list[str]:
    ls = proof.split("\n")
    return ["· " + ls[0]] + ["  " + x for x in ls[1:]]
