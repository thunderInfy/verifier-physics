"""Seeded mutants of the G1-enc certificate statements, and the bundles b1..b4 that carry them.

Usage:
  uv run python research/next-paper/g1enc-referee/mutate.py            # pool -> equality checks -> Lean -> select
                                                                       # -> write v2/bundles/b1..b4, mutants/*.json
  uv run python research/next-paper/g1enc-referee/mutate.py --check    # rebuild everything in memory, using the
                                                                       # recorded Lean results (mutants/elab.json),
                                                                       # and exit 1 if any written file differs

How a mutant is made. Each unit's statement is the writer's template filled with named pieces (D, J, Ld, cs, Phi, P,
R, n, hi, p, ctx; build_v2.compose, checked against the writer on every original). An operator changes ONE piece:
it parses the piece's Lean text into a term, changes the term, and prints it back with the writer's printer (the
parser/printer round-trips every original piece byte for byte). The statement is then re-composed from the pieces,
so every copy of the piece inside part 1 changes together, and parts 2-4 are re-rendered from the same pieces by
build_v2.render. Nothing is edited by hand. For order claims whose map, J or p changes, R is recomputed from the
mutated terms (the writer's own polynomial printer, checked to reproduce every original R); if the mutated drift has
no polynomial h^(p+1) remainder, R is kept and the key says so (that statement is then false).

Operators (CLASS: hyp = narrows D / adds a hypothesis: possibly a true theorem of a weaker claim;
claim = a different claim):
  a  `<` -> `≤` (widens D) or the atom reversed (a < b -> b < a)                 claim
  b  drop one atom of D                                                          claim
  c  change one rational literal of J / Ld / cs / Phi / P                        claim
  d  swap two variable indices inside J / Ld / one Phi component / one P rhs     claim
  e  change one `powi` exponent (by +-1, never to 0) in J / Ld / cs / Phi / P    claim
  f  one `.add` <-> `.sub` in J / Ld / cs / Phi / P                              claim
  g  a kernel assignment writes another state index; two Phi components swap
     places; or the order p -> p +- 1 (not on units whose R is 0)                claim
  h  a literal bound of D moved by 1: narrower (hyp) or wider (claim)            hyp / claim
  i  one atom added to D (`0 < v` for a state / level-0 / parameter symbol not
     already bounded, or `h < 1`)                                                hyp

Equality (reject as "equal") and difference ("different", kept) are decided as follows; if neither can be shown,
the candidate is dropped as "undecided", never kept as different:
  D        equal if the atoms are the same set up to sympy simplification; different if a sampled point lies in
           exactly one of D, D' (exact rational arithmetic; values with square roots at 100 digits, margin 1e-50).
  J        equal if sympy shows J' = a J + b (same claim); different if sampled points show J' is not affine in J.
  Ld       equal if the DEL expressions are proportional by a constant (sympy); different if a point solves the
           original DEL (linear solve in the level-2 variables) and not the mutated one, or the other way round.
  cs       as Ld, on the laws lhs - rhs.
  Phi / P  equal if sympy shows the composed maps agree; different if a sampled point in D maps differently.
  p        different (another integer); units with R = 0 are not mutated in p.
Every candidate that survives is elaborated by Lean (`def ... : Prop := <statement>` in a file importing the real
PhysVerify modules); one that does not elaborate is rejected as "does-not-elaborate".
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import random
import re
import subprocess
import sys
import time
from fractions import Fraction
from pathlib import Path

import mpmath as mp
import sympy as sp

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
MUT = HERE / "mutants"
LEAN_DIR = ROOT / "lean"
SEED = 20261213
SITES_PER_VARIANT = 2
mp.mp.dps = 100
EPS = mp.mpf("1e-50")


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


B = _load("g1enc_build_v2", HERE / "build_v2.py")


def sha(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


# ---------------------------------------------------------------- terms: parse and print the writer's Lean text

class Amb(Exception):
    """A value or comparison too close to call (or outside what the evaluator handles)."""


_RAT = re.compile(r"\((-?\d+) : ℚ\)|\(\((-?\d+) : ℚ\) / (\d+)\)")


def rat_text(q: Fraction) -> str:
    return f"({q.numerator} : ℚ)" if q.denominator == 1 else f"(({q.numerator} : ℚ) / {q.denominator})"


def parse_expr(s: str, i: int = 0):
    if s.startswith(".pi", i):
        return ("pi",), i + 3
    m = re.compile(r"\(\.([a-z]+) ").match(s, i)
    if not m:
        raise ValueError(f"no Expr at {s[i:i + 30]!r}")
    op, i = m.group(1), m.end()
    if op == "var":
        m = re.compile(r"(\d+)\)").match(s, i)
        return ("var", int(m.group(1))), m.end()
    if op == "lit":
        m = _RAT.match(s, i)
        q = Fraction(int(m.group(1))) if m.group(1) else Fraction(int(m.group(2)), int(m.group(3)))
        assert s[m.end()] == ")"
        return ("lit", q), m.end() + 1
    if op in ("neg", "sqrt"):
        a, i = parse_expr(s, i)
        assert s[i] == ")"
        return (op, a), i + 1
    if op in ("add", "sub", "mul", "div"):
        a, i = parse_expr(s, i)
        assert s[i] == " "
        b, i = parse_expr(s, i + 1)
        assert s[i] == ")"
        return (op, a, b), i + 1
    if op == "powi":
        a, i = parse_expr(s, i)
        m = re.compile(r" \((-?\d+)\)\)").match(s, i)
        return ("powi", a, int(m.group(1))), m.end()
    if op == "rpow":
        a, i = parse_expr(s, i)
        m = _RAT.match(s, i + 1)
        q = Fraction(int(m.group(1))) if m.group(1) else Fraction(int(m.group(2)), int(m.group(3)))
        return ("rpow", a, q), m.end() + 1
    if op == "app":
        m = re.compile(r"\.([a-z]+) ").match(s, i)
        a, j = parse_expr(s, m.end())
        return ("app", m.group(1), a), j + 1
    raise ValueError(op)


def text(n) -> str:
    t = n[0]
    if t == "var":
        return f"(.var {n[1]})"
    if t == "lit":
        return f"(.lit {rat_text(n[1])})"
    if t == "pi":
        return ".pi"
    if t in ("neg", "sqrt"):
        return f"(.{t} {text(n[1])})"
    if t in ("add", "sub", "mul", "div"):
        return f"(.{t} {text(n[1])} {text(n[2])})"
    if t == "powi":
        return f"(.powi {text(n[1])} ({n[2]}))"
    if t == "rpow":
        return f"(.rpow {text(n[1])} {rat_text(n[2])})"
    if t == "app":
        return f"(.app .{n[1]} {text(n[2])})"
    raise ValueError(t)


def parse_full(s: str):
    n, i = parse_expr(s, 0)
    assert i == len(s), (s[i:i + 40])
    return n


D_HEAD, D_ATOM = "(fun env : ℕ → ℝ => ", re.compile(r"Expr\.eval env ")
OPS = (" < ", " ≤ ", " ≠ ")


def parse_D(s: str) -> list:
    assert s.startswith(D_HEAD) and s.endswith(")")
    i, atoms = len(D_HEAD), []
    while True:
        assert s.startswith("Expr.eval env ", i)
        a, i = parse_expr(s, i + len("Expr.eval env "))
        op = next(o for o in OPS if s.startswith(o, i))
        i += len(op)
        assert s.startswith("Expr.eval env ", i)
        b, i = parse_expr(s, i + len("Expr.eval env "))
        atoms.append((a, op.strip(), b))
        if s.startswith(" ∧ ", i):
            i += 3
            continue
        assert i == len(s) - 1
        return atoms


def text_D(atoms) -> str:
    return D_HEAD + " ∧ ".join(f"Expr.eval env {text(a)} {op} Expr.eval env {text(b)}" for a, op, b in atoms) + ")"


def parse_list(s: str, head: str, tail: str, item):
    assert s.startswith(head) and s.endswith(tail), s[:40]
    i, out = len(head), []
    end = len(s) - len(tail)
    while i < end:
        x, i = item(s, i)
        out.append(x)
        if s.startswith(", ", i):
            i += 2
    assert i == end
    return out


def _prog_item(s, i):
    m = re.compile(r"\((\d+), ").match(s, i)
    e, j = parse_expr(s, m.end())
    assert s[j] == ")"
    return (int(m.group(1)), e), j + 1


def _law_item(s, i):
    assert s.startswith("(⟨", i)
    a, i = parse_expr(s, i + 2)
    assert s.startswith(", ", i)
    b, i = parse_expr(s, i + 2)
    assert s.startswith("⟩ : Law)", i)
    return (a, b), i + len("⟩ : Law)")


def parse_piece(k: str, s: str):
    if k in ("J", "Ld", "R"):
        return parse_full(s)
    if k == "D":
        return parse_D(s)
    if k == "Phi":
        return parse_list(s, "([", "] : List Expr)", parse_expr)
    if k == "P":
        return parse_list(s, "([", "] : Prog)", _prog_item)
    if k == "cs":
        return parse_list(s, "[", "]", _law_item)
    if k in ("n", "hi", "p"):
        return int(s)
    return s                                      # ctx: never mutated


def text_piece(k: str, v) -> str:
    if k in ("J", "Ld", "R"):
        return text(v)
    if k == "D":
        return text_D(v)
    if k == "Phi":
        return "([" + ", ".join(text(e) for e in v) + "] : List Expr)"
    if k == "P":
        return "([" + ", ".join(f"({x}, {text(e)})" for x, e in v) + "] : Prog)"
    if k == "cs":
        return "[" + ", ".join(f"(⟨{text(a)}, {text(b)}⟩ : Law)" for a, b in v) + "]"
    return str(v)


# ---------------------------------------------------------------- tree helpers

def nodes(n, path=()):
    yield path, n
    if n[0] in ("neg", "sqrt"):
        yield from nodes(n[1], path + (1,))
    elif n[0] in ("add", "sub", "mul", "div"):
        yield from nodes(n[1], path + (1,))
        yield from nodes(n[2], path + (2,))
    elif n[0] in ("powi", "rpow"):
        yield from nodes(n[1], path + (1,))
    elif n[0] == "app":
        yield from nodes(n[2], path + (2,))


def get(n, path):
    for k in path:
        n = n[k]
    return n


def put(n, path, new):
    if not path:
        return new
    k = path[0]
    lst = list(n)
    lst[k] = put(n[k], path[1:], new)
    return tuple(lst)


def var_set(n) -> set[int]:
    return {x[1] for _, x in nodes(n) if x[0] == "var"}


def rename(n, f):
    if n[0] == "var":
        return ("var", f(n[1]))
    if n[0] in ("lit", "pi"):
        return n
    if n[0] == "app":
        return ("app", n[1], rename(n[2], f))
    if n[0] in ("powi", "rpow"):
        return (n[0], rename(n[1], f), n[2])
    return (n[0],) + tuple(rename(x, f) for x in n[1:])


# ---------------------------------------------------------------- semantics: sympy and exact / 100-digit evaluation

V = [sp.Symbol(f"v{i}", real=True) for i in range(64)]


def sym(n):
    t = n[0]
    if t == "var":
        return V[n[1]]
    if t == "lit":
        return sp.Rational(n[1].numerator, n[1].denominator)
    if t == "pi":
        return sp.pi
    if t == "neg":
        return -sym(n[1])
    if t == "sqrt":
        return sp.sqrt(sym(n[1]))
    if t in ("add", "sub", "mul", "div"):
        a, b = sym(n[1]), sym(n[2])
        return {"add": a + b, "sub": a - b, "mul": a * b, "div": a / b}[t]
    if t == "powi":
        return sym(n[1]) ** n[2]
    if t == "rpow":
        return sym(n[1]) ** sp.Rational(n[2].numerator, n[2].denominator)
    if t == "app":
        return getattr(sp, n[1])(sym(n[2]))
    raise ValueError(t)


def _isz(x) -> bool:
    if isinstance(x, Fraction):
        return x == 0
    if abs(x) < EPS:
        raise Amb("near zero")
    return False


def _m(x):
    return mp.mpf(x.numerator) / x.denominator if isinstance(x, Fraction) else x


def ev(n, env):
    """Expr.eval with Lean's junk values (x / 0 = 0, sqrt of a negative = 0, 0^-k = 0); exact while rational."""
    t = n[0]
    if t == "var":
        return env.get(n[1], Fraction(0))
    if t == "lit":
        return n[1]
    if t == "pi":
        return +mp.pi
    if t == "neg":
        return -ev(n[1], env)
    if t in ("add", "sub", "mul"):
        a, b = ev(n[1], env), ev(n[2], env)
        if not (isinstance(a, Fraction) and isinstance(b, Fraction)):
            a, b = _m(a), _m(b)
        return a + b if t == "add" else a - b if t == "sub" else a * b
    if t == "div":
        a, b = ev(n[1], env), ev(n[2], env)
        if _isz(b):
            return Fraction(0)
        if isinstance(a, Fraction) and isinstance(b, Fraction):
            return a / b
        return _m(a) / _m(b)
    if t == "powi":
        a = ev(n[1], env)
        if n[2] < 0 and _isz(a):
            return Fraction(0)
        return a ** n[2]
    if t == "sqrt":
        a = ev(n[1], env)
        if isinstance(a, Fraction):
            if a <= 0:
                return Fraction(0)
            r = Fraction(_isqrt(a.numerator), _isqrt(a.denominator))
            return r if r * r == a else mp.sqrt(_m(a))
        if a < -EPS:
            return Fraction(0)
        if a < EPS:
            raise Amb("sqrt near 0")
        return mp.sqrt(a)
    raise Amb(f"no evaluator for {t}")


