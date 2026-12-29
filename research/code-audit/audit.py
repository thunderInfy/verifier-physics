"""From one C file and its mapping to a verdict for each property in PROPERTIES.md.

    uv run --with pycparser python research/code-audit/audit.py FILE.c MAPPING.json [--out RESULT.json] [--limit N]

The mapping names the functions and states which states are admissible (see examples/shallow.json). "defines" are -D
options. An array or a double has a role like a struct, and "components" names its elements: {"u": ["h", "m"], "g": ["g"]}
(see examples/shallow_arrays.json). Everything else comes from the C text. The solver's own Jacobian, comments and proofs are not read.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import sys
import tempfile
import time
from fractions import Fraction

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [p for p in (HERE, os.path.dirname(os.path.dirname(HERE))) if p not in sys.path]

import algebra  # noqa: E402
import evaluate  # noqa: E402
from creader import KINKS, CFile, Refused, formula  # noqa: E402
from cvalues import has_float, leaves  # noqa: E402
from physverify.schemes import wavespeeds as ws  # noqa: E402

F = Fraction
TAG = {"state": "", "parameters": "", "left": "@L", "right": "@R"}
ROLES = ("flux", "speeds", "interface_speeds", "left", "right")
VERIFIED, REFUTED, UNKNOWN, DERIVED = "VERIFIED", "REFUTED", "UNKNOWN", "DERIVED"


class Model:
    """The extracted formulas with canonical names: `rho` for the state, `rho@L`, `rho@R` at an interface."""

    def __init__(self, path: str, mapping: dict):
        self.path, self.map = path, mapping
        self.c = CFile(path, defines=mapping.get("defines", ()))
        T = self.T = self.c.table
        out, self.assumes, self.state, self.params, self.out_names = {}, [], [], [], {}
        for fn in [mapping[role] for role in (*ROLES, "state_valid", "parameters_valid") if role in mapping]:
            for p in self.c.params(fn):
                kind, names = self.given(fn, p)
                if kind == "state" and fn == mapping["flux"]:
                    self.state = list(names.values())
                if kind == "parameters":
                    self.params += [m for m in names.values() if m not in self.params]
        for fn in {mapping[role] for role in ROLES}:
            for kind, names in (self.given(fn, p) for p in self.c.params(fn)):
                if kind in ("state", "left", "right") and set(names.values()) != set(self.state):
                    raise Refused(f"{fn}: the {kind} state has components {list(names.values())}, the flux has {self.state}")
        if both := set(self.state) & set(self.params):
            raise Refused(f"{sorted(both)} in the state and in the parameters")
        for role in ROLES:
            got = self.c.extract(mapping[role])
            if has_float(T, got["out"]):
                raise Refused(f"{mapping[role]} computes in float; the audit of a mapping is for code in double")
            self.assumes += [{"function": mapping[role], **x} for x in got["assumes"]]
            self.out_names[role] = got["out_names"]
            env = {c: m + TAG[kind] for p in self.c.params(mapping[role]) for kind, names in [self.given(mapping[role], p)]
                   if p.name in mapping["roles"] for c, m in names.items()}
            out[role] = T.substitute(got["out"], {T.var(c): T.var(m) for c, m in env.items()})
            if stray := T.variables(got["out"]) - set(env):
                raise Refused(f"{mapping[role]} depends on inputs with no role in the mapping: {sorted(stray)}")
        n = self.n = len(self.state)
        self.flux, self.mu = out["flux"], out["speeds"]
        self.s, self.left, self.right = out["interface_speeds"], out["left"], out["right"]
        for what, k, want in (("flux", len(self.flux), n), ("stated speeds", len(self.mu), n), ("outer speeds",
                              len(self.s), 2), ("left", len(self.left), n), ("right", len(self.right), n)):
            if k != want:
                raise Refused(f"{what}: {k} components, expected {want}")
        self.jac = [[algebra.derivative(T, f, q) for q in self.state] for f in self.flux]
        self.fluxL, self.fluxR = (T.substitute(self.flux, {T.var(q): T.var(q + s) for q in self.state})
                                  for s in ("@L", "@R"))
        adm = mapping["admissible"]
        self.forward = {**adm.get("positive", {}), **adm.get("nonneg", {}), **adm.get("free", {})}
        self.fwd = {k: formula(T, e) for k, e in self.forward.items()}
        self.back = {k: formula(T, e) for k, e in adm.get("back", {}).items()}
        self.signs = {**{k: "pos" for k in adm.get("positive", {})}, **{k: "nonneg" for k in adm.get("nonneg", {})}}
        self.extra = [formula(T, e) for e in adm.get("also_nonneg", [])]
        self.shared = {k for k, r in self.fwd.items() if T.variables([r]) <= set(self.params)} | set(self.params)

    def given(self, fn: str, p) -> tuple[str | None, dict]:
        """Role of an input parameter, None if it has none, and its values: {name in C: name in the mapping}."""
        if not p.const:
            return None, {}
        kind, names = self.map["roles"].get(p.name), self.map.get("components", {}).get(p.name)
        if p.struct:
            own = leaves(p.struct)
            names = own if names is None else names
            kind = kind or ("state" if names == self.state else "parameters" if names == self.params else None)
            inside = [f"{p.name}.{m}" for m in own]
        elif p.integer or kind is None or names is None:
            raise Refused(f"{fn}: parameter {p.name} is not a pointer to a struct; an array or a double needs a role and "
                          "its components in the mapping, an int cannot have one")
        else:
            inside = [p.element(i) for i in range(p.size or len(names))] if p.array else [p.name]
        if len(names) != len(inside) or len(set(names)) < len(names):
            raise Refused(f"{fn}: parameter {p.name} has {len(inside)} values, the mapping names {names}")
        return kind, dict(zip(inside, names))

    # admissible states as free coordinates ---------------------------------------------------------------------
    def ring(self) -> algebra.Ring:
        return algebra.Ring({k + s: v for k, v in self.signs.items() for s in ("", "@L", "@R")})

    def coordinates(self, ring, same: bool) -> dict:
        """Normal forms of the C variables in the coordinates of the mapping. same: UL = UR = U."""
        env = {}
        for side in ("", "@L", "@R"):
            tag = "" if same else side
            one = {(): F(1)}
            inner = {k: (ring.var(k if k in self.shared else k + tag), one)
                     for r in self.back.values() for k in self.T.variables([r])}
            for q in self.state + self.params:
                name = q if q in self.params else q + side
                env[name] = (ring.of(self.T, [self.back[q]], inner)[0] if q in self.back
                             else (ring.var(q if q in self.shared else q + tag), one))
        return env

    def coordinates_cover(self) -> bool:
        """Every C state is `back` of its own coordinates, as an identity. So a statement for all coordinates with
        the given signs holds for all admissible states."""
        ring = algebra.Ring({})
        fwd = {k: ring.of(self.T, [r])[0] for k, r in self.fwd.items()}
        for q, r in self.back.items():
            # a variable of `back` is a coordinate of the mapping, or a C variable that is its own coordinate
            if not all(v in fwd or (v in self.state + self.params and v not in self.back)
                       for v in self.T.variables([r])):
                return False
            if ring.fadd(ring.of(self.T, [r], fwd)[0], (ring.var(q), {(): F(1)}), -1)[0]:
                return False
        return all(q in self.back or self.T.nodes[self.fwd.get(q, self.T.var(q))] == ("var", q)
                   for q in self.state + self.params)

    def admissible(self, env: dict) -> bool:
        try:
            v = dict(zip(self.fwd, evaluate.exact(self.T, list(self.fwd.values()), env)))
            more = evaluate.exact(self.T, self.extra, env)
        except (ZeroDivisionError, evaluate.Irrational):
            return False
        return all(v[k] > 0 if s == "pos" else v[k] >= 0 for k, s in self.signs.items()) and all(x >= 0 for x in more)


# ------------------------------------------------------------------------------------------ the extraction test

GRID = [[F(0)], [F(1)], [F(-1), F(2), F(1, 2)], [F(-2), F(-1, 2), F(3), F(4), F(1, 4)],
        [F(-3), F(-4), F(-1, 4), F(5), F(8), F(3, 2), F(3, 4), F(5, 2), F(9, 4), F(1, 8), F(1, 16)]]
FLAT = [v for w in GRID for v in w]


def c_env(model: Model, fn: str, env: dict) -> dict:
    """Inputs of a C function under its own parameter names. Inputs with no role (coordinates) are set to 0."""
    return {c: env[m + TAG[kind]] if kind else 0.0
            for kind, names in (model.given(fn, p) for p in model.c.params(fn)) for c, m in names.items()}


def compiled(model: Model, comp, role: str, env: dict) -> list[float]:
    """What the original gives for a role: the outputs the reader found, then anything else that it changed."""
    comp.outputs = model.out_names[role]
    return comp.call(model.map[role], c_env(model, model.map[role], env))


def extraction_test(model: Model, comp, count: int, seed: int) -> dict:
    T, rng = model.T, random.Random(seed)
    names = {"flux": model.flux, "speeds": model.mu, "interface_speeds": model.s, "left": model.left,
             "right": model.right}
    sides: dict = {}
    compared, equal, worst, skipped, used = 0, 0, 0.0, 0, 0

    def draw(grid):
        while True:
            env = {}
            if grid:
                for q in model.state + model.params:
                    env[q] = rng.choice(FLAT)
            else:
                co = {k: 2.0 ** rng.uniform(-4, 4) if model.signs.get(k) else rng.gauss(0, 3)
                      for k in {*model.fwd, *model.state, *model.params}}
                for q in model.state + model.params:
                    env[q] = F(evaluate.doubles(T, [model.back[q]], co)[0] if q in model.back else co[q])
            if model.admissible(env):
                return env

    def compare(env):
        nonlocal compared, equal, worst, skipped, used
        used += 1
        fl = {k: float(v) for k, v in env.items()}
        for role, nodes in names.items():
            try:
                mine = evaluate.doubles(T, nodes, fl)
            except (ZeroDivisionError, ValueError):
                skipped += 1  # inf or NaN in C
                continue
            theirs = compiled(model, comp, role, fl)
            if len(theirs) != len(mine):
                raise Refused(f"{model.map[role]} writes something that the reader did not see")
            for a, b in zip(mine, theirs):
                compared += 1
                equal += a == b
                worst = max(worst, abs(a - b) / max(1e-300, abs(a), abs(b)))
        try:
            evaluate.doubles(T, model.s + model.left + model.right + model.mu + model.flux, fl, sides)
        except (ZeroDivisionError, ValueError):
            pass

    while used < count:
        grid = rng.random() < 0.6
        U, V, mode = draw(grid), draw(grid), rng.randrange(4)
        env = {p: U[p] for p in model.params}
        for q in model.state:
            env[q] = env[q + "@L"] = U[q]
            env[q + "@R"] = U[q] if mode == 0 or (mode == 1 and rng.random() < 0.5) else V[q]
        if not model.admissible({**env, **{q: env[q + "@R"] for q in model.state}}):
            continue
        compare(env)
    for _, both in nice_states(model, comp, 200, 50000):  # simple states, where a speed can be exactly 0
        compare(both)
    kinks = []
    ring = model.ring()
    env = model.coordinates(ring, same=False)
    for i in T.reach(model.s + model.left + model.right + model.mu + model.flux):
        op, *a = T.nodes[i]
        if op not in KINKS:
            continue
        got = sides.get(i, [0, 0, 0])
        row = {"kink": op, "first smaller": got[0], "first larger": got[1], "tie": got[2]}
        if 0 in got:
            x = ring.of(T, [a[0]], env)[0]
            y = ring.of(T, [a[1]], env)[0] if op != "fabs" else (ring.const(0), {(): F(1)})
            d = ring.fadd(x, y, -1)[0] if x[1] == y[1] else None
            can = [True] * 3
            if d is not None:
                neg = ring.scale(d, -1)
                if ring.nonneg(d):
                    can[0] = False
                if ring.nonneg(neg):
                    can[1] = False
                if ring.positive(d) or ring.positive(neg):
                    can[2] = False
            miss = [n for n, g, ok in zip(("smaller", "larger", "tie"), got, can) if not g and ok]
            row["cannot happen"] = [n for n, ok in zip(("smaller", "larger", "tie"), can) if not ok]
            row["missed"] = miss
        kinks.append(row)
    return {"input pairs": used, "seed": seed, "numbers compared": compared, "bit-equal": equal,
            "largest relative difference": worst, "calls skipped (inf or NaN)": skipped, "kinks": kinks,
            "agrees": compared > 0 and equal == compared}


# ------------------------------------------------------------------------------------------ proofs

def outer_order(model, ring, env) -> bool:
    """s1 < s2 for all admissible UL, UR: s1 <= x < y <= s2 for some argument x of its fmin and y of the fmax."""
    T = model.T

    def ends(i, op):
        node = T.nodes[i]
        return [e for j in node[1:] for e in ends(j, op)] if node[0] == op else [i]

    lows = ring.of(T, ends(model.s[0], "fmin"), env)
    highs = ring.of(T, ends(model.s[1], "fmax"), env)
    return any(x[1] == y[1] and ring.positive(ring.add(y[0], x[0], -1)) for x in lows for y in highs)


def abstracted(model, ring, env) -> tuple:
    """left and right with the outer speeds replaced by the symbols #1, #2, or None if they do not appear as such."""
    T = model.T
    want = ring.of(T, model.s, env)
    marks = [T.var("#1"), T.var("#2")]
    roots = model.left + model.right
    env_nodes = dict(zip(model.s, marks))
    for i in T.reach(roots):
        if T.nodes[i][0] in KINKS and i not in env_nodes:
            nf, *args = ring.of(T, [i, *T.nodes[i][1:]], env)
            if any(not x[0] for x in args):
                continue  # min(s1, 0) is not the symbol s1, even where the sign of s1 is known
            for k in (0, 1):
                if nf == want[k]:
                    env_nodes[i] = marks[k]
    if model.s[0] == model.s[1]:
        return None
    new = T.substitute(roots, env_nodes)
    return new[:model.n], new[model.n:]


