"""From the certificate to the Lean files in cells/, for two sign cases with v2 > 0 and v_j < 0. LEFT is the left face with
both wave speeds positive, RIGHT the right face with one wave speed of each sign.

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

# (face, sign of v_j, number of the wave-speed case) in the numbering of the program, and the names in Lean
LEFT, RIGHT = ("L", (-1,), 2), ("R", (-1,), 0)
CASES = {"Left": (LEFT, "SignCase", "sys", "leftBound_of_check"),
         "Right": (RIGHT, "RightCase", "sysR", "rightBound_of_check")}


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
    """(sign of v2, case, leaves by kind, multiplier entries, whether the root is in the target) for the 24 sign cases.
    The entries are the stored coefficients of the multipliers."""
    _, _, built, _, cells = load(folder)
    rows = []
    for (so, cases), part in zip(built, cells):
        for n, case in enumerate(cases):
            ts = [t for _, x in part for t in x["trees"][n] if not (isinstance(t, list) and t[0] != "m")]
            mult = [t for t in ts if isinstance(t, list)]
            rows.append((so[0], case.id, {"mult": len(mult), "out": sum(isinstance(t, int) for t in ts), "pos": ts.count("p")},
                         sum(len(e) for t in mult for _, parts in t[2] for _, e in parts), 1 in {**case.KD, **case.N}))
    return rows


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
    """[target, constraint 0, ...] of a sign case, each {power of q: polynomial in (z, u, T, φ, a, y)}. For LEFT and
    RIGHT this is what `sys` and `sysR` say, in the same units."""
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


def trees(folder: Path, wanted: tuple) -> list[tuple[list, tuple]]:
    """For every shared cell with v2 > 0: the generators of its root and its tree. A tree is ("split", i, j, r, s, left,
    right) or (kind, Lean term)."""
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

        def bounds(c, f) -> str:
            k, low, high = c.bounds(m, case, [0])[0]
            row = lambda v: "[" + ", ".join(integer(x * y) for x, y in zip(v, f)) + "]"
            return f"(some ⟨{row(low)}, {row(high)}, {2 ** k}⟩)"

        def go(c, V, f) -> tuple:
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
                return "split", i, j, x, y, go(a, left, f1), go(b, right, f2)
            if t == "p":
                return "pos", f"(.pos {bounds(c, f) if 1 in c.P else 'none'})"
            if isinstance(t, int):
                return "out", f"(.out {t} {bounds(c, f) if len(c.cons[t][1]) > 1 else 'none'})"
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
            return "mult", f"(.mult {int(numbers[0] * up) // down} {bounds(c, f)} [{row}])"

        f = [Fraction(1)] * m
        tree = go(pr.root_cell(V, m, case, P), ours, f)
        assert next(tokens, None) is None
        result.append((ours, tree))
    return result


def rows(V: list) -> str:
    return "[" + ", ".join("[" + ", ".join(map(integer, v)) + "]" for v in V) + "]"


def cell(gens: list) -> str:
    return "⟨" + ", ".join("(" + ", ".join(map(str, v[:4])) + ")" for v in gens[:3]) + "⟩"


def nodes(gens: list, tree: tuple, name: str) -> tuple[list[str], list[str]]:
    """One theorem per node, children first, and the kind of each. The generators are worked out here, from the root."""
    lines, kinds = [], []

    def go(V, t) -> str:
        if t[0] == "split":
            _, i, j, r, s, a, b = t
            w = [r * x + s * y for x, y in zip(V[i], V[j])]
            left, right = list(V), list(V)
            left[j] = right[i] = w
            a, b = go(left, a), go(right, b)
            proof = f".split {i} {j} {r} {s} [{', '.join(map(integer, w))}] (by decide +kernel) {a} {b}"
        else:
            proof = f".leaf {t[1]} (by decide +kernel)"
        kinds.append(t[0])
        lines.append(f"theorem n{len(kinds)} : Passes {name} {rows(V)} :=\n  {proof}")
        return f"n{len(kinds)}"

    go(gens, tree)
    return lines, kinds


def cells_source(folder: Path) -> str:
    data = trees(folder, LEFT)
    out = ["import SignCase", "", "/-! The shared cells of the certificate with `v2 > 0`. Written by check.py. Nothing here is trusted. -/", "",
           "namespace OneStep", ""]
    out += [f"def cell{k} : Cell := {cell(gens)}" for k, (gens, _) in enumerate(data, 1)]
    names = ", ".join(f"cell{k}" for k in range(1, len(data) + 1))
    return "\n".join([*out, "", f"def cells : List Cell := [{names}]", "", "end OneStep", ""])


def module(face: str, k: int, gens: list, tree: tuple) -> str:
    """The check of one shared cell in one sign case."""
    _, file, system_name, _ = CASES[face]
    lines, kinds = nodes(gens, tree, system_name)
    return "\n".join([f"import {file}", "import Cells", "",
                      f"/-! Cell {k}, {sum(x != 'split' for x in kinds)} leaves. Written by check.py. Nothing here is trusted. -/", "",
                      f"namespace OneStep.{face}{k}", "open Cone Cone.Poly", "", *lines, "",
                      f"theorem ok : Passes {system_name} cell{k}.root := n{len(kinds)}", "", f"end OneStep.{face}{k}", ""])


def last_source(number: int) -> str:
    out = [*(f"import {face}{k}" for face in CASES for k in range(1, number + 1)), "",
           "/-! Two sign cases on every shared cell with `v2 > 0`. Written by check.py. -/", "", "namespace OneStep", ""]
    for name, face, text in (("sign_case", "Left", "Inequality (L), both wave speeds positive, no root in the target."),
                             ("hard_sign_case", "Right", "Inequality (R), one wave speed of each sign, with the root.")):
        out += [f"/-- {text} -/", f"theorem {name} : ∀ C ∈ cells, C.{face}Bound := by",
                "  simp only [cells, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]",
                "  exact ⟨" + ",\n    ".join(f"{CASES[face][3]} {face}{k}.ok" for k in range(1, number + 1)) + "⟩", ""]
    return "\n".join([*out, "#print axioms sign_case", "#print axioms hard_sign_case", "end OneStep", ""])


def sources(folder: Path) -> dict[str, str]:
    """{module: text} of everything in cells/, in the order of the build."""
    out = {"Cells": cells_source(folder)}
    for face, (case, *_) in CASES.items():
        data = trees(folder, case)
        out |= {f"{face}{k}": module(face, k, *d) for k, d in enumerate(data, 1)}
    return out | {"SignCases": last_source(len(data))}