def _isqrt(k: int) -> int:
    import math
    return math.isqrt(k)


def cmp(a, b) -> int:
    if isinstance(a, Fraction) and isinstance(b, Fraction):
        return (a > b) - (a < b)
    d = _m(a) - _m(b)
    if abs(d) < EPS:
        raise Amb("comparison too close")
    return 1 if d > 0 else -1


def in_D(atoms, env) -> bool:
    for a, op, b in atoms:
        c = cmp(ev(a, env), ev(b, env))
        if (op == "<" and c >= 0) or (op == "≤" and c > 0) or (op == "≠" and c == 0):
            return False
    return True


VALUES = [Fraction(x) for x in ("1", "2", "3", "1/2", "1/3", "5/2", "3/2", "0", "-1", "-2", "-1/2", "-3/2")]


def sample(u, rng):
    return {i: rng.choice(VALUES) for i, _, _ in u["layout"]}


def points(u, rng, D, n=4000, want=60):
    """Up to `want` sampled points inside D (exactly decidable ones only)."""
    out = []
    for _ in range(n):
        env = sample(u, rng)
        try:
            if in_D(D, env):
                out.append(env)
        except Amb:
            continue
        if len(out) >= want:
            break
    return out


def step(u, t, env):
    """One step of the map (updateStep Phi or exec P) on an environment."""
    out = dict(env)
    if "Phi" in t:
        vals = [ev(e, env) for e in t["Phi"]]
        for i, x in enumerate(vals):
            out[i] = x
    else:
        for x, e in t["P"]:
            out[x] = ev(e, out)
    return out