def equal(ring, xs, ys) -> bool:
    return all(not ring.fadd(x, y, -1)[0] for x, y in zip(xs, ys))


def reason(ring, text):
    return sorted(set(ring.unshown)) or text


def prove_b(model) -> dict:
    ring = model.ring()
    env = model.coordinates(ring, same=True)
    ring.of(model.T, model.flux, env)
    A = [[ring.plain(x) for x in ring.of(model.T, row, env)] for row in model.jac]
    p = algebra.charpoly(ring, A)
    mu = [ring.plain(x) for x in ring.of(model.T, model.mu, env)]
    same = p == algebra.product(ring, mu)
    # the true spectrum: divide out every stated speed as often as it goes, then read off a linear rest
    rest, roots, missing = p, [], []
    for m in {frozenset(m.items()): m for m in mu}.values():
        while len(rest) > 1:
            q, r = algebra.deflate(ring, rest, m)
            if r:
                break
            roots.append(m)
            rest = q
    if len(rest) == 2:
        missing = [ring.scale(rest[0], -1)]
        roots, rest = roots + missing, [{(): F(1)}]
    return {"same": same, "unshown": sorted(set(ring.unshown)), "ring": ring, "env": env, "mu": mu, "p": p,
            "spectrum": roots if len(rest) == 1 else None, "missing": missing,
            "terms": sum(len(c) for c in p)}


