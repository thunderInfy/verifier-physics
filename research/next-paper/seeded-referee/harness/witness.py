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


# ---------------------------------------------------------------- term witnesses (v2)

STATE_VECS = [[1, 2, 3, 5, 7], [Fraction(-1, 2), 3, -2, 1, 4], [2, 0, 1, 1, 3], [3, 1, 4, 1, 5], [0, 1, 0, 0, 0],
              [1, 1, 1, 1, 1], [Fraction(1, 3), 2, Fraction(5, 2), 0, 1]]
STATE_REALS = [Fraction(3), Fraction(1, 2), Fraction(-2), Fraction(5, 3), Fraction(1), Fraction(7, 4)]
MAX_TERM_POINTS = 6
PIN_VALUES = sorted({Fraction(n, d) for d in range(1, 13) for n in range(-48, 49)}, key=lambda v: (abs(v), v))


def fin_dim(ty) -> int | None:
    """n for a type `Fin n → ℝ` (printed `((Fin n) → ℝ)`), else None."""
    if ty is not None and ty[0] == "bin" and ty[1] == "→" and ty[2][0] == "app" and T.head(ty[2]) == "Fin" \
            and ty[2][2] and ty[2][2][0][0] == "num" and ty[3] == ("id", "ℝ"):
        return int(ty[2][2][0][1])
    return None


def state_envs(scope: tuple) -> list[dict] | None:
    """Exact assignments of the bound variables (vectors for `Fin n → ℝ`, rationals for ℝ), or None if a variable
    has another type (a grid size, a state of another shape)."""
    kinds = []
    for name, ty in scope:
        n = fin_dim(ty)
        if n is not None:
            kinds.append((name, n))
        elif ty is None or ty == ("id", "ℝ"):
            kinds.append((name, 0))
        else:
            return None
    out = []
    for s in range(max(len(STATE_VECS), len(STATE_REALS))):
        env = {}
        for j, (name, n) in enumerate(kinds):
            if n:
                vec = [Fraction(x) for x in STATE_VECS[(s + j) % len(STATE_VECS)]][:n]
                vec += [Fraction(1)] * (n - len(vec))
                env[name] = ("vec", vec)
            else:
                env[name] = ("num", STATE_REALS[(s + j) % len(STATE_REALS)])
        out.append(env)
    return out


def _callable(env: dict) -> dict:
    return {k: (lambda i, v=v[1]: v[int(i) % len(v)]) if v[0] == "vec" else v[1] for k, v in env.items()}


def inst(t, env: dict):
    """t with each bound variable replaced by its value: `w k` by the k-th entry, a real by its numeral. None if a
    vector variable occurs other than applied to a numeral."""
    k = t[0]
    if k == "id":
        v = env.get(t[1])
        if v is None:
            return t
        return T.num(v[1]) if v[0] == "num" else None
    if k == "num":
        return t
    if k == "app" and t[1][0] == "id" and t[1][1] in env and env[t[1][1]][0] == "vec":
        if len(t[2]) == 1 and t[2][0][0] == "num":
            vec = env[t[1][1]][1]
            return T.num(vec[int(t[2][0][1]) % len(vec)])
        return None
    if k == "bind":
        inner = {a: b for a, b in env.items() if a not in set(T.bound_names(t))}
        body = inst(t[3], inner)
        return None if body is None else ("bind", t[1], t[2], body)
    parts = []
    for x in t[1:]:
        if isinstance(x, tuple) and x and isinstance(x[0], str):
            y = inst(x, env)
            if y is None:
                return None
            parts.append(y)
        elif isinstance(x, tuple):
            ys = [inst(y, env) for y in x]
            if any(y is None for y in ys):
                return None
            parts.append(tuple(ys))
        else:
            parts.append(x)
    return (k,) + tuple(parts)


def leaf_values(leaf, point: dict, env: dict):
    """(fresh value, reference value) of a leaf at a parameter point and a state, or None (unusable point: a guard
    fails or a value is not exact)."""
    full = {**point, **_callable(env)}
    try:
        if not all(T.ev(g, full) is True for g in leaf.guards):
            return None
        a, b = T.ev(leaf.f, full), T.ev(leaf.r, full)
    except (T.Undecidable, TypeError, ZeroDivisionError, IndexError, KeyError):
        return None
    if not (isinstance(a, Fraction) and isinstance(b, Fraction)):
        return None
    return a, b


def differs(leaf, a, b) -> bool:
    return a != b and not (leaf.mode == "diff±" and a == -b)


