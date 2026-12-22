"""From the certificate to the trees of Leaves.lean, for one sign case: left face, v_j < 0, both wave speeds positive.

The certificate was written for the replay program next to it, so that program walks its trees here. It divides common
factors out of generators and polynomials; Checker.lean does not, and the factors are put into the multipliers. All of
this only produces data. A mistake here makes the Lean check fail.
"""
import importlib.util
import json
import sys
from fractions import Fraction
from math import gcd, lcm, prod
from pathlib import Path

CASE = ("L", (-1,), 2)      # (face, sign of v_j, number of the wave-speed case) in the numbering of the program


def program(folder: Path):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("derive_bound_repaired", folder / "derive_bound_repaired.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load(folder: Path):
    """The program, its chart, its sign cases, the certificate's lower part, and the shared cells per sign of v2."""
    pr = program(folder)
    pb = pr.Problem(json.loads((folder / "fixtures/problem.json").read_text()))
    lo = json.loads((folder / "fixtures/certificate.json").read_text())["lower"]
    chart = pr.Chart(pb, lo["chart"])
    built = pr.build_all(chart)
    cells = []
    pr.walk_outer(chart, built, lo["outer"], lambda node, leaf: cells.append((node, leaf)))
    first = sum(isinstance(t, dict) for t in lo["outer"][0])
    return pr, chart, built, lo, [cells[:first], cells[first:]]


def counts(folder: Path) -> list[tuple]:
    """(sign of v2, case, number of leaves) for the 24 sign cases."""
    _, _, built, _, cells = load(folder)
    leaf = lambda t: not (isinstance(t, list) and t[0] != "m")
    return [(so[0], case.id, sum(leaf(t) for _, x in part for t in x["trees"][n]))
            for (so, cases), part in zip(built, cells) for n, case in enumerate(cases)]


def degrees(folder: Path) -> dict:
    """{(sign of v2, case): degree of the polynomial}"""
    return {(so[0], case.id): case.D for so, cases in load(folder)[2] for case in cases}


# Polynomials as {exponents: integer}

def lean_poly(p: dict, n: int = 5) -> str:
    p = {k: v for k, v in p.items() if v}
    if not any(any(k) for k in p):
        return f"(.c {integer(p.get((0,) * n, 0))})"
    free = {k[1:]: v for k, v in p.items() if k[0] == 0}
    rest = {(k[0] - 1, *k[1:]): v for k, v in p.items() if k[0]}
    return f"(.x {lean_poly(free, n - 1)} {lean_poly(rest, n)})"


def integer(z: int) -> str:
    return str(z) if z >= 0 else f"({z})"


def dense(pr, m: int, d: int, v: list) -> dict:
    return {e: x for e, x in zip(pr.monos(m, d)[0], v) if x}


def rescaled(p: dict, f: list) -> dict:
    """The polynomial in the weights of our generators, which are `f` times those of the program."""
    return {e: x * prod(a ** b for a, b in zip(f, e)) for e, x in p.items()}


def system(pr, m: int, case, c1) -> list[dict]:
    """[target, constraint 0, ...] of a sign case, each {power of q: polynomial in (z, u, T, φ, a, y)}. For CASE this is
    what `sys` in SignCase.lean says, in the same units."""
    wide = lambda e, phi=0, T=0: (e[0], e[1], e[2] + T, phi, *e[3:])
    top = {q: {} for q in {**case.KD, **case.N}}
    (a, b), den, right = c1, 1048576, case.id[0] == "R"
    for q, v in case.KD.items():
        for e, x in dense(pr, m, *v).items():
            if right:
                top[q][wide(e, phi=1)] = x
            else:
                top[q] |= {wide(e, T=1): a * den * x, wide(e, phi=1): -b * x}
    for q, v in case.N.items():
        for e, x in dense(pr, m, *v).items():
            top[q][wide(e)] = top[q].get(wide(e), 0) + (-den if right else den * b) * x
    return [top] + [{} if c is None else {q: {wide(e): x for e, x in dense(pr, m, *v).items()} for q, v in c[1].items()}
                    for c in case.cons]


def value(p: dict, point: list):
    return sum(x * prod(a ** b for a, b in zip(point, e)) for e, x in p.items())


def trees(folder: Path, wanted: tuple = CASE) -> list[tuple[list, str, int]]:
    """For every shared cell with v2 > 0: its generators (z, u, T, φ), its tree as a Lean term, the number of leaves."""
    pr, chart, built, lo, cells = load(folder)
    m, mo = chart.m, chart.mo
    n = next(n for n, case in enumerate(built[0][1]) if case.id == wanted)
    c1 = pr.c1_pair(lo["proved_for"])
    top = system(pr, m, built[0][1][n], c1)[0]
    result = []
    for (V, cases), leaf in cells[0]:
        case, phi = cases[n], leaf["phi"]
        assert leaf["den"] == 1048576
        P = pr.make_P(m, mo, case, phi, leaf["den"], case.id[0], [V[i][2] for i in range(mo)], c1)
        ours = [[*v[:3], phi[i] if i < mo else 0, *v[3:]] for i, v in enumerate(V)]
        tokens = iter(leaf["trees"][n])
        number = 0

        def bounds(c, f) -> str:
            k, low, high = c.bounds(m, case, [0])[0]
            row = lambda v: "[" + ", ".join(integer(x * y) for x, y in zip(v, f)) + "]"
            return f"(some ⟨{row(low)}, {row(high)}, {2 ** k}⟩)"

        def go(c, V, f, depth) -> str:
            nonlocal number
            t = next(tokens)
            if isinstance(t, list) and t[0] != "m":
                i, j, r, s = t
                a, b = pr.split_cell(c, m, i, j, r, s)
                # r V_i + s V_j of the program, in our generators, up to a factor
                ratio = Fraction(r * f[j]) / Fraction(s * f[i])
                x, y = ratio.numerator, ratio.denominator
                w = [x * p + y * q for p, q in zip(V[i], V[j])]
                new = next(Fraction(p, q) for p, q in zip(w[:3] + w[4:], a.V[j]) if q)
                left, right = list(V), list(V)
                left[j] = right[i] = w
                f1, f2 = list(f), list(f)
                f1[j] = f2[i] = new
                pad = "\n" + " " * min(depth, 30)
                return f"(.split {i} {j} {x} {y} [{', '.join(map(integer, w))}]{pad}{go(a, left, f1, depth + 1)}{pad}{go(b, right, f2, depth + 1)})"
            number += 1
            if t == "p":
                return f"(.pos {bounds(c, f) if 1 in c.P else 'none'})"
            if isinstance(t, int):
                return f"(.out {t} {bounds(c, f) if len(c.cons[t][1]) > 1 else 'none'})"
            _, den, items = t
            # The program divided its target by a common factor. One point is enough to find it.
            at = [2, 3, 5, 7, 11]
            q = next(iter(top))
            ratio = value(rescaled(dense(pr, m, *c.P[q]), f), at) / value(top[q], [sum(
                w * x for w, x in zip(at, column)) for column in zip(*V)])
            mus = []
            for t, parts in items:
                mu = {0: {}, 1: {}}
                for mask, entries in parts:
                    mono = pr.monos(m, case.D - c.cons[t][0] - mask)[0]
                    for index, x in entries:
                        mu[mask][mono[index]] = mu[mask].get(mono[index], 0) + x
                mus.append((t, rescaled(mu[0], f), rescaled(mu[1], f)))
            numbers = [Fraction(den * ratio)] + [Fraction(x) for _, a, b in mus for x in [*a.values(), *b.values()]]
            up = lcm(*(x.denominator for x in numbers))
            down = gcd(*(int(x * up) for x in numbers))
            fix = lambda p: {k: int(x * up) // down for k, x in p.items()}
            row = ", ".join(f"({t}, {lean_poly(fix(a))}, {lean_poly(fix(b))})" for t, a, b in mus)
            return f"(.mult {int(numbers[0] * up) // down} {bounds(c, f)} [{row}])"

        f = [Fraction(1)] * m
        text = go(pr.root_cell(V, m, case, P), ours, f, 2)
        assert next(tokens, None) is None
        result.append(([v[:4] for v in ours[:mo]], text, number))
    return result


def source(folder: Path) -> str:
    out = ["import SignCase", "", "/-!", "# The leaves of one sign case, as data, and the kernel's check of them", "",
           "Written by check.py from fixtures/certificate.json. Nothing here is trusted.", "-/", "",
           "namespace OneStep", "open Cone", ""]
    data = trees(folder)
    for i, (gens, tree, number) in enumerate(data, 1):
        cell = ", ".join("(" + ", ".join(map(str, g)) + ")" for g in gens)
        out += [f"def cell{i} : Cell := ⟨{cell}⟩", "", f"/-- {number} leaves -/", f"def tree{i} : Tree :=\n  {tree}", "",
                f"theorem ok{i} : check sys tree{i} cell{i}.root = true := by decide +kernel", ""]
    names = [f"cell{i}" for i in range(1, len(data) + 1)]
    out += ["/-- All shared cells of the certificate with `v2 > 0`. -/", f"def cells : List Cell := [{', '.join(names)}]", "",
            f"/-- **The sign case**: inequality (L) on every one of these cells, {sum(d[2] for d in data)} leaves in all. -/",
            "theorem sign_case : ∀ C ∈ cells, C.LeftBound := by",
            "  simp only [cells, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]",
            "  exact ⟨" + ", ".join(f"leftBound_of_check ok{i}" for i in range(1, len(data) + 1)) + "⟩", "",
            "#print axioms sign_case", "end OneStep", ""]
    return "\n".join(out)


def lean_surd(s: dict, n: int = 6) -> str:
    """A polynomial with root as a Lean term in the coordinates `f 0`, ..., nested as in Horner's rule."""
    def go(p, k) -> str:
        if not p:
            return "c 0"
        if k == n:
            return f"c {integer(p[(0,) * n])}"
        low = {e: x for e, x in p.items() if e[k] == 0}
        high = {(*e[:k], e[k] - 1, *e[k + 1:]): x for e, x in p.items() if e[k]}
        if not high:
            return go(low, k + 1)
        term = f"mul (f {k}) ({go(high, k)})"
        return f"add ({term}) ({go(low, k + 1)})" if low else term
    return f"({go(s.get(0, {}), 0)}, {go(s.get(1, {}), 0)})"


def probe(folder: Path, wanted: tuple, pick: int) -> tuple[str, int]:
    """Only for timing: another sign case, with polynomials copied from the program instead of derived from the flux, so
    it proves nothing about the scheme. Shared cell number `pick` among those with v2 > 0. Returns the Lean text and the leaves."""
    pr, chart, built, lo, _ = load(folder)
    case = next(case for case in built[0][1] if case.id == wanted)
    top, *cons = (lean_surd(s) for s in system(pr, chart.m, case, pr.c1_pair(lo["proved_for"])))
    out = ["import SignCase", "namespace OneStep", "open Cone Cone.Poly", "set_option maxRecDepth 100000",
           "set_option maxHeartbeats 0", "def other : System where", "  R := sys.R",
           f"  target f := {top}", "  cons f := [" + ",\n    ".join(cons) + "]"]
    data = trees(folder, wanted)[pick:pick + 1]
    for i, (gens, tree, _) in enumerate(data, 1):
        cell = ", ".join("(" + ", ".join(map(str, g)) + ")" for g in gens)
        out += [f"def cell{i} : Cell := ⟨{cell}⟩", f"def tree{i} : Tree :=\n  {tree}",
                f"theorem ok{i} : check other tree{i} cell{i}.root = true := by decide +kernel"]
    return "\n".join([*out, "end OneStep", ""]), sum(d[2] for d in data)