def prove_c(model, b) -> tuple[bool, str]:
    # form: three cases for the signs of s1 < s2, each an identity
    T, ring0 = model.T, model.ring()
    env0 = model.coordinates(ring0, same=False)
    if not outer_order(model, ring0, env0):
        return False, "s1 < s2 not shown for all admissible states"
    ab = abstracted(model, ring0, env0)
    if ab is None:
        return False, "the two outer speeds are the same expression"
    one = {(): F(1)}
    for case in ("0 <= s1", "s2 <= 0", "s1 < 0 < s2"):
        ring = model.ring()
        ring.signs = {**ring.signs, "#d": "pos", "#m": "pos" if case == "s1 < 0 < s2" else "nonneg", "#k": "pos"}
        env = model.coordinates(ring, same=False)
        d, m, k = ring.var("#d"), ring.var("#m"), ring.var("#k")
        if case == "0 <= s1":
            s1, s2 = m, ring.add(m, d)
            a, bb = {}, s2
        elif case == "s2 <= 0":
            s1, s2 = ring.scale(ring.add(m, d), -1), ring.scale(m, -1)
            a, bb = s1, {}
        else:
            s1, s2 = ring.scale(m, -1), k
            a, bb = s1, s2
        env.update({"#1": (s1, one), "#2": (s2, one)})
        L, R = ring.of(T, ab[0], env), ring.of(T, ab[1], env)
        fL, fR = ring.of(T, model.fluxL, env), ring.of(T, model.fluxR, env)
        for i, q in enumerate(model.state):
            df, dq = ring.fadd(fR[i], fL[i], -1), ring.fadd(env[q + "@R"], env[q + "@L"], -1)
            top = ring.fadd(ring.fmul((ring.add(a, bb), one), df),
                            ring.fmul((ring.scale(ring.mul(a, bb), 2), one), dq), -1)
            want = ring.fdiv(top, (ring.add(bb, a, -1), one))
            if not equal(ring, [ring.fadd(R[i], L[i], -1)], [want]):
                return False, f"form: component {q} is not the two-wave scheme (case {case})"
        if ring.unshown:
            return False, "; ".join(sorted(set(ring.unshown)))
    if ring0.unshown:
        return False, "; ".join(sorted(set(ring0.unshown)))
    # sign: every true speed x has min(0,s1) <= x <= max(0,s2), which gives Q(x) >= 0
    if b["spectrum"] is None:
        return False, "form shown; the true speeds were not found in closed form, so the sign is not shown"
    ring, env = b["ring"], b["env"]
    s1, s2 = (ring.plain(x) for x in ring.of(T, model.s, env))
    for x in b["spectrum"]:
        low = ring.nonneg(ring.add(x, s1, -1), 3) or ring.nonneg(x)
        high = ring.nonneg(ring.add(s2, x, -1), 3) or ring.nonneg(ring.scale(x, -1))
        if not (low and high):
            return False, f"form shown; not shown that the speed {ring.show(x)} lies between the outer speeds and 0"
    return (True, "") if not ring.unshown else (False, "; ".join(sorted(set(ring.unshown))))