def term_witness(names: list[str], dom: list, leaves: list, nonzero: bool = False) -> dict | None:
    """The first point of dom (a parameter point and a state) where a pair of leaves differs, and its Lean
    obligation `dom(p) ∧ guards ∧ f ≠ r` (and `f ≠ -r` for an = / ≠ difference); {"python_only": ...} when the
    difference cannot be written as a closed statement; None if none is found within MAX_TERM_POINTS points."""
    tried, python_only = 0, None
    for p in candidates(names, dom):
        if not holds(dom, p) or (nonzero and any(v == 0 for v in p.values())):
            continue
        tried += 1
        if tried > MAX_TERM_POINTS:
            break
        for li, leaf in enumerate(leaves):
            envs = state_envs(leaf.scope)
            if envs is None:
                continue
            for env in envs:
                v = leaf_values(leaf, p, env)
                if v is None or not differs(leaf, *v):
                    continue
                parts = [at(g, p) for g in leaf.guards]
                f, r = inst(at(leaf.f, p), env), inst(at(leaf.r, p), env)
                gs = [inst(g, env) for g in parts]
                if f is None or r is None or any(g is None for g in gs):
                    python_only = python_only or {"point": p, "leaf": li, "why": "the state cannot be written"}
                    continue
                conj = [dom_text(dom, p)] + [T.pr(g) for g in gs] + [f"{T.pr(f)} ≠ {T.pr(r)}"]
                if leaf.mode == "diff±":
                    conj.append(f"{T.pr(f)} ≠ -({T.pr(r)})")
                state = {k: [str(x) for x in val[1]] if val[0] == "vec" else str(val[1]) for k, val in env.items()}
                return {"point": p, "state": state, "leaf": li, "fresh_value": str(v[0]), "ref_value": str(v[1]),
                        "conjuncts": conj}
    return {"python_only": python_only} if python_only else None


def quantifier_pair(names: list[str], dom: list, leaves: list, budget: int = MAX_TERM_POINTS) -> dict | None:
    """PREREG-S section 7 step 2 (v3): for a fresh existential against a universal reference, two points of the
    reference's domain and one state at which a term of the reference (a leaf of `align(r, r, keep=True)`) takes
    different values (for an = / ≠ difference: different up to sign), with every guard of the leaf true at both
    points; its Lean obligation `Dom(p1) ∧ Dom(p2) ∧ guards ∧ T(p1) ≠ T(p2)`. None if no pair is found among the
    first `budget` points of the domain (the same candidates as every other witness)."""
    pts = [p for p in candidates(names, dom) if holds(dom, p)][:budget]
    for li, leaf in enumerate(leaves):
        for env in state_envs(leaf.scope) or []:
            seen = []
            for p in pts:
                v = leaf_values(leaf, p, env)
                if v is None:
                    continue
                for q, u in seen:
                    if not differs(leaf, u, v[1]):
                        continue
                    t1, t2 = inst(at(leaf.r, q), env), inst(at(leaf.r, p), env)
                    gs = [inst(at(g, x), env) for x in (q, p) for g in leaf.guards]
                    if t1 is None or t2 is None or any(g is None for g in gs):
                        continue
                    conj = [dom_text(dom, q), dom_text(dom, p)] + [T.pr(g) for g in gs] + \
                        [f"{T.pr(t1)} ≠ {T.pr(t2)}"]
                    if leaf.mode == "diff±":
                        conj.append(f"{T.pr(t1)} ≠ -({T.pr(t2)})")
                    state = {k: [str(x) for x in val[1]] if val[0] == "vec" else str(val[1]) for k, val in env.items()}
                    return {"points": [q, p], "state": state, "leaf": li, "values": [str(u), str(v[1])],
                            "conjuncts": conj}
                seen.append((p, v[1]))
    return None


def conj_obligation(name: str, conj: list[str]):
    """A closed conjunction of numeric facts, each by norm_num."""
    stmt = " ∧ ".join(f"({c})" for c in conj)
    if len(conj) == 1:
        return name, stmt, f"norm_num [{S.SETMEM}]"
    lines = ["refine ⟨" + ", ".join("?_" for _ in conj) + "⟩"] + [f"· norm_num [{S.SETMEM}]" for _ in conj]
    return name, stmt, "\n".join(lines)


def pin_point(s, ref, used: list[str]) -> dict | None:
    """For a concrete instance s (no parameter): the point of the reference's used parameters (one only) at which
    every aligned leaf of the reference equals the fresh one at the probe states, or None."""
    if len(used) != 1:
        return None
    try:
        leaves = S.align(s.body, ref.body)
    except S.StructureError:
        return None
    if not leaves:
        return None
    name = used[0]
    vals = [p[name] for p in candidates(ref.names, ref.hyps)] + PIN_VALUES
    seen = set()
    for v in vals:
        if v in seen:
            continue
        seen.add(v)
        ok, n = True, 0
        for leaf in leaves:
            for env in state_envs(leaf.scope) or []:
                got = leaf_values(leaf, {name: v}, env)
                if got is None:
                    continue
                n += 1
                if differs(leaf, *got):
                    ok = False
                    break
            if not ok:
                break
        if ok and n:
            return {name: v}
    return None


