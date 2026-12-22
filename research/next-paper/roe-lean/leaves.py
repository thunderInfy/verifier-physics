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


def target(V: list) -> dict:
    """The target of `sys` in SignCase.lean in the weights of the generators V, coordinates (z, u, T, φ, a, y)."""
    def times(p, row):
        out = {}
        for e, x in p.items():
            for i, y in enumerate(row):
                if y:
                    k = tuple(a + (i == j) for j, a in enumerate(e))
                    out[k] = out.get(k, 0) + x * y
        return out
    z, u, T, phi, a, y = map(list, zip(*V))
    one = {(0,) * len(V): 1}
    first = times(times(times(one, [1048576000000 * s - 832563 * t for s, t in zip(T, phi)]), z), z)
    second = times(times(times(one, a), a), y)
    return {k: v for k in first | second if (v := first.get(k, 0) - 873005580288 * second.get(k, 0))}


def trees(folder: Path) -> list[tuple[list, str, int]]:
    """For every shared cell with v2 > 0: its generators (z, u, T, φ), its tree as a Lean term, the number of leaves."""
    pr, chart, built, lo, cells = load(folder)
    m, mo = chart.m, chart.mo
    n = next(n for n, case in enumerate(built[0][1]) if case.id == CASE)
    result = []
    for (V, cases), leaf in cells[0]:
        case, phi = cases[n], leaf["phi"]
        assert leaf["den"] == 1048576
        P = pr.make_P(m, mo, case, phi, leaf["den"], case.id[0], [V[i][2] for i in range(mo)], pr.c1_pair(lo["proved_for"]))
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
                return f"(.split {i} {j} {x} {y}{pad}{go(a, left, f1, depth + 1)}{pad}{go(b, right, f2, depth + 1)})"
            number += 1
            if t == "p":
                return "(.pos none)"
            if isinstance(t, int):
                return f"(.out {t} {bounds(c, f) if len(c.cons[t][1]) > 1 else 'none'})"
            _, den, items = t
            theirs, mine = rescaled(dense(pr, m, *c.P[0]), f), target(V)
            assert set(c.P) == {0} and theirs.keys() == mine.keys()
            ratio = {Fraction(theirs[k], 1) / mine[k] for k in mine}
            assert len(ratio) == 1
            (ratio,) = ratio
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