def prove_d(model) -> tuple[bool, str]:
    ring = model.ring()
    env = model.coordinates(ring, same=True)
    if not outer_order(model, ring, env):
        return False, "s1 < s2 not shown at equal states"
    ab = abstracted(model, ring, env)
    if ab is None:
        return False, "the two outer speeds are the same expression"
    ring2 = model.ring()
    ring2.signs = {**ring2.signs, "#d": "pos"}
    env2 = model.coordinates(ring2, same=True)
    one = {(): F(1)}
    env2.update({"#1": (ring2.var("#1"), one), "#2": (ring2.add(ring2.var("#1"), ring2.var("#d")), one)})
    zero = all(not x[0] for x in ring2.of(model.T, ab[0] + ab[1], env2))
    ring2.of(model.T, model.flux, env2)
    left = sorted(set(ring.unshown + ring2.unshown))
    return zero and not left, "; ".join(left) or ("" if zero else "the normal form of a fluctuation is not 0")


def prove_e(model) -> tuple[bool, str]:
    ring0 = model.ring()
    env0 = model.coordinates(ring0, same=False)
    if not outer_order(model, ring0, env0):
        return False, "s1 < s2 not shown for all admissible states"
    ab = abstracted(model, ring0, env0)
    if ab is None:
        return False, "the two outer speeds are the same expression"
    ring = model.ring()
    ring.signs = {**ring.signs, "#d": "pos"}
    env, one = model.coordinates(ring, same=False), {(): F(1)}
    env.update({"#1": (ring.var("#1"), one), "#2": (ring.add(ring.var("#1"), ring.var("#d")), one)})
    L, R, fL, fR = (ring.of(model.T, x, env) for x in (ab[0], ab[1], model.fluxL, model.fluxR))
    ok = all(equal(ring, [ring.fadd(l, r)], [ring.fadd(b, a, -1)]) for l, r, a, b in zip(L, R, fL, fR))
    left = sorted(set(ring.unshown + ring0.unshown))
    return ok and not left, "; ".join(left) or ("" if ok else "the normal form of the difference is not 0")