# ---------------------------------------------------------------- an overstrong statement: proved or refuted

def binder_text(names: list[str], kind: str) -> str:
    return f"{'∀' if kind == 'forall' else '∃'} ({' '.join(names)} : ℝ), " if names else ""


def _holds_lit(v, neg: bool) -> bool:
    return v is (False if neg else True)


def lit_proof(names: list[str], dom: list, body, neg: bool, quant: str, budget: int = 12) -> dict | None:
    """`∀ params, dom → L` or `∃ params, dom ∧ L` (L = body, or ¬ body if neg) with a proof the harness can write, or
    None. Existential: a point of dom where decide() settles L in Lean. Universal: every parameter pinned (`p = c`)
    and L settled at the point; or, for L = body, NonnegComb of an H linear in the stencil (its weights, by the
    battery), or an identity (intros, then the leaf battery)."""
    L = f"¬ ({T.pr(body)})" if neg else f"({T.pr(body)})"
    D = T.pr(T.conj(dom))
    if quant == "exists":
        tried = 0
        for p in candidates(names, dom):
            if not holds(dom, p):
                continue
            tried += 1
            if tried > budget:
                break
            v, proof = decide(body, p)
            if _holds_lit(v, neg) and proof:
                vals = [T.pr(T.num(p[n])) for n in names]
                head = "refine ⟨" + ", ".join(vals + ["?_", "?_"]) + "⟩"
                return {"point": p, "statement": f"{binder_text(names, 'exists')}({D}) ∧ {L}",
                        "proof": "\n".join([head, f"· norm_num [{S.SETMEM}]"] + _block(proof))}
        return None
    stmt = f"{binder_text(names, 'forall')}({D}) → {L}"
    pins = {}
    for h in dom:
        if h[0] == "bin" and h[1] == "=" and h[2][0] == "id" and h[2][1] in names and not T.free(h[3]):
            try:
                pins[h[2][1]] = Fraction(T.ev(h[3], {}))
            except (T.Undecidable, TypeError):
                pass
    head = [S.intro_line(names, "hd")] + S.destruct("hd", len(dom), "hr")
    if dom:
        head += [f"try simp only [{S.SETMEM}] at {' '.join(f'hr{i + 1}' for i in range(len(dom)))}",
                 "try casesm* _ ∧ _"]
    if names and set(pins) == set(names):
        v, proof = decide(body, pins)
        if _holds_lit(v, neg) and proof:
            return {"statement": stmt, "proof": "\n".join(head + ["subst_vars"] + proof.split("\n"))}
        return None
    if neg:
        return None
    ws = linear_weights(body)
    if ws is not None:
        close = ("first | (norm_num; done) | positivity | linarith | nlinarith | "
                 "(intro w; beta_reduce; ring1) | (intro w; beta_reduce; field_simp; ring1)")
        return {"statement": stmt, "proof": "\n".join(
            head + S.nonzero_lines(names)
            + [f"refine nonnegComb_of {' '.join('(' + T.pr(c) + ')' for c in ws)} ?_ ?_ ?_ ?_ ?_ ?_",
               f"all_goals {close}"])}
    if kind(body) == "identity":
        qs = T.bound_names(body)
        return {"statement": stmt, "proof": "\n".join(
            head + S.nonzero_lines(names) + [f"intro {' '.join(qs)}" + " _" * _arrows(body[3]), S.EQ])}
    return None


def telescoping_flux(ref_body) -> tuple[str, tuple] | None:
    """(revision 9 follow-up) The reference's numerical flux as the telescoping potential Φ of
    `conserves_of_telescoping`, read off the reference's Conserves increment, or None. lean_cert writes the
    increment `fun qm2 qm1 q0 qp1 qp2 => (u0 - c * (X - Y)) - u0`, X the flux at i + 1/2 (in qm1 q0 qp1 qp2) and Y
    the flux at i - 1/2. Φ is returned only when Y is X shifted one cell left (qm1 q0 qp1 qp2 -> qm2 qm1 q0 qp1,
    simultaneously) and X does not use qm2, so that the reference's own increment is Φ(qm1..qp2) - Φ(qm2..qp1) with
    Φ(b, c, d, e) = -(c * X[b, c, d, e]). Returns (Φ as a Lean lambda over the increment's state type, X)."""
    if kind(ref_body) != "Conserves" or len(ref_body[2]) != 2:
        return None
    g = ref_body[2][1]
    if g[0] != "bind" or g[1] != "fun" or len(g[2]) != 1:
        return None
    names, ty, _ = g[2][0]
    inner = g[3]
    if len(names) != 5 or ty is None or not (inner[0] == "bin" and inner[1] == "-"):
        return None
    upd, u0 = inner[2], inner[3]
    if not (upd[0] == "bin" and upd[1] == "-" and upd[2] == u0 and upd[3][0] == "bin" and upd[3][1] == "*"):
        return None
    c, diff = upd[3][2], upd[3][3]
    if not (diff[0] == "bin" and diff[1] == "-") or T.free(c) & set(names):
        return None
    X, Y = diff[2], diff[3]
    a, b, cc, d, e = names
    if a in T.free(X) or T.subst(X, {b: ("id", a), cc: ("id", b), d: ("id", cc), e: ("id", d)}) != Y:
        return None
    phi = ("bind", "fun", ((tuple(names[1:]), ty, "("),), ("neg", ("bin", "*", c, X)))
    return T.pr(phi), X


