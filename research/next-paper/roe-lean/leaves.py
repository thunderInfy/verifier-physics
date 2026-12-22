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
from functools import cache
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


@cache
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


def by_cell(folder: Path) -> list[tuple]:
    """(sign of v2, case, [(leaves by kind, multiplier entries) per shared cell], has a root) for the 24 sign cases."""
    _, _, built, _, cells = load(folder)
    out = []
    for (so, cases), part in zip(built, cells):
        for n, case in enumerate(cases):
            rows = []
            for _, x in part:
                ts = [t for t in x["trees"][n] if not (isinstance(t, list) and t[0] != "m")]
                mult = [t for t in ts if isinstance(t, list)]
                rows.append(({"out": sum(isinstance(t, int) for t in ts), "pos": ts.count("p"), "mult": len(mult)},
                             sum(len(e) for t in mult for _, parts in t[2] for _, e in parts)))
            out.append((so[0], case.id, rows, 1 in {**case.KD, **case.N}))
    return out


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


def trees(folder: Path, wanted: tuple, sign: int = 1, only: int | None = None) -> list[tuple[list, tuple]]:
    """For every shared cell with this sign of v2, or for cell `only` (from 1): the generators of its root and its tree. A
    tree is ("split", i, j, r, s, left, right) or (kind, Lean term)."""
    pr, chart, built, lo, cells = load(folder)
    side = 0 if sign > 0 else 1
    m, mo = chart.m, chart.mo
    n = next(n for n, case in enumerate(built[side][1]) if case.id == wanted)
    c1 = pr.c1_pair(lo["proved_for"])
    top = system(pr, m, built[side][1][n], c1)[0]
    result = []
    for (V, cases), leaf in cells[side] if only is None else cells[side][only - 1:only]:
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


def negative_source(folder: Path) -> str:
    data = trees(folder, ("R", (1,), 0), -1)
    out = ["import SignCase", "", "/-! The shared cells of the certificate with `v2 < 0`, written in `(|v2|, T)`. Written by check.py. Nothing here is",
           "trusted. -/", "", "namespace OneStep", ""]
    out += [f"def negCell{k} : Cell := {cell(gens)}" for k, (gens, _) in enumerate(data, 1)]
    names = ", ".join(f"negCell{k}" for k in range(1, len(data) + 1))
    return "\n".join([*out, "", f"def negCells : List Cell := [{names}]", "", "end OneStep", ""])


# The 24 cases by name, in the order of the certificate: L or R, the signs of v2 and v_j as p or m, the program's number.
def lean_case(sign: int, case: tuple) -> str:
    """The case as a term of type `Case` in Systems.lean."""
    face, (nb,), n = case
    wave = ("mixed", ("pos" if sign > 0 else "neg") if nb == sign else "neg", "pos", "crossed")[n]
    return f"(Case.mk {' '.join(str(x).lower() for x in (face == 'R', sign > 0, nb > 0))} .{wave})"


def case_name(sign: int, case: tuple) -> str:
    return f"{case[0]}{'p' if sign > 0 else 'm'}{'p' if case[1][0] > 0 else 'm'}{case[2]}"


def cell_module(sign: int, case: tuple, k: int, gens: list, tree: tuple) -> str:
    """The check of shared cell `k` in any case, under the system of Systems.lean."""
    name, system_name = case_name(sign, case), lean_case(sign, case) + ".system"
    lines, kinds = nodes(gens, tree, system_name)
    root = ("cell" if sign > 0 else "negCell") + str(k)
    return "\n".join(["import Systems", "import " + ("Cells" if sign > 0 else "CellsNeg"), "",
                      f"namespace OneStep.{name}_{k}", "open Cone Cone.Poly", "", *lines, "",
                      f"theorem ok : Passes {system_name} {root}.root := n{len(kinds)}", "", f"end OneStep.{name}_{k}", ""])


def module(face: str, k: int, gens: list, tree: tuple) -> str:
    """The check of one shared cell in one sign case."""
    _, file, system_name, _ = CASES[face]
    lines, kinds = nodes(gens, tree, system_name)
    return "\n".join([f"import {file}", "import Cells", "",
                      f"/-! Cell {k}, {sum(x != 'split' for x in kinds)} leaves. Written by check.py. Nothing here is trusted. -/", "",
                      f"namespace OneStep.{face}{k}", "open Cone Cone.Poly", "", *lines, "",
                      f"theorem ok : Passes {system_name} cell{k}.root := n{len(kinds)}", "", f"end OneStep.{face}{k}", ""])


def outer_source(folder: Path) -> str:
    """The cuts of the outer certificate, as data for Coverage.lean. A dropped piece carries a constraint of the certificate,
    `T - z - v2` (0) or `T - z + v2` (1); here they are written in `|v2|`."""
    lo = load(folder)[3]
    out = ["import Coverage", "import Cells", "import CellsNeg", "",
           "/-! The cuts of the certificate that lead to the shared cells. Written by check.py. `Cut.check` checks them. -/", "",
           "namespace OneStep", ""]
    for side, (name, cells) in enumerate((("cut", "cells"), ("negCut", "negCells"))):
        tokens, kept = iter(lo["outer"][side]), iter(range(100))

        def go(V, indent) -> str:
            t = next(tokens)
            if isinstance(t, dict):
                return f"{indent}(.keep {next(kept)})"
            if isinstance(t, int):
                return f"{indent}(.drop {integer(1 if t == side else -1)})"
            i, j, r, s = t
            w = [r * x + s * y for x, y in zip(V[i], V[j])]
            left, right = list(V), list(V)
            left[j] = right[i] = w
            a, b = go(left, indent + "  "), go(right, indent + "  ")
            return f"{indent}(.split {i} {j} {r} {s} {w}\n{a}\n{b})"

        out += [f"def {name} : Cut :=", go([[1, 0, 0], [0, 1, 0], [0, 0, 1]], "  "), "",
                f"theorem {name}_ok : {name}.check {cells} start = true := by decide +kernel", ""]
        assert next(tokens, None) is None
    return "\n".join([*out, "#print axioms cut_ok", "#print axioms negCut_ok", "end OneStep", ""])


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