# ------------------------------------------------------------------------------------------ witnesses

PAIRS = 6000  # pairs of simple states tried for (d), (e) and the form in (c)
GRID1 = [GRID[1], GRID[0], *GRID[2:]]  # for parameters 1 is the simplest value: 0 switches terms off


def by_weight(grids: list, total: int):
    """All tuples, one value per grid, with the given total weight, simple values first."""
    if not grids:
        if total == 0:
            yield ()
        return
    for w in range(min(total, len(GRID) - 1) + 1):
        for rest in by_weight(grids[1:], total - w):
            for v in grids[0][w]:
                yield (v, *rest)


def nice_states(model, comp, limit: int, tries: int, every=False):
    """Admissible, valid by the file's own checks, exact in double, all extracted values rational. Simple first.
    Variables that the Jacobian and the speeds do not use stay 0 unless `every` is set. `search_at` in the mapping
    fixes variables at given values during the search; it narrows the search only, never a proof."""
    used = model.T.variables(sum(model.jac, []) + model.mu + [model.T.substitute([s], {
        model.T.var(q + t): model.T.var(q) for q in model.state for t in ("@L", "@R")})[0] for s in model.s])
    if every:
        used = set(model.state + model.params)
    at = {q: F(v) for q, v in model.map.get("search_at", {}).items()}
    used = used - set(at)
    names = [q for q in model.state + model.params if q in used]
    grids = [GRID1 if q in model.params else GRID for q in names]
    fixed = {q: at.get(q, F(0)) for q in model.state + model.params if q not in used}
    count = tried = 0
    for total in range(4 * len(names) + 1):
        for vals in by_weight(grids, total):
            tried += 1
            if tried > tries or count >= limit:
                return
            env = {**fixed, **dict(zip(names, vals))}
            if not model.admissible(env):
                continue
            both = {**env, **{q + t: env[q] for q in model.state for t in ("@L", "@R")}}
            try:
                evaluate.exact(model.T, sum(model.jac, []) + model.flux + model.mu + model.s, both)
            except (ZeroDivisionError, evaluate.Irrational):
                continue
            if not valid(model, comp, env):
                continue
            count += 1
            yield env, both