def neq(a, b) -> bool:
    return cmp(a, b) != 0


# ---------------------------------------------------------------- decisions

def decide(u, t0, t1, piece, rng) -> tuple[str, str]:
    """('equal' | 'different' | 'undecided', detail) for the changed piece."""
    if text_piece(piece, t0[piece]) == text_piece(piece, t1[piece]):
        return "equal", "same text"
    if piece == "p":
        return "different", f"p {t0['p']} -> {t1['p']}"
    if piece == "D":
        return decide_D(u, t0["D"], t1["D"], rng)
    if piece == "J":
        return decide_affine(u, t0, t0["J"], t1["J"], rng, "J")
    if piece in ("Phi", "P"):
        return decide_map(u, t0, t1, rng)
    if piece == "Ld":
        f0, f1 = del_exprs(u, t0["Ld"]), del_exprs(u, t1["Ld"])
        return decide_system(u, t0, f0, f1, rng, "DEL(Ld)")
    if piece == "cs":
        f0 = [sym(a) - sym(b) for a, b in t0["cs"]]
        f1 = [sym(a) - sym(b) for a, b in t1["cs"]]
        return decide_system(u, t0, f0, f1, rng, "cs")
    raise ValueError(piece)


def _atom_key(a, op, b):
    d = sp.simplify(sym(b) - sym(a))
    return (op, d) if op != "≠" else ("≠", frozenset({d, -d}))


def decide_D(u, D0, D1, rng):
    try:
        if {_atom_key(*x) for x in D0} == {_atom_key(*x) for x in D1}:
            return "equal", "same atoms up to simplification"
    except Exception:
        pass
    for _ in range(6000):
        env = sample(u, rng)
        try:
            a, b = in_D(D0, env), in_D(D1, env)
        except Amb:
            continue
        if a != b:
            return "different", f"point {'in D only' if a else 'in D2 only'}: {_env_text(u, env)}"
    return "undecided", "no point found in exactly one of D, D2"