# Two cells with v2 < 0 that bound the cost: the most leaves of all, and the most leaves among the cases with a root.
LARGEST = [(-1, ("R", (1,), 1), 3), (-1, ("R", (1,), 0), 2)]


def smallest(folder: Path) -> list[tuple]:
    """(sign of v2, case, k, leaves by kind) for the 22 cases that are not proved: the first cell with the fewest leaves."""
    out = []
    for sign, case, rows, _ in by_cell(folder):
        if not (sign == 1 and case in (LEFT, RIGHT)):
            k = min(range(len(rows)), key=lambda k: sum(rows[k][0].values()))
            out.append((sign, case, k + 1, rows[k][0]))
    return out


def single(folder: Path, sign: int, case: tuple, k: int) -> dict[str, str]:
    """{module: text} for one cell of any case."""
    return {f"{case_name(sign, case)}_{k}": cell_module(sign, case, k, *trees(folder, case, sign, k)[0])}


def ordered(folder: Path) -> list[tuple]:
    """The rows of `by_cell` in the order of `cases` in Systems.lean. `cases_eq` in Lower.lean checks this order in Lean."""
    return sorted(by_cell(folder), key=lambda r: (-r[0], r[1][0] == "L", r[1][1][0] != r[0], r[1][2]))


def crossed(case: tuple) -> bool:
    return case[2] == 3


def cell_name(sign: int, case: tuple, k: int) -> str:
    """The module of a cell. Two cases were built first, under `sys` and `sysR`, and keep their names."""
    old = {LEFT: "Left", RIGHT: "Right"}.get(case) if sign > 0 else None
    return f"{old}{k}" if old else f"{case_name(sign, case)}_{k}"


def every_cell(folder: Path) -> dict[str, str]:
    """{module: text} for every shared cell of the 20 cases that are possible, the slowest known cell first, then by size."""
    out, size = {}, {}
    for sign, case, rows, _ in ordered(folder):
        if crossed(case):
            continue
        for k, ((gens, tree), (kinds, entries)) in enumerate(zip(trees(folder, case, sign), rows, strict=True), 1):
            name = cell_name(sign, case, k)
            out[name] = cell_module(sign, case, k, gens, tree) if "_" in name else module(name[:-1], k, gens, tree)
            size[name] = sum(kinds.values()) + entries
    return {name: out[name] for name in sorted(out, key=lambda n: (n != "Lpm0_8", -size[n]))}


def lower_source(folder: Path) -> str:
    """The lower bound without a hypothesis. A cell that is missing here leaves a goal open, and Lean rejects the module."""
    rows = ordered(folder)
    used = [(sign, case, len(cells)) for sign, case, cells, _ in rows if not crossed(case)]
    names = [cell_name(sign, case, k) for sign, case, number in used for k in range(1, number + 1)]
    out = [*(f"import {name}" for name in names), "import LowerBound", "import Failing", "", "/-!",
           "# The lower bound 333/400, and the whole result about the bytes of the problem file", "",
           f"Written by check.py. All {len(names)} shared cells of the {len(used)} sign cases that are possible go into "
           "`lower_of_used_leaves`.", "-/", "", "namespace OneStep", "open Cone", ""]
    for sign, case, number in used:
        two = {LEFT: "system_sys", RIGHT: "system_sysR"}.get(case) if sign > 0 else None
        cells = "cells" if sign > 0 else "negCells"
        out += [f"theorem {case_name(sign, case)} : ∀ C ∈ {cells}, Passes {lean_case(sign, case)}.system C.root := by",
                *([f"  rw [{two}]"] if two else []),
                f"  simp only [{cells}, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]",
                "  exact ⟨" + ", ".join(f"{cell_name(sign, case, k)}.ok" for k in range(1, number + 1)) + "⟩", ""]
    out += ["/-- The cases of the certificate are `cases`, in this order. -/", "theorem cases_eq : cases = [",
            ",\n".join("    " + lean_case(sign, case)[1:-1] for sign, case, *_ in rows) + "] := rfl", "",
            "/-- The hypothesis of `lower_of_used_leaves`, which excludes the four crossed cases. -/",
            "theorem all_pass : ∀ k ∈ cases, k.wave ≠ .crossed → ∀ C ∈ cellsOf k.mid, Passes k.system C.root := by",
            "  rw [cases_eq]", "  exact"]
    out += ["    List.forall_mem_cons.2 ⟨" + ("fun h => absurd rfl h" if crossed(case) else f"fun _ => {case_name(sign, case)}")
            + "," for sign, case, *_ in rows]
    out += ["    List.forall_mem_nil _" + "⟩" * len(rows), "",
            "/-- **The lower bound.** One step of the scheme in the file keeps the depth positive if `lam * S ≤ 333/400`. -/",
            "theorem lower : p.LowerBound (333 / 400) := lower_of_used_leaves all_pass", "",
            "/-- **The whole result**, about the bytes of the file: what they say, the lower bound, and a failing case above it. -/",
            "theorem result : ∃ p, readProblem bytes = some p ∧ p.LowerBound (333 / 400) ∧ p.FailingCase (442853 / 500000) :=",
            "  ⟨p, reads, lower, failing⟩", "", "#print axioms lower", "#print axioms result", "end OneStep", ""]
    return "\n".join(out)