def random_states(model, comp, count=40, seed=2) -> list:
    """Admissible and valid states with every variable drawn from the grid; five states for each parameter choice."""
    rng, out, tried = random.Random(seed), [], 0
    while len(out) < count and tried < 100000:
        params = {q: rng.choice(FLAT) for q in model.params}
        for _ in range(200):
            tried += 1
            env = {**{q: rng.choice(FLAT) for q in model.state}, **params}
            if model.admissible(env) and valid(model, comp, env):
                out.append(env)
                if len(out) % 5 == 0:
                    break
    return out


def valid(model, comp, env) -> bool:
    return all(comp.check(model.map[f], c_env(model, model.map[f], env)) for f in ("state_valid", "parameters_valid"))


def poly(roots):
    p = [F(1)]
    for r in roots:
        q = [F(0)] + p
        for i, c in enumerate(p):
            q[i] -= c * r
        p = q
    return p


def ev(p, x):
    out = F(0)
    for c in reversed(p):
        out = out * x + c
    return out


def matrix(model, both):
    flat = evaluate.exact(model.T, sum(model.jac, []), both)
    return [flat[i * model.n:(i + 1) * model.n] for i in range(model.n)]


def find_b(model, comp, limit, tries):
    n, fallback = 0, None
    for env, both in nice_states(model, comp, limit, tries):
        n += 1
        p = ws.characteristic(matrix(model, both))
        mu = evaluate.exact(model.T, model.mu, both)
        want = poly(mu)
        if p != want:
            # a point where exactly one of the two polynomials is 0; if only a multiplicity is wrong there is none,
            # and any point where the values differ is a witness, used if no state gives the first kind
            roots = [r.value for r in ws.real_roots(ws.U.squarefree(p)[1]) if r.value is not None]
            points = sorted(set(mu) | set(roots), key=lambda v: (abs(v), v))
            for x in points + [F(k) for k in range(-model.n, model.n + 1)]:
                apart = (ev(p, x) == 0) != (ev(want, x) == 0)
                if apart or (not fallback and x not in points and ev(p, x) != ev(want, x)):
                    hit = {"state": env, "stated": mu, "x": x, "det(xI-A)": ev(p, x), "product": ev(want, x),
                           "true speeds": [r.show() for r in ws.real_roots(ws.U.squarefree(p)[1])]}
                    if apart:
                        return n, hit
                    fallback = hit
    return n, fallback