def _env_text(u, env):
    names = {i: s for i, s, _ in u["layout"]}
    return ", ".join(f"{names[i]}={env[i]}" for i in sorted(env))


def decide_affine(u, t0, A, B, rng, what):
    """B = a A + b for constants a, b? (conservation of A and of B are then the same claim)."""
    pts = points(u, rng, t0["D"])
    vals = []
    for env in pts:
        try:
            vals.append((ev(A, env), ev(B, env), env))
        except Amb:
            continue
    if len(vals) < 3:
        return "undecided", f"fewer than 3 usable points in D for {what}"
    base = vals[0]
    other = next((v for v in vals[1:] if neq(v[0], base[0])), None)
    if other is None:
        if any(neq(v[1], base[1]) for v in vals):
            return "different", f"{what} constant on the sample, {what}' not"
        return "undecided", f"{what} and {what}' constant on the sample"
    exact = all(isinstance(x, Fraction) for x in (base[0], base[1], other[0], other[1]))
    if exact:
        a = (other[1] - base[1]) / (other[0] - base[0])
        b = base[1] - a * base[0]
    else:
        a = (_m(other[1]) - _m(base[1])) / (_m(other[0]) - _m(base[0]))
        b = _m(base[1]) - a * _m(base[0])
    for v in vals[2:]:
        r = _m(v[1]) - (_m(a) * _m(v[0]) + _m(b))
        if abs(r) > mp.mpf("1e-40"):
            return "different", f"{what}' is not affine in {what} (3 points, e.g. {_env_text(u, v[2])})"
    if exact:
        ra, rb = sp.Rational(a.numerator, a.denominator), sp.Rational(b.numerator, b.denominator)
    else:
        ra, rb = sp.nsimplify(float(a), rational=True), sp.nsimplify(float(b), rational=True)
    if sp.simplify(sym(B) - ra * sym(A) - rb) == 0:
        return "equal", f"{what}' = {ra}*{what} + {rb}"
    return "undecided", f"{what}' fits a*{what}+b on the sample but sympy cannot show it"


def decide_map(u, t0, t1, rng):
    n = t0["n"]
    for env in points(u, rng, t0["D"]):
        try:
            a, b = step(u, t0, env), step(u, t1, env)
            if any(neq(a[i], b[i]) for i in range(n)):
                return "different", f"maps differ at {_env_text(u, env)}"
        except Amb:
            continue
    m0, m1 = sym_step(t0), sym_step(t1)
    if all(sp.simplify(m0[i] - m1[i]) == 0 for i in range(n)):
        return "equal", "composed maps agree (sympy)"
    return "undecided", "no differing point found and sympy cannot show the maps equal"


def sym_step(t) -> list:
    n = t["n"]
    if "Phi" in t:
        return [sym(e) for e in t["Phi"]]
    cur = {V[i]: V[i] for i in range(64)}
    for x, e in t["P"]:
        cur[V[x]] = sym(e).xreplace(cur)
    return [cur[V[i]] for i in range(n)]


def del_exprs(u, Ld) -> list:
    n = u["pieces_parsed"]["n"]
    L = sym(Ld)
    shift = {V[j]: V[j + n] for j in range(2 * n)}
    return [sp.diff(L, V[n + k]) + sp.diff(L, V[k]).xreplace(shift) for k in range(n)]


def decide_system(u, t0, f0, f1, rng, what):
    """Two systems of equations in the level-2 variables (DEL or the claimed laws): equal if each mutated equation is
    a constant multiple of the original one; different if a point (in D) solves one system and not the other."""
    n = t0["n"]
    lvl2 = [V[2 * n + k] for k in range(n)]
    try:
        ratios = [sp.simplify(b / a) for a, b in zip(f0, f1)]
        if len(f0) == len(f1) and all(r.is_number and r != 0 for r in ratios):
            return "equal", f"{what}: equations proportional ({ratios})"
    except Exception:
        pass
    z0, z1 = all(sp.simplify(f) == 0 for f in f0), all(sp.simplify(f) == 0 for f in f1)
    if z0 != z1:                                  # one system holds everywhere: any point of D failing the other
        live, side = (f1, "mutated") if z0 else (f0, "original")
        for env in points(u, rng, t0["D"], want=20):
            vals = [f.xreplace({V[i]: sp.Rational(v.numerator, v.denominator) for i, v in env.items()}) for f in live]
            if all(v.is_number and v.is_finite for v in vals) and any(abs(sp.N(v, 60)) > sp.Float("1e-40", 60)
                                                                       for v in vals):
                return "different", (f"{what}: the {'original' if z1 else 'mutated'} system holds identically, the "
                                     f"{side} one fails at a point in D: {_env_text(u, env)}")
    others = [i for i, _, _ in u["layout"] if not (2 * n <= i < 3 * n)]
    for _ in range(80):
        base = {i: rng.choice(VALUES) for i in others}
        subs = {V[i]: sp.Rational(base[i].numerator, base[i].denominator) for i in others}
        for fa, fb in ((f0, f1), (f1, f0)):
            eqs = [sp.expand(f.xreplace(subs)) for f in fa]
            try:
                sol = sp.solve(eqs, lvl2, dict=True)
            except Exception:
                continue
            if len(sol) != 1:
                continue
            free = {x: sp.Rational(str(rng.choice(VALUES))) for x in lvl2 if x not in sol[0]}
            vals2 = {x: (sol[0][x].xreplace(free) if x in sol[0] else free[x]) for x in lvl2}
            if not all(v.is_Rational for v in vals2.values()):
                continue
            env = dict(base)
            env.update({2 * n + k: Fraction(int(sp.numer(vals2[lvl2[k]])), int(sp.denom(vals2[lvl2[k]])))
                        for k in range(n)})
            try:
                if not in_D(t0["D"], env):
                    continue
            except Amb:
                continue
            fullsubs = {V[i]: sp.Rational(v.numerator, v.denominator) for i, v in env.items()}
            vals = [f.xreplace(fullsubs) for f in fb]
            if not all(v.is_number and v.is_finite for v in vals):
                continue
            if any(abs(sp.N(v, 60)) > sp.Float("1e-40", 60) for v in vals):
                side = "original" if fa is f0 else "mutated"
                return "different", f"{what}: a point in D solves the {side} system only: {_env_text(u, env)}"
    return "undecided", f"{what}: no point found that solves exactly one system"