# The one fixed tactic of os_prove for a fresh `Conserves D g` (revision 9 follow-up): Φ_ref is the reference's
# numerical flux (telescoping_flux), in the reference's parameter names, which the fit gave the fresh statement too;
# the pointwise identity g a b c d e = Φ b c d e - Φ a b c d is closed by the EQ battery (MINMAX gate: EQ_SQRT when
# the flux prints Real.sqrt). Sound whatever Φ_ref is (a Lean proof of F); a wrong Φ_ref only fails to prove.
TELESCOPE_LEMMA = "conserves_of_telescoping"


def conserves_proof(names: list[str], dom: list, body, ref_body) -> dict | None:
    """`∀ params, dom → Conserves D g` (the fresh literal, not negated) with the telescoping proof, or None (the
    fresh body is not a Conserves, or the reference gives no Φ)."""
    if kind(body) != "Conserves":
        return None
    phi = telescoping_flux(ref_body)
    if phi is None:
        return None
    text, X = phi
    head = [S.intro_line(names, "hd")] + S.destruct("hd", len(dom), "hr")
    if dom:
        head += [f"try simp only [{S.SETMEM}] at {' '.join(f'hr{i + 1}' for i in range(len(dom)))}",
                 "try casesm* _ ∧ _"]
    return {"statement": forall_statement(names, dom, body), "route": TELESCOPE_LEMMA, "phi": text,
            "proof": "\n".join(head + S.nonzero_lines(names)
                               + [f"exact {TELESCOPE_LEMMA} {text} (by intros; {S.eq_for(X)})"])}


def common_point(names: list[str], hf: list, hr: list, leaves: list, nonzero: bool = False) -> dict | None:
    """A parameter point in both domains where every aligned leaf pair agrees at the probe states (Python), for a
    universal fresh statement against an existential reference (PREREG-S section 7, step 2), and (v4) for the
    polarity certificate (equiv.polarity_items; nonzero: every parameter nonzero, as term_witness's, for a pole
    unit)."""
    for p in candidates(names, hf + hr):
        if not (holds(hf, p) and holds(hr, p)) or (nonzero and any(v == 0 for v in p.values())):
            continue
        ok = True
        for leaf in leaves:
            for env in state_envs(leaf.scope) or []:
                v = leaf_values(leaf, p, env)
                if v is not None and differs(leaf, *v):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            return p
    return None


def forall_statement(names: list[str], dom: list, body) -> str:
    return f"{binder_text(names, 'forall')}({T.pr(T.conj(dom))}) → ({T.pr(body)})"


def linear_weights(body):
    """For `NonnegComb (fun w => H)` with H linear in w: the five weights H(unit k) as terms in the parameters,
    or None."""
    if kind(body) != "NonnegComb":
        return None
    fn = body[2][0]
    if fn[0] != "bind" or fn[1] != "fun" or len(T.bound_names(fn)) != 1:
        return None
    w = T.bound_names(fn)[0]
    h = fn[3]
    ws = [inst(h, {w: ("vec", [Fraction(int(j == k)) for j in range(5)])}) for k in range(5)]
    if any(x is None for x in ws):
        return None
    others = T.free(h) - {w} - S.CONSTANTS
    for val in (Fraction(3, 7), Fraction(-5, 3)):
        env = {n: val for n in others}
        for vec in STATE_VECS[:3]:
            vv = [Fraction(x) for x in vec]
            try:
                lhs = T.ev(h, {**env, w: lambda i, v=vv: v[int(i) % 5]})
                rhs = sum(T.ev(c, env) * x for c, x in zip(ws, vv))
            except (T.Undecidable, TypeError, ZeroDivisionError):
                return None
            if lhs != rhs:
                return None
    return ws