def find_c(model, comp, limit, tries):
    n, fallback = 0, None
    for env, both in nice_states(model, comp, limit, tries):
        a, b = evaluate.exact(model.T, model.s, both)
        a, b = min(F(0), a), max(F(0), b)
        if a == b:
            continue
        n += 1
        Q = ws.viscosity(a, b)
        # a floating-point screen: exact root isolation costs up to a second for n = 12
        x = np.linalg.eigvals(np.array(matrix(model, both), dtype=float)).real
        if min((float(a + b) * x - 2 * float(a * b)) / float(b - a)) > -1e-9:
            continue
        for r in ws.real_roots(ws.U.squarefree(ws.characteristic(matrix(model, both)))[1]):
            if ws.sign_at(r, Q) < 0:
                hit = {"state": env, "a": a, "b": b, "speed": r.show(), "x": r.value,
                       "Q": None if r.value is None else ev(Q, r.value)}
                if r.value is not None:
                    return n, hit
                fallback = fallback or hit
    return n, fallback


def find_interface(model, comp, limit, tries):
    """First failures of (d) and (e) over pairs of simple states, and of the two-wave form in (c)."""
    states = [e for e, _ in nice_states(model, comp, limit, tries, every=True)]
    pairs = sorted(((i + j, i, j) for i in range(len(states)) for j in range(len(states))))
    pairs = [(i, j) for _, i, j in pairs if all(states[i][p] == states[j][p] for p in model.params)]
    out, n = {}, {"d": 0, "e": 0}
    for i, j in pairs[:PAIRS]:
        U, V = states[i], states[j]
        if len(out) == 3:
            break
        env = {**U, **{q + "@L": U[q] for q in model.state}, **{q + "@R": V[q] for q in model.state}}
        try:
            v = evaluate.exact(model.T, model.left + model.right + model.fluxL + model.fluxR + model.s, env)
        except (ZeroDivisionError, evaluate.Irrational):
            continue
        k = model.n
        L, R, fL, fR = v[:k], v[k:2 * k], v[2 * k:3 * k], v[3 * k:4 * k]
        a, b = min(F(0), v[-2]), max(F(0), v[-1])
        row = {"left state": U, "right state": V, "L": L, "R": R, "f(UR)-f(UL)": [y - x for x, y in zip(fL, fR)]}
        if i == j:
            n["d"] += 1
            if any(L) or any(R):
                out.setdefault("d", row)
        n["e"] += 1
        if [x + y for x, y in zip(L, R)] != row["f(UR)-f(UL)"]:
            out.setdefault("e", row)
        if a < b and any((r - l) * (b - a) != (a + b) * f - 2 * a * b * (V[q] - U[q])
                         for l, r, f, q in zip(L, R, row["f(UR)-f(UL)"], model.state)):
            out.setdefault("form", row)
    return n, out


# ------------------------------------------------------------------------------------------ all of it