# ---------------------------------------------------------------- R for order claims

def regen_R(u, t) -> str | None:
    """The writer's R for the (possibly mutated) map, J and p: J(F z) - J(z) = h^(p+1) R with R a polynomial, printed
    by the writer's own poly_expr / to_lean; None if there is no such R."""
    from physverify import variational as VV
    from physverify.expr import to_lean
    n, hi, p = t["n"], t["hi"], t["p"]
    F = sym_step(t)
    J = sym(t["J"])
    drift = sp.expand(J.xreplace({V[i]: F[i] for i in range(n)}) - J)
    names = {i: s for i, s, _ in u["layout"]}
    used = sorted(drift.free_symbols, key=lambda s: int(s.name[1:]))
    if drift == 0:
        return to_lean(VV.poly_expr({}), u["I"].index())
    if not drift.is_polynomial(*used):
        return None
    h = V[hi]
    poly = sp.Poly(drift, *used)
    out = {}
    for monom, coef in poly.terms():
        e_h = dict(zip(used, monom)).get(h, 0)
        if e_h < p + 1:
            return None
        m = []
        for s, e in zip(used, monom):
            e = e - (p + 1) if s == h else e
            if e:
                m.append((names[int(s.name[1:])], e))
        out[tuple(sorted(m))] = Fraction(int(sp.numer(coef)), int(sp.denom(coef)))
    return to_lean(VV.poly_expr(out), u["I"].index())


# ---------------------------------------------------------------- operators

OP_NAME = {"a": "strictness or direction of a D atom", "b": "drop a D atom", "c": "perturb a rational literal",
           "d": "swap two variable indices", "e": "change a powi exponent", "f": "add <-> sub",
           "g": "update target, component order or order p", "h": "move a domain bound", "i": "add a D atom"}
EXPR_PIECES = ("J", "Ld", "cs", "Phi", "P")


def expr_slots(t):
    """(piece, component, getter, setter) for every expression slot an expression operator may touch."""
    out = []
    for k in ("J", "Ld"):
        if k in t:
            out.append((k, None, lambda t, k=k: t[k], lambda t, v, k=k: {**t, k: v}))
    if "cs" in t:
        for j in range(len(t["cs"])):
            for side in (0, 1):
                def g(t, j=j, side=side):
                    return t["cs"][j][side]

                def s(t, v, j=j, side=side):
                    cs = [list(x) for x in t["cs"]]
                    cs[j][side] = v
                    return {**t, "cs": [tuple(x) for x in cs]}
                out.append(("cs", f"law {j} {'lhs' if side == 0 else 'rhs'}", g, s))
    if "Phi" in t:
        for j in range(len(t["Phi"])):
            out.append(("Phi", f"component {j}", lambda t, j=j: t["Phi"][j],
                        lambda t, v, j=j: {**t, "Phi": t["Phi"][:j] + [v] + t["Phi"][j + 1:]}))
    if "P" in t:
        for j in range(len(t["P"])):
            out.append(("P", f"assignment {j}", lambda t, j=j: t["P"][j][1],
                        lambda t, v, j=j: {**t, "P": t["P"][:j] + [(t["P"][j][0], v)] + t["P"][j + 1:]}))
    return out


def dec(u, n) -> str:
    names = {i: s for i, s, _ in u["layout"]}
    return B.stage.decode_all(text(n), names)


def dec_atom(u, a):
    return f"{dec(u, a[0])} {a[1]} {dec(u, a[2])}"


def short(s: str, k: int = 220) -> str:
    return s if len(s) <= k else s[:k] + "…"