def plain(x):
    if isinstance(x, dict):
        return {str(k): plain(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [plain(v) for v in x]
    return str(x) if isinstance(x, F) else x


def attempt(f, *args):
    try:
        return f(*args)
    except algebra.Unsupported as e:
        return False, str(e)


def audit(path: str, mapping: dict, samples=1000, limit=400, tries=200000, seed=1, build_dir=None) -> dict:
    import recheck
    t0, times = time.time(), {}

    def lap(name):
        times[name] = round(time.time() - t0 - sum(times.values()), 2)

    model = Model(path, mapping)
    lap("extract")
    checks = [mapping["state_valid"], mapping["parameters_valid"]]
    with tempfile.TemporaryDirectory() as tmp:
        comp = evaluate.Compiled(model.c, [mapping[r] for r in ROLES], checks, build_dir or tmp)
        test = extraction_test(model, comp, samples, seed)
        lap("extraction test")
        cover = model.coordinates_cover()
        rows = {}
        try:
            b = prove_b(model)
        except algebra.Unsupported as e:
            b = {"same": False, "unshown": [str(e)], "spectrum": None, "p": None}
        lap("derive")
        rows["a"] = {"verdict": DERIVED if b["p"] else UNKNOWN}
        if b["spectrum"]:
            rows["a"]["true speeds"] = [b["ring"].show(x) for x in b["spectrum"]]
            rows["a"]["not among the stated"] = [b["ring"].show(x) for x in b["missing"]]
        proofs = {"b": (b["same"] and not b["unshown"], "; ".join(b["unshown"]) or "the normal forms differ"),
                  "c": attempt(prove_c, model, b), "d": attempt(prove_d, model), "e": attempt(prove_e, model)}
        lap("prove")
        found = {}
        if not proofs["b"][0]:
            found["b"] = find_b(model, comp, limit, tries)
        if not proofs["c"][0]:
            found["c"] = find_c(model, comp, limit, tries)
        if not (proofs["d"][0] and proofs["e"][0] and (proofs["c"][0] or proofs["c"][1].startswith("form shown"))):
            n, hits = find_interface(model, comp, limit, tries)
            found["d"], found["e"] = (n["d"], hits.get("d")), (n["e"], hits.get("e"))
            if "form" in hits:
                found["c"] = (n["e"], {**hits["form"], "what": "the update is not the two-wave scheme"})
        lap("search")
        simple = []
        for k in "bcde":
            ok, why = proofs[k]
            tried, hit = found.get(k, (0, None))
            if ok and cover:
                guard = recheck.guard(k, model, comp, simple := simple or random_states(model, comp))
                rows[k] = {"verdict": VERIFIED if guard["agrees"] else UNKNOWN, "compiled code at random simple states": guard}
            elif hit:
                again = recheck.recheck(k, model, comp, hit)
                rows[k] = {"verdict": REFUTED if again["agrees"] else UNKNOWN, "witness": hit, "recheck": again}
            else:
                rows[k] = {"verdict": UNKNOWN, "reason": why if cover else "the coordinates are not shown to cover the "
                           "admissible states", "states tested without a failure": tried}
        lap("recheck")
    with open(path, "rb") as f:
        sha = hashlib.sha256(f.read()).hexdigest()
    return plain({"sha256": sha, "defines": list(model.c.defines), "n": model.n, "nodes": len(model.T.nodes),
                  "decimal literals not exact in double": model.c.inexact, "assumes": model.assumes, "extraction test": test,
                  "properties": rows, "seconds": times})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("mapping")
    ap.add_argument("--out")
    ap.add_argument("--samples", type=int, default=1000)
    ap.add_argument("--limit", type=int, default=400, help="how many simple states a search for a witness tries")
    a = ap.parse_args()
    with open(a.mapping) as f:
        mapping = json.load(f)
    try:
        r = audit(a.file, mapping, a.samples, a.limit)
    except Refused as e:
        sys.exit(f"REFUSED: {e}")
    if a.out:
        with open(a.out, "w") as f:
            json.dump(r, f, indent=1)
            f.write("\n")
    t = r["extraction test"]
    if r["defines"]:
        print("only for", *(f"-D {d}" for d in r["defines"]))
    print(f"sha256 {r['sha256'][:12]}  n = {r['n']}  extraction: {t['bit-equal']}/{t['numbers compared']} bit-equal, "
          f"kinks {len(t['kinks'])}, missed sides {sum(len(k.get('missed', [])) for k in t['kinks'])}")
    for x in r["assumes"]:
        print(f"only if {' and '.join(x['apart'])} of {x['function']} do not overlap: {x['why']}")
    for k, row in r["properties"].items():
        print(f"({k}) {row['verdict']}", json.dumps({x: y for x, y in row.items() if x != "verdict"}))
    print("seconds", r["seconds"])


if __name__ == "__main__":
    main()