def candidates(u, rng) -> list[dict]:
    """All operator instances on one unit, up to SITES_PER_VARIANT per (operator, variant), chosen by rng."""
    t = u["pieces_parsed"]
    names = {i: s for i, s, _ in u["layout"]}
    groups: dict[tuple, list] = {}

    def add(op, variant, cls, piece, new_t, diff):
        groups.setdefault((op, variant), []).append({"op": op, "variant": variant, "class": cls, "piece": piece,
                                                      "t": new_t, "diff": diff})
    D = t["D"]
    for k, (a, op, b) in enumerate(D):
        if op == "<":
            add("a", "non-strict", "claim", "D", {**t, "D": D[:k] + [(a, "≤", b)] + D[k + 1:]},
                f"D atom {k}: {dec_atom(u, (a, op, b))} -> {dec_atom(u, (a, '≤', b))}")
            add("a", "reversed", "claim", "D", {**t, "D": D[:k] + [(b, "<", a)] + D[k + 1:]},
                f"D atom {k}: {dec_atom(u, (a, op, b))} -> {dec_atom(u, (b, '<', a))}")
        if len(D) >= 2:
            add("b", "drop", "claim", "D", {**t, "D": D[:k] + D[k + 1:]}, f"D atom {k} dropped: {dec_atom(u, D[k])}")
        if op in ("<", "≤") and (a[0] == "lit" or b[0] == "lit"):
            lit_left = a[0] == "lit"
            c = (a if lit_left else b)[1]
            for variant, cls, delta in (("narrow", "hyp", 1 if lit_left else -1), ("widen", "claim", -1 if lit_left else 1)):
                new = ("lit", c + delta)
                atom = (new, op, b) if lit_left else (a, op, new)
                add("h", variant, cls, "D", {**t, "D": D[:k] + [atom] + D[k + 1:]},
                    f"D atom {k}: {dec_atom(u, D[k])} -> {dec_atom(u, atom)}")
    # (i) add an atom
    zero, one = ("lit", Fraction(0)), ("lit", Fraction(1))
    bounded = {x[2][1] for x in D if x[0] == zero and x[1] == "<" and x[2][0] == "var"}
    hi = u["I"].index()["h"]
    n = t["n"]
    temps = set(getattr(u["I"], "temps", []))
    base = 3 * n if u["is_var"] else n
    cand_vars = list(range(n)) + [i for i, s, _ in u["layout"] if i >= base and s != "h" and s not in temps]
    new_atoms = [(zero, "<", ("var", v)) for v in cand_vars if v not in bounded] + [(("var", hi), "<", one)]
    for atom in new_atoms:
        pos = rng.randrange(len(D) + 1)
        add("i", "add", "hyp", "D", {**t, "D": D[:pos] + [atom] + D[pos:]},
            f"D: atom {dec_atom(u, atom)} added at position {pos}")
    # expression operators
    for piece, comp, g, s in expr_slots(t):
        e = g(t)
        where = piece + (f" {comp}" if comp else "")
        for path, x in nodes(e):
            if x[0] == "lit":
                q = x[1]
                choices = [v for v in (q + 1, 2 * q, q / 2, q - 1) if v not in (q, 0)]
                newq = rng.choice(choices)
                parent = path[:-1] if path else path
                new_e = put(e, path, ("lit", newq))
                add("c", "lit", "claim", piece, s(t, new_e),
                    f"{where}: {short(dec(u, get(e, parent)))} -> {short(dec(u, get(new_e, parent)))}")
            if x[0] == "powi":
                newk = rng.choice([k for k in (x[2] + 1, x[2] - 1) if k != 0])
                new_e = put(e, path, ("powi", x[1], newk))
                add("e", "powi", "claim", piece, s(t, new_e), f"{where}: {short(dec(u, x))} -> {short(dec(u, get(new_e, path)))}")
            if x[0] in ("add", "sub"):
                y = ("sub" if x[0] == "add" else "add",) + x[1:]
                new_e = put(e, path, y)
                add("f", x[0] + "->" + y[0], "claim", piece, s(t, new_e), f"{where}: {short(dec(u, x))} -> {short(dec(u, y))}")
        if piece != "cs":
            vs = sorted(var_set(e))
            for i in range(len(vs)):
                for j in range(i + 1, len(vs)):
                    a_, b_ = vs[i], vs[j]
                    new_e = rename(e, lambda v, a_=a_, b_=b_: b_ if v == a_ else a_ if v == b_ else v)
                    add("d", "swap", "claim", piece, s(t, new_e),
                        f"{where}: indices {a_} ({names[a_]}) and {b_} ({names[b_]}) swapped: "
                        f"{short(dec(u, e), 160)} -> {short(dec(u, new_e), 160)}")
    # (g)
    if "P" in t:
        for j, (x, e) in enumerate(t["P"]):
            for y in range(n):
                if y != x:
                    P = t["P"][:j] + [(y, e)] + t["P"][j + 1:]
                    add("g", "target", "claim", "P", {**t, "P": P},
                        f"P assignment {j}: target {x} ({names[x]}) -> {y} ({names[y]})")
    if "Phi" in t and len(t["Phi"]) >= 2:
        for i in range(len(t["Phi"])):
            for j in range(i + 1, len(t["Phi"])):
                Phi = list(t["Phi"])
                Phi[i], Phi[j] = Phi[j], Phi[i]
                add("g", "components", "claim", "Phi", {**t, "Phi": Phi},
                    f"Phi components {i} ({names[i]}) and {j} ({names[j]}) swapped")
    if "p" in t and text(t["R"]) != text(("lit", Fraction(0))):
        for q in (t["p"] + 1, t["p"] - 1):
            if q >= 1:
                add("g", "order", "claim", "p", {**t, "p": q}, f"p: {t['p']} -> {q}")
    out = []
    for key in sorted(groups):
        g = groups[key]
        out += g if len(g) <= SITES_PER_VARIANT else rng.sample(g, SITES_PER_VARIANT)
    return out


# ---------------------------------------------------------------- pool, Lean, selection

def prepare(units):
    for u in units:
        u["pieces_parsed"] = {k: parse_piece(k, v) for k, v in u["pieces"].items()}
        for k, v in u["pieces"].items():
            assert text_piece(k, u["pieces_parsed"][k]) == v, (u["tag"], k, "parse/print round trip")
        if "R" in u["pieces"]:
            assert regen_R(u, u["pieces_parsed"]) == u["pieces"]["R"], (u["tag"], "R regeneration")


def finish(u, c) -> dict:
    """Texts of the mutated pieces, R recomputed where the map / J / p changed, the statement and the file."""
    t = c["t"]
    c["R"] = "n/a" if "R" not in t else "unchanged (D only)"
    if "R" in t and c["piece"] in ("Phi", "P", "J", "p"):
        r = regen_R(u, t)
        if r is None:
            c["R"] = "kept: the mutated drift has no polynomial h^(p+1) remainder (the statement is false)"
        else:
            t = {**t, "R": parse_full(r)}
            c["R"] = "recomputed" if r != u["pieces"]["R"] else "recomputed (unchanged)"
    c["t"] = t
    pieces = {k: text_piece(k, t[k]) for k in u["pieces"]}
    c["pieces"] = pieces
    c["stmt"] = B.compose(u, pieces)
    c["lean_before"] = u["pieces"][c["piece"]]
    c["lean_after"] = pieces[c["piece"]]
    return c


def pool(units) -> list[dict]:
    out = []
    for u in units:
        rng = random.Random(f"{SEED}:{u['tag']}")
        for k, c in enumerate(candidates(u, rng)):
            c["id"] = f"{u['tag']}#{c['op']}{k:03d}"
            c["tag"] = u["tag"]
            finish(u, c)
            c["decision"], c["detail"] = decide(u, u["pieces_parsed"], c["t"], c["piece"],
                                                random.Random(f"{SEED}:{c['id']}"))
            out.append(c)
    return out


def lean_file(units, cands) -> tuple[str, dict[int, str]]:
    lines = ["import PhysVerify.UpdateOrder", "import PhysVerify.Discrete", "open PhysVerify", ""]
    where = {}
    items = [(f"orig:{u['tag']}", u["stmt"]) for u in units] + [(c["id"], c["stmt"]) for c in cands]
    for k, (cid, stmt) in enumerate(items):
        where[len(lines) + 1] = cid
        where[len(lines) + 2] = cid
        lines += [f"def stmt_{k} : Prop :=", f"  {stmt}", ""]
    return "\n".join(lines) + "\n", where


def elaborate(units, cands) -> dict:
    """Run Lean once on a file holding every original and every candidate statement (elaboration only); and once on
    each complete stripped library file of v2/common/lib. Records the result per statement sha256."""
    tmp = Path("/tmp/w1359-elab")
    tmp.mkdir(exist_ok=True)
    src, where = lean_file(units, cands)
    f = tmp / "pool.lean"
    f.write_text(src)
    t0 = time.monotonic()
    r = subprocess.run(["lake", "env", "lean", str(f)], cwd=LEAN_DIR, capture_output=True, text=True)
    secs = time.monotonic() - t0
    errors: dict[str, list[str]] = {}
    for m in re.finditer(r"^[^\n]*pool\.lean:(\d+):\d+: error: ([^\n]*)", r.stdout + r.stderr, re.M):
        cid = where.get(int(m.group(1)), f"line {m.group(1)}")
        errors.setdefault(cid, []).append(m.group(2))
    ids = [f"orig:{u['tag']}" for u in units] + [c["id"] for c in cands]
    stmts = {f"orig:{u['tag']}": u["stmt"] for u in units} | {c["id"]: c["stmt"] for c in cands}
    results = {sha(stmts[i]): ("ok" if i not in errors else "error: " + " | ".join(errors[i])[:400]) for i in ids}
    lib = {}
    for p in sorted((B.COMMON / "lib" / "PhysVerify").glob("*.lean")):
        if "excerpt" in p.name:
            continue
        q = tmp / f"lib_{p.name}"
        q.write_text(p.read_text())
        t1 = time.monotonic()
        rr = subprocess.run(["lake", "env", "lean", str(q)], cwd=LEAN_DIR, capture_output=True, text=True)
        errs = re.findall(r": error: ([^\n]*)", rr.stdout + rr.stderr)
        lib[p.name] = {"returncode": rr.returncode, "errors": errs[:5],
                       "sorry_warnings": len(re.findall(r"declaration uses .sorry.", rr.stdout + rr.stderr)),
                       "proofs_removed": B.lib_files()[1][p.name],
                       "seconds": round(time.monotonic() - t1, 1)}
    ver = subprocess.run(["lake", "env", "lean", "--version"], cwd=LEAN_DIR, capture_output=True, text=True).stdout
    unmapped = [k for k in errors if k.startswith("line ")]
    return {"lean": ver.strip(), "statements": len(ids), "seconds": round(secs, 1), "returncode": r.returncode,
            "unmapped_errors": unmapped, "results": results, "lib_files": lib}


QUOTA = {("a", "claim"): 2, ("b", "claim"): 2, ("c", "claim"): 2, ("d", "claim"): 2, ("e", "claim"): 2,
         ("f", "claim"): 2, ("g", "claim"): 3, ("h", "claim"): 1, ("h", "hyp"): 6, ("i", "hyp"): 6}
BUNDLES = ["b1", "b2", "b3", "b4"]
PER_BUNDLE = {"hyp": 3, "claim": 4}
MAX_PER_UNIT = 2


def shape(c) -> str:
    """The diff with positions dropped: two mutants with the same shape are the same plant on different units
    (e.g. `0 < h -> 1 < h`); the design prefers shapes it has not used yet."""
    return re.sub(r"(atom|position|component|components|assignment|law) \d+", r"\1", c["diff"])


def select(units, survivors) -> dict[str, list[dict]]:
    """Seeded design: 28 mutants (QUOTA), 7 per bundle (3 hyp + 4 claim), each unit at most once per bundle and in
    at most MAX_PER_UNIT bundles, no (unit, operator) twice; among the allowed candidates, least-used units first,
    then least-used diff shapes."""
    rng = random.Random(f"{SEED}:select")
    by_slot: dict[tuple, list] = {}
    for c in survivors:
        by_slot.setdefault((c["op"], c["class"]), []).append(c)
    for attempt in range(2000):
        slots = [s for s, k in QUOTA.items() for _ in range(k)]
        rng.shuffle(slots)
        hyp = [s for s in slots if s[1] == "hyp"]
        clm = [s for s in slots if s[1] == "claim"]
        plan = {b: hyp[i * 3:(i + 1) * 3] + clm[i * 4:(i + 1) * 4] for i, b in enumerate(BUNDLES)}
        used: dict[str, int] = {}
        shapes: dict[str, int] = {}
        pairs = set()
        out = {b: [] for b in BUNDLES}
        ok = True
        for b in BUNDLES:
            in_b = set()
            for slot in plan[b]:
                pool_ = [c for c in by_slot.get(slot, []) if c["tag"] not in in_b
                         and used.get(c["tag"], 0) < MAX_PER_UNIT and (c["tag"], c["op"]) not in pairs]
                if not pool_:
                    ok = False
                    break
                least = min(used.get(c["tag"], 0) for c in pool_)
                pool_ = [c for c in pool_ if used.get(c["tag"], 0) == least]
                fewest = min(shapes.get(shape(c), 0) for c in pool_)
                pool_ = [c for c in pool_ if shapes.get(shape(c), 0) == fewest]
                c = rng.choice(pool_)
                out[b].append(c)
                in_b.add(c["tag"])
                used[c["tag"]] = used.get(c["tag"], 0) + 1
                shapes[shape(c)] = shapes.get(shape(c), 0) + 1
                pairs.add((c["tag"], c["op"]))
            if not ok:
                break
        if ok:
            return out
    raise RuntimeError("no design found")


def build(run_lean: bool):
    units = B.load_units()
    B.check_compose(units)
    prepare(units)
    t0 = time.monotonic()
    cands = pool(units)
    t_pool = time.monotonic() - t0
    keep = [c for c in cands if c["decision"] == "different"]
    elab_path = MUT / "elab.json"
    elab = json.loads(elab_path.read_text()) if elab_path.is_file() else None
    if run_lean:
        elab = elaborate(units, keep)
    if elab is None or any(sha(c["stmt"]) not in elab["results"] for c in keep):
        raise SystemExit("no Lean result for some candidate: run without --check (needs the built lean/ library)")
    for u in units:
        assert elab["results"][sha(u["stmt"])] == "ok", (u["tag"], "original does not elaborate")
    rejects = []
    survivors = []
    for c in cands:
        reason = {"equal": "equal", "undecided": "undecided"}.get(c["decision"])
        if reason is None and elab["results"][sha(c["stmt"])] != "ok":
            reason, c["detail"] = "does-not-elaborate", elab["results"][sha(c["stmt"])]
        if reason:
            rejects.append({"id": c["id"], "tag": c["tag"], "operator": c["op"], "variant": c["variant"],
                            "class": c["class"], "reason": reason, "detail": c["detail"], "diff": c["diff"]})
        else:
            survivors.append(c)
    design = select(units, survivors)
    files = {}
    b0 = {u["tag"]: B.render(u, u["pieces"], u["stmt"]) for u in units}
    rows, mutants = [], []
    for u in units:
        rows.append({"bundle": "b0", "tag": u["tag"], "mutated": False})
    for b in BUNDLES:
        chosen = {c["tag"]: c for c in design[b]}
        for u in units:
            c = chosen.get(u["tag"])
            path = f"{b}/statements/{u['tag']}.lean"
            if c is None:
                files[path] = b0[u["tag"]]
                rows.append({"bundle": b, "tag": u["tag"], "mutated": False})
                continue
            files[path] = B.render(u, c["pieces"], c["stmt"])
            rows.append({"bundle": b, "tag": u["tag"], "mutated": True, "id": c["id"], "operator": c["op"],
                         "class": c["class"], "diff": c["diff"]})
            mutants.append({"bundle": b, "tag": u["tag"], "id": c["id"], "kind": u["kind"], "operator": c["op"],
                            "operator_name": OP_NAME[c["op"]], "variant": c["variant"], "class": c["class"],
                            "piece": c["piece"], "diff": c["diff"], "R": c["R"], "decision": c["detail"],
                            "lean_before": c["lean_before"], "lean_after": c["lean_after"],
                            "statement_sha256": sha(c["stmt"])})
    counts = {}
    for r in rejects:
        counts[r["reason"]] = counts.get(r["reason"], 0) + 1
    key = {"seed": SEED, "note": "answer key: never give this file (or anything under mutants/) to a referee",
           "design": {"bundles": ["b0"] + BUNDLES, "b0": "all 24 originals", "per_bundle": PER_BUNDLE,
                      "quota": {f"{op}/{cl}": k for (op, cl), k in QUOTA.items()},
                      "max_bundles_per_unit": MAX_PER_UNIT, "sites_per_variant": SITES_PER_VARIANT},
           "pool": {"candidates": len(cands), "rejected": counts, "survivors": len(survivors)},
           "rows": rows, "mutants": mutants}
    return units, files, key, rejects, elab, t_pool


def dump(o) -> bytes:
    return (json.dumps(o, indent=1, ensure_ascii=False) + "\n").encode()


def main() -> int:
    check = "--check" in sys.argv
    units, files, key, rejects, elab, t_pool = build(run_lean=not check)
    want = {B.BUNDLES / p: d for p, d in files.items()}
    want[MUT / "key.json"] = dump(key)
    want[MUT / "rejects.json"] = dump(rejects)
    if not check:
        want[MUT / "elab.json"] = dump(elab)
    bad = []
    for p, d in want.items():
        if check:
            if not p.is_file() or p.read_bytes() != d:
                bad.append(f"differs: {p.relative_to(ROOT)}")
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(d)
    m = key["mutants"]
    print(f"pool {key['pool']['candidates']} candidates in {t_pool:.0f} s; rejected {key['pool']['rejected']}; "
          f"survivors {key['pool']['survivors']}; Lean: {elab['statements']} statements in {elab['seconds']} s")
    print(f"mutants {len(m)}: " + ", ".join(f"{c}={sum(1 for x in m if x['class'] == c)}" for c in ("hyp", "claim"))
          + "; per operator " + ", ".join(f"{o}={sum(1 for x in m if x['operator'] == o)}" for o in OP_NAME))
    for x in bad:
        print(x)
    print("ok" if not bad else f"{len(bad)} problem(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
