"""Usage: uv run python papers/scheme-claims/paper_numbers.py [NAME ...]

Every number in main.tex that is not asserted by a test comes from one function here. A
\\repro{paper_numbers.py::NAME} marker in the paper names the function; with no arguments the script runs
them all and prints `NAME.key: value` lines. Nothing here is trusted code: it calls the checker and
prints what the checker returns, and the paper copies the output.
"""
from __future__ import annotations

import collections
import hashlib
import json
import math
import os
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

from physverify.schemes import bench, check, checks, fixedjump, limiters, linear, load
from physverify.schemes import poly as P

ROOT = Path(__file__).resolve().parents[2]
S = ROOT / "schemes"
G = ROOT / "specs" / "generated" / "burgers"     # the scheme rows generated from specs/burgers.json
B = ROOT / "benchmark" / "scheme-claims"
HERE = Path(__file__).resolve().parent
# the measured Lean runs the paper reads, each named: a newer store next to them must not move the paper
PAPER_STORE = HERE / "lean_measured_b2cafbe.json"   # the paper's pin (the held-out commit): every Lean number
MAIN_STORE = HERE / "lean_measured_key_ace812d0dd0d.json"   # the "on main" sentences only: carried at the same key from e8192c5 (0 re-run)
FIXED_STORE = HERE / "lean_measured_fee9d14.json"   # the run at which the pin's two failures were first accepted
MAIN_MEASURED_STORE = HERE / "lean_measured_e8192c5.json"   # the run whose records MAIN_STORE holds (its `measured_store`)
# No number may be the id of a commit made on the branch that changes it. The merge gate rebases a branch onto
# main, after which the ids of its commits do not exist; a rebase keeps contents, so what must follow the code is
# tied to it by git tree ids. Hence: a carried MAIN_STORE is named after its Lean key (measure_lean.carried_path),
# lean_current() gives no commit for it, and no number is a commit read from the history at the head of a branch
# (the twin of the measured run and the last data commit were, until 2026-12-11; see measured_twin).


def _with(name: str, **claims) -> dict:
    spec = load(G / f"{name}.json")
    spec["claims"] = {**spec.get("claims", {}), **claims}
    return spec


def _counterexample(r: dict) -> dict:
    w = r["witness"]["counterexample"]
    return {"lam": w["lam"], "state": ", ".join(w["state (um1, u0, up1)"]), "raised": w["increased"],
            "by": w["by"], "H before": w["H before"], "H after": w["H after"]}


def rusanov_hand_pair() -> dict:
    """The pair we found by hand: lam = 9/10, raise u0 from 1 to 101/100 (the spec's own normal form)."""
    H = P.from_expr(checks.update(load(G / "rusanov.json")))
    at = lambda *s: P.evaluate(H, dict(zip(("um1", "u0", "up1", "lam"), map(Fraction, s))))
    a, b = at(1, 1, "-9/10", "9/10"), at(1, "101/100", "-9/10", "9/10")
    out = {"H(1, 1, -9/10)": str(a), "H(1, 101/100, -9/10)": str(b), "decreases": str(b < a),
           "lam*max|u|": str(Fraction(9, 10) * Fraction(101, 100))}
    # the two fluxes behind each value, from Rusanov's formula written out here (not the spec's normal form); the
    # update rebuilt from them must be the spec's H
    F = lambda x, y: (x * x / 2 + y * y / 2) / 2 - max(abs(x), abs(y)) * (y - x) / 2
    lam, um1, up1 = Fraction(9, 10), Fraction(1), Fraction(-9, 10)
    for name, u0, h in (("before", Fraction(1), a), ("after", Fraction(101, 100), b)):
        left, right = F(um1, u0), F(u0, up1)
        assert u0 - lam * (right - left) == h
        out[f"left flux, {name}"], out[f"right flux, {name}"] = str(left), str(right)
    return out


def rusanov_bounds() -> dict:
    """The monotonicity check on Rusanov's update at the claimed bounds 1, 1/2, 334/1000 and 1/3."""
    out = {}
    for c in ("1", "1/2", "334/1000", "1/3"):
        r = checks.monotonicity(_with("rusanov", monotone_cfl=c))
        out[f"c={c} status"] = r["status"]
        if r["status"] == checks.REFUTED:
            out.update({f"c={c} {k}": v for k, v in _counterexample(r).items()})
        else:
            cells = r["witness"]["cells"]
            certs = [p["certificate"] for cell in cells for p in cell["partials"].values()]
            out[f"c={c} cells"] = str(len(cells))
            out[f"c={c} partials certified"] = str(len(certs))
            out[f"c={c} Farkas identities"] = str(sum(isinstance(x, dict) and "farkas" in x for x in certs))
    return out


PAIR_334 = ("-834499/2500000", "834833/2500000", "-834499/2500000")   # the checker's pair at c = 334/1000


def _rusanov_du0(um1, u0, up1, lam="1") -> Fraction:
    """dH/du_i of the spec's own update at a state where raising u_i keeps the sign cell (u_i >= 0,
    u_{i+-1} <= 0, |u_{i+-1}| <= u_i). There H is quadratic in u_i, so the one-sided three-point
    difference is the exact derivative; the third difference is checked to be zero."""
    H = P.from_expr(checks.update(load(G / "rusanov.json")))
    h = Fraction(1, 1000)
    f = [P.evaluate(H, {"um1": Fraction(um1), "u0": Fraction(u0) + k * h, "up1": Fraction(up1), "lam": Fraction(lam)})
         for k in range(4)]
    assert f[3] - 3 * f[2] + 3 * f[1] - f[0] == 0, "H is not quadratic in u_i here"
    return (-3 * f[0] + 4 * f[1] - f[2]) / (2 * h)


def rusanov_sharp_family() -> dict:
    """The sharp monotone bound 1/3. On the cell u_i >= 0, u_{i+-1} <= 0, |u_{i+-1}| <= u_i both alphas
    equal u_i, so dH/du_i = 1 - 2 w_i + (w_{i-1} + w_{i+1})/2 (w = lam u); at w_i = c, w_{i+-1} = -c this
    is 1 - 3c. Evaluated exactly from the spec's update at lam = 1."""
    out = {}
    for c in ("1/3", "334/1000", "1/2", "1"):
        x = Fraction(c)
        out[f"dH/du_i at c={c}"] = str(_rusanov_du0(-x, x, -x))
        out[f"1 - 3c at c={c}"] = str(1 - 3 * x)
    um1, u0, up1 = map(Fraction, PAIR_334)
    out["checker pair at 334/1000 in the cell"] = str(u0 >= 0 >= um1 and -um1 <= u0 and up1 == um1)
    out["dH/du_i at the checker pair"] = str(_rusanov_du0(um1, u0, up1))
    out["closed form at the checker pair"] = str(1 - 2 * u0 + (um1 + up1) / 2)
    return out


SHARP_RECORD = ROOT / "parametric" / "burgers-rusanov-monotone-sharp.record.json"


def rusanov_monotone_sharp() -> dict:
    """The parametric check `monotonicity_sharp` (no bound c > 1/3 keeps Rusanov's Burgers update monotone), from
    its record (written by tools/parametric_record.py) and from tests/test_monotone_sharp.py, which evaluates the
    witness family at the rational values CS (tests only)."""
    rec = json.loads(SHARP_RECORD.read_text(encoding="utf-8"))
    row, thms = rec["row"], rec["theorems"]
    assert row["check"] == "monotonicity_sharp" and row["status"] == "VERIFIED"
    accepted = [t["name"] for t in thms if t["lean"]["accepted"]]
    assert all(set(t["lean"]["axioms"]) <= {"propext", "Classical.choice", "Quot.sound"} for t in thms)
    cs = _test_module("test_monotone_sharp").CS
    assert len(set(cs)) == len(cs) and all(c > Fraction(1, 3) for c in cs)
    return {"guarantee": row["guarantee"],
            "facts decided exactly": len(row["witness"]["facts (each a polynomial in t of one sign on t > 0)"]),
            "theorems": len(thms), "theorems accepted": len(accepted),
            "rational c tested": len(cs), "smallest c tested": str(min(cs)), "largest c tested": str(max(cs))}


RUSANOV_SHARP_TEX = HERE / "rusanov_sharp_figure.tex"


def _rusanov_sharp_tex(bounds: dict | None = None, family: dict | None = None) -> str:
    """One TikZ plot for the worked example: the middle partial along the family w_i = c, w_{i+-1} = -c, which is
    the line 1 - 3c, with the bounds the checker was asked about marked by its verdict. Every plotted value is the
    spec's own partial (rusanov_sharp_family) and every verdict the check's (rusanov_bounds)."""
    bounds, family = bounds or rusanov_bounds(), family or rusanov_sharp_family()
    X, Y = 9.0, 1.3                                 # cm per unit of c, cm per unit of the partial
    pt = lambda c, v: f"({X * float(c):.3f},{Y * float(v):.3f})"
    out = ["% generated from the checker's verdicts by `paper_numbers.py --write-table`; do not edit",
           "\\begin{tikzpicture}[font=\\footnotesize]",
           f"\\draw[->,black!60] (0,0) -- ({X * 1.08:.2f},0) node[right] {{$c$}};",
           f"\\draw[->,black!60] (0,{-2.15 * Y:.2f}) -- (0,{1.25 * Y:.2f}) node[above] {{$\\partial H/\\partial u_i = 1 - 3c$}};",
           f"\\draw[thick] {pt(0, 1)} -- {pt(1, -2)};",
           f"\\node[left] at {pt(0, 1)} {{$1$}}; \\node[left] at {pt(0, 0)} {{$0$}};"]
    place = {"1/3": ("above right", "$\\tfrac13$"), "334/1000": ("below left", "$\\tfrac{334}{1000}$"),
             "1/2": ("above right", "$\\tfrac12$"), "1": ("above right", "$1$")}
    for c, (anchor, label) in place.items():
        v, status = Fraction(family[f"dH/du_i at c={c}"]), bounds[f"c={c} status"]
        assert v == 1 - 3 * Fraction(c)
        mark = "fill=white" if status == checks.VERIFIED else "fill=black"
        out.append(f"\\draw[{mark}] {pt(Fraction(c), v)} circle (2pt);")
        out.append(f"\\node[{anchor}, align=left] at {pt(Fraction(c), v)} {{{label}: {VERDICT_TEX[status]}}};")
    return "\n".join(out + ["\\end{tikzpicture}"]) + "\n"


RUSANOV_LINE_TEX = HERE / "rusanov_line_figure.tex"
# the Lean theorem of the sharp record, up to its update H: the figure's shaded label says this and no more
SHARP_STATEMENT_HEAD = ("∀ c : ℝ, ((1 : ℝ) / 3) < c → ¬ (∀ lam : ℝ, 0 < lam → PhysVerify.Scheme.MonotoneOn3 "
                        "(fun x : ℝ => 0 ≤ c + ((-1 : ℝ) * lam * x) ∧ 0 ≤ c + (lam * x)) (fun um1 u0 up1 : ℝ => ")


def _rusanov_line_tex(bounds: dict | None = None) -> str:
    """Section 2's number line for the bound c of "monotone for CFL <= c": the checker's verdict at each bound it was
    asked about (rusanov_bounds), each refutation with its state, and c > 1/3 shaded with the statement of the Lean
    theorem of the sharp record (SHARP_RECORD), which the function reads and checks. 334/1000 is 1/1500 right of 1/3,
    so a zoom below the line shows the two."""
    bounds = bounds or rusanov_bounds()
    rec = json.loads(SHARP_RECORD.read_text(encoding="utf-8"))
    thm = rec["theorems"][0]
    assert rec["row"]["guarantee"] == "proven (Lean)" and thm["lean"]["accepted"]
    assert thm["statement"].startswith(SHARP_STATEMENT_HEAD)
    assert set(thm["lean"]["axioms"]) <= {"propext", "Classical.choice", "Quot.sound"}
    third, c334 = Fraction(1, 3), Fraction(334, 1000)
    st = lambda c: bounds[f"c={c} status"]
    assert st("1/3") == checks.VERIFIED and st("334/1000") == st("1/2") == st("1") == checks.REFUTED
    q = lambda s: (lambda f: f"{'-' if f < 0 else ''}\\tfrac{{{abs(f.numerator)}}}{{{f.denominator}}}"
                   if f.denominator > 1 else str(f))(Fraction(s))
    state = lambda c: ", ".join(q(s) for s in bounds[f"c={c} state"].split(", "))
    assert all(bounds[f"c={c} raised"] == "u0" for c in ("1", "1/2", "334/1000"))
    pair = lambda c: (f"$\\lambda = {q(bounds[f'c={c} lam'])}$, $(u_{{i-1}}, u_i, u_{{i+1}})$\\\\$= ({state(c)})$;\\\\"
                      f"raising $u_i$ by ${q(bounds[f'c={c} by'])}$ lowers $H$")
    X, END = 12.4, Fraction(11, 10)                 # cm per unit of c; the line runs from 0 to 1.1
    x = lambda c: f"{X * float(c):.4f}"
    mark = lambda c: "fill=white" if st(c) == checks.VERIFIED else "fill=black"
    out = ["% generated from the checker's verdicts and the sharp record by `paper_numbers.py --write-table`; do not edit",
           "\\begin{tikzpicture}[font=\\scriptsize,>={Stealth[length=4pt]}]",
           f"\\fill[black!12] ({x(third)},-0.13) rectangle ({x(END)},0.13);",
           f"\\draw[->] (0,0) -- ({X * float(END) + 0.3:.4f},0) node[right] {{$c$}};"]
    for c, lab in ((0, "$0$"), (third, "$\\tfrac13$"), (Fraction(1, 2), "$\\tfrac12$"), (1, "$1$")):
        out.append(f"\\draw ({x(c)},0.13) -- ({x(c)},-0.13) node[below,inner sep=2pt] {{{lab}}};")
    out += [f"\\draw[{mark('1/3')}] ({x(third)},0) circle (2.2pt);",
            f"\\node[anchor=south east,align=right,inner sep=2pt] at ({x(third)},0.25) {{$c = \\tfrac13$: {VERDICT_TEX[st('1/3')]}\\\\"
            f"{bounds['c=1/3 cells']} sign cells, {bounds['c=1/3 partials certified']} partials\\\\"
            f"certified by Farkas identities}};",
            f"\\draw[black!50] ({x(third)},0.25) -- ({x(third)},0.1);"]
    for c, cv in (("1/2", Fraction(1, 2)), ("1", Fraction(1))):
        out += [f"\\draw[{mark(c)}] ({x(cv)},0) circle (2.2pt);",
                f"\\node[anchor=south,align=center,inner sep=2pt] at ({x(cv)},0.25) {{$c = {q(c)}$: {VERDICT_TEX[st(c)]}\\\\{pair(c)}}};",
                f"\\draw[black!50] ({x(cv)},0.25) -- ({x(cv)},0.1);"]
    # the zoom: [1/3 - 1/1500, 334/1000 + 1/1500] drawn 7 cm wide below the line
    lo, hi, W, Y0, X0 = third - Fraction(1, 1500), c334 + Fraction(1, 1500), 7.0, -2.2, 0.6
    z = lambda c: f"{X0 + W * float((c - lo) / (hi - lo)):.4f}"
    gap = c334 - third
    out += [f"\\draw[black!50] ({x(third)},-0.55) -- ({X0:.4f},{Y0 + 0.2:.4f});",
            f"\\draw[black!50] ({x(third)},-0.55) -- ({X0 + W:.4f},{Y0 + 0.2:.4f});",
            f"\\fill[black!12] ({z(third)},{Y0 - 0.13:.4f}) rectangle ({X0 + W:.4f},{Y0 + 0.13:.4f});",
            f"\\draw ({X0:.4f},{Y0:.4f}) -- ({X0 + W:.4f},{Y0:.4f});"]
    for c, cv, lab in (("1/3", third, "$\\tfrac13$"), ("334/1000", c334, "$\\tfrac{334}{1000}$")):
        out += [f"\\draw ({z(cv)},{Y0 + 0.13:.4f}) -- ({z(cv)},{Y0 - 0.13:.4f});",
                f"\\draw[{mark(c)}] ({z(cv)},{Y0:.4f}) circle (2.2pt);",
                f"\\node[anchor=north {'east' if cv == third else 'west'},inner sep=3pt] at ({z(cv)},{Y0 - 0.1:.4f}) "
                f"{{{lab}: {VERDICT_TEX[st(c)]}}};"]
    out += [f"\\draw[<->] ({z(third)},{Y0 + 0.3:.4f}) -- ({z(c334)},{Y0 + 0.3:.4f}) node[midway,above,inner sep=1pt] {{${q(gap)}$}};",
            f"\\node[anchor=north west,align=left,inner sep=1pt] at ({X0:.4f},{Y0 - 0.6:.4f}) {{Zoom, $c$ from $\\tfrac13 - {q(third - lo)}$ to $\\tfrac{{334}}{{1000}} + {q(hi - c334)}$. At $c = \\tfrac{{334}}{{1000}}$:\\\\"
            f"{pair('334/1000')}}};",
            f"\\node[anchor=north west,align=left,text width=7.4cm,inner sep=1pt] at ({X0 + W + 0.3:.4f},{Y0 + 0.55:.4f}) "
            "{\\textbf{Shaded}, every $c > \\tfrac13$: Lean accepts, from its standard axioms,\\\\"
            "\\mbox{$\\forall c \\in \\mathbb{R},\\ \\tfrac13 < c \\to \\neg\\bigl(\\forall \\lambda > 0,\\ "
            "\\mathtt{MonotoneOn3}\\ (\\lambda|u| \\le c)\\ H\\bigr)$}\\\\"
            "with $H$ the spec's own update (label ``proven (Lean)'')};"]
    return "\n".join(out + ["\\end{tikzpicture}"]) + "\n"


def _rusanov_c1_cell(um1: Fraction, u0: Fraction, up1: Fraction, lam: Fraction):
    """(H, atoms) of the sign cell of the spec's update that holds the state with every atom strictly positive:
    on {atom >= 0} the update equals the polynomial H (checks.sign_cells, the split the monotonicity check uses)."""
    at = {"um1": um1, "u0": u0, "up1": up1, "lam": lam}
    cells = [(H, atoms) for H, atoms in checks.sign_cells(checks.update(load(G / "rusanov.json")))
             if all(P.evaluate(x, at) > 0 for x in atoms)]
    assert len(cells) == 1, "the state is not strictly inside exactly one sign cell"
    return cells[0]


def _rusanov_c1_samples(lo: Fraction, hi: Fraction, n: int = 96) -> list:
    """n evenly spaced exact rationals u in [lo, hi] (both ends included) with the spec's own update H at
    (u_{i-1}, u, u_{i+1}, lam) of the checker's witness at c = 1: the normal form of the update is evaluated, not
    a closed form and not the cell's polynomial. The figure's curves are drawn through these points."""
    w = _counterexample(checks.monotonicity(_with("rusanov", monotone_cfl="1")))
    um1, _, up1 = map(Fraction, w["state"].split(", "))
    H = P.from_expr(checks.update(load(G / "rusanov.json")))
    us = [lo + (hi - lo) * Fraction(k, n - 1) for k in range(n)]
    return [(u, P.evaluate(H, {"um1": um1, "u0": u, "up1": up1, "lam": Fraction(w["lam"])})) for u in us]


C1_WINDOW = (Fraction(-1, 200), Fraction(3, 200))      # panel B of the figure: u_i from u0 - 1/200 to u0 + 3/200


def rusanov_c1_mechanism() -> dict:
    """Why the checker's pair at c = 1 decreases. The state lies in the sign cell u_{i-1} >= u_i >= u_{i+1} >= 0,
    where alpha is u_{i-1} at the left face and u_i at the right one, so dH/du_i = 1 - w_i + w_{i+1}/2 - w_{i-1}/2
    (w = lam u) and H is quadratic in u_i with second derivative -lam. Everything is evaluated exactly from the
    spec's own update (`_rusanov_du0`) and compared with the closed form and with the witness's two values of H.

    For the figure: with the neighbours and lam held at the witness's values, H as a function of u_i on the whole
    cell [u_{i+1}, u_{i-1}] is a parabola with its top at u* = u0 + d/lam (d = dH/du_i at the state). The top, H
    there and H at both ends are the spec's update evaluated exactly. The sign of dH/du_i right of the top is
    DERIVED here, not a verdict of the checker (which certified the pair only): on the cell the update is one
    polynomial (checks.sign_cells), its second derivative in u_i is the polynomial -lam, its first derivative
    vanishes at u*, so dH/du_i = -lam (u_i - u*) < 0 for every u_i in (u*, u_{i-1}]. Other neighbours move the top."""
    r = checks.monotonicity(_with("rusanov", monotone_cfl="1"))
    w = _counterexample(r)
    um1, u0, up1 = map(Fraction, w["state"].split(", "))
    lam, by = Fraction(w["lam"]), Fraction(w["by"])
    d = _rusanov_du0(um1, u0, up1, lam)
    top = u0 + d / lam
    cell, atoms = _rusanov_c1_cell(um1, u0, up1, lam)
    at = lambda u: {"um1": um1, "u0": u, "up1": up1, "lam": lam}
    d1, d2 = P.derivative(cell, "u0"), P.derivative(P.derivative(cell, "u0"), "u0")
    whole = all(P.evaluate(x, at(u)) >= 0 for x in atoms for u in (up1, top, u0, u0 + by, um1))
    (_, h_left), (_, h_right) = _rusanov_c1_samples(up1, um1, 2)
    (_, h_top), _ = _rusanov_c1_samples(top, um1, 2)
    falls = (whole and P.add(d2, P.var("lam")) == {} and P.evaluate(d1, at(top)) == 0 and lam > 0
             and up1 < top < u0 <= um1)
    return {"state": w["state"], "lam": str(lam), "raised": w["raised"], "by": str(by), "raised u_i": str(u0 + by),
            "H before": w["H before"], "H after": w["H after"],
            "both states in the cell u_{i-1} >= u_i >= u_{i+1} >= 0": str(um1 >= u0 + by > u0 >= up1 >= 0),
            "dH/du_i at the state": str(d),
            "closed form 1 - w_i + w_{i+1}/2 - w_{i-1}/2": str(1 - lam * u0 + lam * up1 / 2 - lam * um1 / 2),
            "H after - H before": str(Fraction(w["H after"]) - Fraction(w["H before"])),
            "dH/du_i * by - lam * by^2 / 2": str(d * by - lam * by * by / 2),
            "outflow through the right face, d/du_i": str(lam * (Fraction(3, 2) * u0 - up1 / 2)),
            "inflow through the left face, d/du_i": str(lam * (u0 / 2 - um1 / 2)),
            "top u_i": str(top), "H at the top": str(h_top),
            "H at the left end u_i = u_{i+1}": str(h_left), "H at the right end u_i = u_{i-1}": str(h_right),
            "d2H/du_i^2 on the cell": P.show(d2),
            "the segment u_i in [u_{i+1}, u_{i-1}] lies in the state's sign cell": str(whole),
            "derived: dH/du_i < 0 for every u_i in (top, u_{i-1}]": str(falls)}


RUSANOV_C1_TEX = HERE / "rusanov_c1_figure.tex"


def _rusanov_c1_tex(t: dict | None = None) -> str:
    """Two TikZ panels for the checker's counterexample at c = 1: H as a function of u_i with the neighbours and
    lam held at the witness's values. Left, the whole sign cell [u_{i+1}, u_{i-1}]: a parabola, its top, the found
    state and a small rectangle that marks the right panel. Right, the interval C1_WINDOW about the state, drawn as
    H minus T, T the tangent at the found state (dashed, the line 0): at the scale of H the curve and T cannot be
    told apart. It shows the checker's two points and splits the change of H into the part along T and the part from
    the bend. H values carry their decimals. Each curve goes through 96 exact samples of the spec's own update
    (`_rusanov_c1_samples`); floats appear only as coordinates and printed decimals."""
    t = t or rusanov_c1_mechanism()
    um1, u0, up1 = map(Fraction, t["state"].split(", "))
    u1, h0, h1 = Fraction(t["raised u_i"]), Fraction(t["H before"]), Fraction(t["H after"])
    d, top, htop = Fraction(t["dH/du_i at the state"]), Fraction(t["top u_i"]), Fraction(t["H at the top"])
    hl, hr = Fraction(t["H at the left end u_i = u_{i+1}"]), Fraction(t["H at the right end u_i = u_{i-1}"])
    frac = lambda q: f"$\\tfrac{{{q.numerator}}}{{{q.denominator}}}$"
    change = lambda q: f"${'+' if q > 0 else '-'}\\tfrac{{{abs(q.numerator)}}}{{{q.denominator}}}$"
    dec = lambda q: f"{frac(q)}\\,$\\approx {float(q):.3f}$"      # a fraction with its decimal, for comparing at a glance
    lo, hi = u0 + C1_WINDOW[0], u0 + C1_WINDOW[1]
    A, B = _rusanov_c1_samples(up1, um1), _rusanov_c1_samples(lo, hi)
    assert up1 < top < u0 < u1 < um1 and lo < u0 < u1 < hi
    out = ["% generated from the checker's witness by `paper_numbers.py --write-table`; do not edit",
           "\\begin{tikzpicture}[x=1cm,y=1cm,font=\\scriptsize,>={Stealth[length=4pt]}]"]
    # ---- panel A: the whole cell
    WA, HA = 5.8, 3.5
    ya0 = min(hl, hr) - (htop - min(hl, hr)) / 8
    xa = lambda u: WA * float((u - up1) / (um1 - up1))
    ya = lambda h: HA * float((h - ya0) / (htop - ya0))
    out += [f"\\draw[black!50] (0,0) -- ({WA:.3f},0); \\draw[black!50,->] (0,0) -- (0,{HA + 0.45:.3f}) node[above] {{$H$}};",
            "\\draw[thick] plot coordinates {" + " ".join(f"({xa(u):.4f},{ya(h):.4f})" for u, h in A) + "};",
            f"\\draw[dotted] ({xa(top):.3f},0) -- ({xa(top):.3f},{ya(htop):.3f});"]
    for u, anchor in ((up1, "north"), (top, "north"), (u0, "north east"), (um1, "north west")):
        out.append(f"\\draw ({xa(u):.3f},0) -- ({xa(u):.3f},-0.08) node[anchor={anchor},inner sep=1.5pt] {{{frac(u)}}};")
    out += ["\\node[anchor=north west,inner sep=0pt] at (-0.15,-0.78) {$u_i = u_{i+1}$};",
            f"\\node[anchor=north east,inner sep=0pt] at ({WA + 0.3:.3f},-0.78) {{$u_i = u_{{i-1}}$}};",
            f"\\node[anchor=north] at ({xa(top):.3f},-0.78) {{the top, $u_i = u^*$}};"]
    for h in (hl, h0, htop):
        out.append(f"\\draw (0,{ya(h):.3f}) -- (-0.08,{ya(h):.3f}) node[left,inner sep=1.5pt] {{{dec(h)}}};")
    out += [f"\\draw[black!40,densely dotted] (0,{ya(h0):.3f}) -- ({xa(u0):.3f},{ya(h0):.3f});",
            f"\\node[right,inner sep=2pt] at ({WA:.3f},{ya(hr):.3f}) {{{dec(hr)}}};",
            f"\\node[align=center] at ({xa(top) / 2 + 0.25:.3f},{0.11 * HA:.3f}) {{raising $u_i$\\\\raises $H$}};",
            f"\\node[align=center] at ({(xa(top) + WA) / 2 - 0.4:.3f},{0.11 * HA:.3f}) {{raising $u_i$\\\\lowers $H$}};",
            f"\\fill ({xa(u0):.3f},{ya(h0):.3f}) circle (1.6pt);",
            f"\\draw ({xa(lo):.3f},{ya(B[-1][1]):.3f}) rectangle ({xa(hi):.3f},{ya(B[0][1]):.3f});",
            # the label sits below the curve, left of the state, with a leader line: beside the box it read as the
            # label of the end value hr printed at the right end; the line starts just short of the dot
            f"\\draw[black!60] ({xa(u0) - 0.05:.3f},{ya(h0) - 0.04:.3f}) -- ({xa(u0) - 0.75:.3f},{ya(h0) - 0.4:.3f}) "
            f"node[anchor=east,inner sep=1.5pt] {{found state}};"]
    # ---- panel B: the checker's pair, drawn as H minus T, the tangent at the found state (at the scale of H the
    # curve and T cannot be told apart). T is exact; so is every plotted difference and the split of the change.
    WB, HB, X0 = 4.6, 3.5, 8.6
    tan = lambda u: h0 + d * (u - u0)
    D = [(u, h - tan(u)) for u, h in B]
    along, bend = tan(u1) - h0, h1 - tan(u1)
    assert along + bend == h1 - h0 and bend < 0 and all(y <= 0 for _, y in D)
    ybot, ytop = min(y for _, y in D) * Fraction(23, 20), -min(y for _, y in D) * Fraction(3, 10)
    xb = lambda u: WB * float((u - lo) / (hi - lo))
    yb = lambda y: HB * float((y - ybot) / (ytop - ybot))
    out += [f"\\begin{{scope}}[shift={{({X0},0)}}]",
            f"\\draw[black!50] (0,0) -- ({WB:.3f},0); \\draw[black!50,->] (0,0) -- (0,{HB + 0.45:.3f}) node[above] {{$H - T$}};",
            f"\\draw[dashed] ({xb(lo):.4f},{yb(0):.4f}) -- ({xb(hi):.4f},{yb(0):.4f});",
            "\\draw[thick] plot coordinates {" + " ".join(f"({xb(u):.4f},{yb(y):.4f})" for u, y in D) + "};"]
    for u in (u0, u1):
        out.append(f"\\draw ({xb(u):.3f},0) -- ({xb(u):.3f},-0.08) node[anchor=north,inner sep=1.5pt] {{{frac(u)}}};")
    out += [f"\\draw (0,{yb(0):.3f}) -- (-0.08,{yb(0):.3f}) node[left,inner sep=1.5pt] {{$0$}};",
            f"\\draw (0,{yb(bend):.3f}) -- (-0.08,{yb(bend):.3f}) node[left,inner sep=1.5pt] {{{change(bend)}}};",
            f"\\draw[black!40,densely dotted] (0,{yb(bend):.3f}) -- ({xb(u1):.3f},{yb(bend):.3f});",
            f"\\fill ({xb(u0):.3f},{yb(0):.3f}) circle (1.6pt) node[above,inner sep=3pt] {{as found}};",
            f"\\fill ({xb(u1):.3f},{yb(bend):.3f}) circle (1.6pt) node[below left,inner sep=3pt] {{raised}};",
            f"\\draw[->] ({xb(u0):.3f},0.32) -- ({xb(u1):.3f},0.32) node[midway,above,inner sep=2pt] {{{change(u1 - u0)}}};",
            f"\\node[anchor=south west,inner sep=1pt,align=left] at (0.7,{HB + 0.1:.3f}) {{dashed: $T$, the tangent at the found\\\\"
            f"state, slope $\\partial H/\\partial u_i = {'-' if d < 0 else ''}\\tfrac{{{abs(d.numerator)}}}{{{d.denominator}}}$}};",
            f"\\node[anchor=north west,inner sep=0pt,align=left] at (-0.6,-0.5) {{$H$ as found {dec(h0)},\\\\"
            f"raised {dec(h1)}: a change of {change(h1 - h0)},\\\\"
            f"{change(along)} along $T$ and {change(bend)} from the bend}};",
            "\\end{scope}"]
    return "\n".join(out + ["\\end{tikzpicture}"]) + "\n"


def rusanov_cell_example() -> dict:
    """One of the 32 certified cells at c = 1/3: the first whose u0-partial is not affine-trivial."""
    r = checks.monotonicity(_with("rusanov", monotone_cfl="1/3"))
    cell = r["witness"]["cells"][1]
    out = {"cell": " and ".join(cell["cell"]), "H": cell["H"], "region": ", ".join(r["witness"]["region"])}
    for k, p in cell["partials"].items():
        out[f"dH/d{k}"] = p[f"dH/d{k}"]
        out[f"{k} identity"] = p["certificate"]["farkas"]
    return out


FARKAS_FILE = HERE / "farkas_identity.tex"
_W_TEX = {"w_0": "w_i", "w_m1": "w_{i-1}", "w_p1": "w_{i+1}"}


def _w_tex(text: str) -> str:
    """A linear form in the scaled variables, as the checker prints it, in TeX: fractions upright, the variables
    with the paper's indices, a thin space for the product. Nothing is reordered or simplified."""
    text = re.sub(r"(\d+)/(\d+)", r"\\tfrac{\1}{\2}", text).replace("*", "\\,")
    text = re.sub(r"w_(?:m1|p1|0)", lambda m: _W_TEX[m.group(0)], text)
    return "{-}" + text[1:] if text.startswith("-") else text        # a leading minus is a sign, not an operator


def farkas_identity() -> dict:
    """One Farkas identity of the worked example, as the check stores it: the middle partial derivative of
    Rusanov's update on the first sign cell whose certificate needs the CFL bound, at c = 1/3
    (checks.monotonicity, witness cell 1, partial u0). The inequality to show, the constraints with their
    multipliers, the remainder, and the identity; then the identity is checked here by expanding both sides in
    the checker's exact polynomial arithmetic, and each constraint is matched to an inequality of the cell or of
    the CFL box (times lam > 0, with w_j = lam*u_j)."""
    from physverify.expr import parse
    from physverify.schemes import poly
    r = checks.monotonicity(_with("rusanov", monotone_cfl="1/3"))
    cell = r["witness"]["cells"][1]
    part = cell["partials"]["u0"]
    cert = part["certificate"]
    lhs, rhs = cert["farkas"].split(" = ")
    assert lhs == part["lam^0*dH/du0 in w"]
    built = cert["remainder"] + "".join(f" + {m}*({a})" for a, m in cert["multipliers"].items())
    zero = lambda text: not poly.from_expr(parse(text))
    w = lambda text: text.replace("w_m1", "(lam*um1)").replace("w_p1", "(lam*up1)").replace("w_0", "(lam*u0)")
    have = [x.rsplit(" >= 0", 1)[0] for x in cell["cell"]] + [x.rsplit(" >= 0", 1)[0] for x in r["witness"]["region"] if x.endswith(">= 0")]
    source = {}
    for a in cert["multipliers"]:
        # the constraint is an inequality of the cell times lam (lam > 0), or an inequality of the CFL box as it is
        hit = [h for h in have if zero(f"({w(a)}) - lam*({h})") or zero(f"({w(a)}) - ({h})")]
        source[a] = hit[0] if hit else "none"
    return {"cell": " and ".join(cell["cell"]), "partial": lhs, "identity": cert["farkas"],
            "constraints": "; ".join(cert["multipliers"]), "multipliers": "; ".join(cert["multipliers"].values()),
            "remainder": cert["remainder"],
            "each constraint is of the cell or the CFL box": "; ".join(f"{a} from {h}" for a, h in source.items()),
            "the right side is the remainder plus the multipliers times the constraints": str(rhs == built),
            "the identity holds when both sides are expanded": str(zero(f"({lhs}) - ({rhs})")),
            "multipliers and remainder are non-negative": str(all(Fraction(m) >= 0 for m in cert["multipliers"].values())
                                                              and Fraction(cert["remainder"]) >= 0),
            "partial in lam and u": part["dH/du0"]}


def _farkas_identity_tex(t: dict | None = None) -> str:
    """farkas_identity.tex: three lines, the inequality with the constraints it may use, the multipliers with the
    remainder, and the identity; every expression is the certificate's own string, through `_w_tex`."""
    t = t or farkas_identity()
    cons, mult = t["constraints"].split("; "), t["multipliers"].split("; ")
    lhs, rhs = t["identity"].split(" = ")
    lines = ["% generated from the check's stored certificate by `paper_numbers.py --write-table`; do not edit",
             "\\begin{align}",
             "\\text{to show:}\\quad & " + _w_tex(lhs) + " \\;\\ge\\; 0 \\quad\\text{where}\\quad "
             + ",\\ \\ ".join(_w_tex(a) + " \\ge 0" for a in cons) + ";\\notag\\\\",
             "\\text{multipliers:}\\quad & " + ",\\ ".join(_w_tex(m) for m in mult)
             + "\\quad\\text{and the remainder } " + _w_tex(t["remainder"]) + "\\text{, none negative;}\\notag\\\\",
             # numbered, so that the caption of the first figure can point forward to it (outsider pass 3)
             "\\text{identity:}\\quad & " + _w_tex(lhs) + " \\;=\\; " + _w_tex(rhs) + ".\\label{eq:farkas}",
             "\\end{align}"]
    return "\n".join(lines) + "\n"


def rusanov_claims() -> dict:
    """Claim verdicts on the two Rusanov specs (monotone_under_cfl, plus the entropy claim via Crandall-Majda)."""
    out = {}
    for name, row, names in (("broken-burgers-rusanov-wide-cfl", "broken-rusanov-wide-cfl",
                              ["consistent", "conservative", "monotone_under_cfl"]),
                             ("burgers-rusanov", "rusanov", ["consistent", "conservative", "monotone_under_cfl"])):
        spec = load(G / f"{row}.json")
        spec["named_claims"] = names
        spec.pop("test", None)
        for v in check(spec)["claims"]:
            out[f"{name} {v['claim']}"] = f"{v['verdict']} ({v['guarantee']}; decided by {', '.join(v['decided_by'])})"
    return out


def table_size() -> dict:
    """The trusted relation table: named claims and rows (claims.py)."""
    from physverify.schemes import claims as C
    return {"named claims": str(len(C.CLAIMS)), "rows": str(sum(len(links) for _, links in C.CLAIMS.values()))}


def bench_counts() -> dict:
    """The benchmark: readings, scores, and the breakdowns in GAPS.md (about 40 s)."""
    data = json.loads((B / "claims.json").read_text())
    rows = bench.evaluate(data, bench.run(data, B))
    n = lambda f: str(sum(1 for r in rows if f(r)))
    out = {"sentences": str(len(data["claims"])), "readings": str(len(rows))}
    for s in ("match", "gap", "WRONG", "BUG", "unscored"):
        out[s] = n(lambda r, s=s: r["score"] == s)
    for e in (True, False):
        out[f"match expected {e}"] = n(lambda r, e=e: r["score"] == "match" and r["expected"] is e)
        out[f"gap expected {e}"] = n(lambda r, e=e: r["score"] == "gap" and r["expected"] is e)
    for v in ("VERIFIED", "REFUTED", "REFUTED_EMPIRICALLY"):
        out[f"match {v}"] = n(lambda r, v=v: r["score"] == "match" and r["verdict"] == v)
    for v in ("UNFORMALIZED", "UNKNOWN", "NOT_REFUTED"):
        out[f"gap {v}"] = n(lambda r, v=v: r["score"] == "gap" and r["verdict"] == v)
    out["scored"] = n(lambda r: r["score"] != "unscored")
    out["readings per sentence"] = ", ".join(f"{i['id']}:{len(i['readings'])}" for i in data["claims"])
    return out


def certificate_examples() -> dict:
    """The witnesses quoted in the certificates section, as the checks return them."""
    out = {}
    r = checks.conservation(load(S / "advection-lax-wendroff.json"))
    out["LW conservation"] = r["status"]
    out["LW recovered flux"] = r["witness"]["recovered_flux"]
    r = checks.positivity(load(S / "broken-advection-lax-friedrichs-wide-cfl.json"))
    out["LxF wide positivity"] = f"{r['status']}: {r['detail']}"
    out["LxF wide offending value"] = r["witness"]["value"]
    r = checks.positivity(load(S / "advection-lax-friedrichs.json"))
    out["LxF positivity"] = r["status"]
    out["LxF Bernstein coefficients"] = json.dumps(r["witness"]["bernstein"])
    r = limiters.tv_increase(load(S / "limiters" / "broken-advection-lw-flux-form-tvd.json"))
    w = r["witness"]
    out["LW TV increase"] = (f"{r['status']}: u = ({', '.join(w['periodic state u^n'])}) at nu = {w['nu']}, "
                             f"TV {w['TV(u^n)']} -> {w['TV(u^{n+1})']}")
    out["LW TV before"], out["LW TV after"] = w["TV(u^n)"], w["TV(u^{n+1})"]
    r = fixedjump.stationary_shock_rh_violation(load(G / "broken-nonconservative.json"))
    w = r["witness"]
    out["frozen jump"] = (f"{r['status']}: {w['uL']} | {w['uR']}, f(uL) = {w['f(uL)']}, f(uR) = {w['f(uR)']}, "
                          f"RH speed {w['Rankine-Hugoniot speed']}; identities {sorted(w['identities'].items())}")
    out["frozen jump RH speed"] = w["Rankine-Hugoniot speed"]
    r = limiters.monotonicity_wide(load(S / "limiters" / "broken-advection-minmod-monotone.json"))
    out["minmod monotone"] = f"{r['status']}: {r['detail']}"
    w = r["witness"]["counterexample"]
    out["minmod monotone H(u)"], out["minmod monotone H(v)"] = w["H(u)"], w["H(v)"]
    r = checks.entropy_stability(load(G / "broken-roe-no-entropy-fix.json"))
    out["Roe Tadmor"] = f"{r['status']}: {r['detail']}"
    out["Roe Tadmor Q"] = r["witness"]["counterexample"]["Q"]
    r = linear.von_neumann(load(S / "broken-advection-ftcs.json"))
    out["FTCS von Neumann"] = f"{r['status']}: 1 - |g|^2 = {r['witness']['1 - |g|^2']}; {r['detail']}"
    out["FTCS |g|^2"] = r["witness"]["counterexample"]["|g|^2"]
    r = linear.von_neumann(load(S / "broken-advection-fake-second-order.json"))
    out["halved LW von Neumann"] = f"{r['status']}: {r['detail']}"
    out["halved LW |g|^2"] = r["witness"]["counterexample"]["|g|^2"]
    for name in ("advection-minmod", "advection-superbee"):
        r = limiters.tvd_harten(load(S / "limiters" / f"{name}.json"))
        out[f"{name} TVD"] = f"{r['status']}: {r['detail']}"
        out[f"{name} TVD sign cells"] = str(r["witness"]["cell_counts"]["retained (full-dimensional)"])
    return out


def _measure_lean():
    import importlib.util
    spec = importlib.util.spec_from_file_location("measure_lean", Path(__file__).resolve().parent / "measure_lean.py")
    ml = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ml)
    return ml


def _pinned_planner(commit: str):
    """physverify/schemes/lean_planner.py as at `commit` (read from git), as a module to hand to
    `lean_cert.certify(planner=...)`: the judge's statements of now meet the proofs the pinned run measured.
    The planner is untrusted and only writes proofs; a statement changed since still misses the store."""
    import types
    path = "physverify/schemes/lean_planner.py"
    src = subprocess.run(["git", "show", f"{commit}:{path}"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    mod = types.ModuleType("physverify.schemes.lean_planner")
    mod.__package__, mod.__file__ = "physverify.schemes", f"{commit[:7]}:{path}"
    exec(compile(src, mod.__file__, "exec"), mod.__dict__)
    return mod


# Theorems the judge states now that the paper's run (PAPER_STORE) did not measure, each by its text sha, with why.
# Replay answers them as failed, so none can give a label; they are left out of the pinned run's counts. Any other
# unmeasured theorem fails _measured_lean.
NOT_IN_PAPER_RUN = {
    "0e469869c24c69072323": "s0_consistency_0 of the max-form Godunov flux for Burgers (benchmark/scheme-claims), "
                            "with the pinned planner's proof: stated since the normal form takes sqrt(u^4/4) to "
                            "u^2/2 (2026-12-16)",
    "1c53352f88734bbb68c9": "s0_consistency_0_sqrt, its side theorem (2026-12-16)",
}


def _measured_lean(pairs: list):
    """Run lean_cert.certify on (spec, report) pairs with every Lean call answered by the measured run
    (lean_measured_b2cafbe.json, `measure_lean.Replay`): the labels are lean_cert's own, from the theorems' measured
    statuses. One certify call per spec, as measure_lean.py runs them; the proofs are the planner's at the
    commit the run was collected at (`_pinned_planner`), so later planner fixes don't touch the pinned
    numbers. Fails if a theorem the judge states now was not measured, unless it is in NOT_IN_PAPER_RUN.
    Returns ([(theorem name, record) per pair, measured theorems only], store, [names of the unmeasured])."""
    from physverify.schemes import lean_cert
    ml = _measure_lean()
    store, used, unmeasured, missing = ml.load_store(PAPER_STORE), [], [], 0
    planner = _pinned_planner(store["commit"])
    for pair in pairs:
        with ml.Replay(store) as rp:
            lean_cert.certify([pair], planner=planner)
        missing += len(set(rp.pending) - set(NOT_IN_PAPER_RUN))
        used.append([(n, store["theorems"][h]) for n, h in rp.used if h not in rp.pending])
        unmeasured += [n for n, h in rp.used if h in rp.pending]
    if missing:
        raise RuntimeError(f"{missing} theorems are not in lean_measured_b2cafbe.json: the judge now states "
                           "theorems the paper's run did not measure")
    return used, store, unmeasured


def lean_replay() -> dict:
    """The measured Lean run on the example specs (schemes/*.json, then schemes/*/*.json; README, "Lean
    certificates for the exact scheme checks"): every theorem the judge states, with its status in
    lean_measured_b2cafbe.json (one file per theorem on the machine named there). The example specs are
    those that run measured (specs added since, e.g. schemes/ssp/, are in the later runs only). About a minute."""
    ml = _measure_lean()
    measured = {uid for uid, s in ml.load_store(PAPER_STORE)["specs"].items() if s["kind"] == "schemes"}
    units = [(uid, p) for uid, p in ml.scheme_units() if uid in measured]       # uid: the path the run measured
    pairs = [(spec, check(spec)) for spec in (load(p) for _, p in units)]
    used, store, _ = _measured_lean(pairs)
    th = [(uid, n, t) for (uid, _), u in zip(units, used) for n, t in u]
    rus = [n for uid, n, _ in th if uid == "schemes/broken-burgers-rusanov-wide-cfl.json" and "_monotonicity" in n]
    out = {"specs": str(len(units)), "theorems stated": str(len(th)),
           "specs in schemes/identity": str(sum(uid.startswith("schemes/identity/") for uid, _ in units)),
           "theorems stated for schemes/identity": str(sum(uid.startswith("schemes/identity/") for uid, _, _ in th)),
           "sqrt side theorems": str(sum(n.endswith("_sqrt") for _, n, _ in th)),
           "Rusanov refutation theorems": ", ".join(rus)}
    for s in ("accepted", "rejected", "error", "timeout"):
        out[s] = str(sum(t["status"] == s for _, _, t in th))
    out["not accepted"] = "; ".join(f"{uid.removeprefix('schemes/')} {n}: {t['status']}"
                                    for uid, n, t in th if t["status"] != "accepted") or "none"
    th = [(n, t) for _, n, t in th]
    secs = [t["seconds"] for _, t in th]
    out["Lean seconds, sum over theorems"] = f"{sum(secs):.0f}"
    out["Lean seconds per theorem, median"] = f"{sorted(secs)[len(secs) // 2]:.1f}"
    out["peak memory per theorem, max (GB)"] = f"{max(t['peak_rss_mb'] for _, t in th) / 1024:.1f}"
    out["host"] = f"{store['host']['name']} ({store['host']['machine']}, {store['host']['cpus']} vCPU, {store['host']['ram_gb']} GB)"
    out["measured"] = f"{store['measured']}, commit {store['commit'][:7]}"
    out["Lean, Mathlib"] = f"{store['key']['lean_toolchain']}, Mathlib {store['key']['mathlib_rev'][:7]}"
    out["Lean version"] = store["key"]["lean_toolchain"].split(":v")[-1]
    out["Mathlib rev"] = store["key"]["mathlib_rev"][:7]
    for k in ("machine", "cpus", "ram_gb"):
        out[f"host {k}"] = str(store["host"][k])
    labelled = [v for _, rep in pairs for v in rep["claims"] if v["guarantee"].startswith("proven (Lean")]
    out["claim verdicts with a Lean label"] = str(len(labelled))
    not_stated = sorted({(s["name"], r["check"], r["lean"]) for s, rep in pairs for r in rep["checks"]
                         if r.get("lean", "").startswith("not stated")})
    out["not stated"] = "; ".join(f"{a} {b}: {c}" for a, b, c in not_stated) or "none"
    return out


def _lean_failure(t: dict) -> str:
    """Why a theorem of a measured run was not accepted, in the paper's words: "heartbeat cap" (Lean stopped at the
    cap the judge's preamble sets), "tactic failure" (Lean reports an error in the proof) or "found false" (neither;
    no theorem of the runs so far). The first two are failed proofs, which say nothing about the statement."""
    msg = t.get("message") or ""
    return "heartbeat cap" if "maximum number of heartbeats" in msg else "tactic failure" if "error:" in msg else "found false"


def _lean_timed_out(t: dict, limit: int) -> bool:
    """Whether the run's first attempt at this theorem reached the wall-clock limit of the run (status `timeout`
    at `limit` seconds). A theorem's own status is that of its last attempt, so a retried one shows the retry's."""
    a = t.get("attempts") or []
    return bool(a) and a[0]["status"] == "timeout" and a[0]["limit_s"] == limit


def lean_replay_all() -> dict:
    """The whole measured run (lean_measured_b2cafbe.json, every spec the paper counts): distinct theorems by status,
    the run's wall time, and each theorem not accepted with its specs, its attempts and Lean's first error."""
    store = _measure_lean().load_store(PAPER_STORE)
    used: dict = {}
    for uid, s in store["specs"].items():
        for _, h in s["theorems"]:
            used.setdefault(h, []).append(uid)
    th = {h: store["theorems"][h] for h in used}
    out = {"specs": str(len(store["specs"])), "theorems": str(len(th)),
           "limit per theorem (s)": str(store["limits"]["per_theorem_s"]), "retry limit (s)": str(store["limits"]["retry_s"])}
    for s in ("accepted", "rejected", "error", "timeout"):
        out[s] = str(sum(t["status"] == s for t in th.values()))
    out["Lean seconds, sum over theorems"] = f"{sum(t['seconds'] for t in th.values()):.0f}"
    secs = sorted(t["seconds"] for t in th.values())
    out["Lean seconds per theorem, median"] = f"{secs[len(secs) // 2]:.1f}"
    out["peak memory per theorem, max (GB)"] = f"{max(t['peak_rss_mb'] for t in th.values()) / 1024:.1f}"
    # pass 9: what the run did. A theorem that reached the limit was retried once with the retry limit, and the
    # store keeps the retry's status and seconds as the theorem's own; the first attempt is in `attempts`
    late = [t for t in th.values() if _lean_timed_out(t, store["limits"]["per_theorem_s"])]
    out["timeouts at the limit (first attempt)"] = str(len(late))
    out["timeouts at the limit: names"] = ", ".join(sorted(t["name"] for t in late)) or "none"
    out["timeouts at the limit: seconds of the first attempts"] = ", ".join(f"{t['attempts'][0]['seconds']:.0f}" for t in late)
    out["timeouts at the limit: retries, status after seconds (limit)"] = "; ".join(
        f"{a['status']} after {a['seconds']:.0f} s ({a['limit_s']} s)" for t in late for a in t["attempts"][1:])
    out["timeouts at the limit: retries by kind"] = ", ".join(_lean_failure(t) for t in late if t["status"] == "rejected")
    out["seconds summed for a retried theorem are the last attempt's"] = str(
        all(t["seconds"] == t["attempts"][-1]["seconds"] and len(t["attempts"]) == 2 for t in late))
    out["status timeout after the last attempt"] = str(sum(t["status"] == "timeout" for t in th.values()))
    for name, r in store["runs"].items():
        if r["starts"] and r["ends"]:
            out[f"run {name}: wall seconds, {r['parallel']} in parallel"] = str(r["ends"][-1] - r["starts"][0])
    for h, t in th.items():
        if t["status"] != "accepted":
            first = (t.get("message") or "").splitlines()[:1]
            out[f"not accepted: {t['name']}"] = (f"{t['status']}; attempts "
                                                f"{', '.join(f'''{a['status']} after {a['seconds']:.0f} s (limit {a['limit_s']} s)''' for a in t['attempts'])}; "
                                                f"specs {'; '.join(used[h])}" + (f"; Lean: {first[0].split(': ', 1)[-1]}" if first else ""))
    return out


def entropy_semidiscrete() -> dict:
    """Pass 9. The example specs that name `selects_entropy_solution_semidiscrete`, with the PDE flux of each and
    the verdict of that claim alone (the spec cut down to the claim and to the entry of Tadmor's check; the row's
    other check, the steady non-entropy step, needs no entry). The row's sufficiency needs a strictly convex flux
    (claims.py prints it as an assumption, `_TADMOR`), and no check tests the flux for convexity: the count of
    VERIFIED verdicts and the set of their fluxes show what that omission touches among the committed specs."""
    name, out, fluxes = "selects_entropy_solution_semidiscrete", {}, {}
    rows = [(p.relative_to(S), p) for p in S.rglob("*.json")]
    rows += [(Path(old).relative_to("schemes"), ROOT / new) for old, new in _measure_lean().REPLACED.items()]  # old ids
    for rel, path in sorted(rows):
        spec = load(path)
        if name not in spec.get("named_claims", []):
            continue
        spec["named_claims"] = [name]
        spec.pop("test", None)
        spec["claims"] = {k: v for k, v in spec["claims"].items() if k == "entropy_stability"}
        (v,) = check(spec)["claims"]
        out[f"{rel}: flux, verdict, decided by"] = \
            f"{spec['pde']['flux']}, {v['verdict']}, {', '.join(v['decided_by']) or 'nothing'}"
        fluxes.setdefault(v["verdict"], set()).add(spec["pde"]["flux"])
        if v["verdict"] == "VERIFIED":
            assert any("convex scalar flux" in a for a in v["assumes"])       # printed with the verdict
    out["specs naming the claim"] = str(len(out))
    for verdict, fs in sorted(fluxes.items()):
        out[f"{verdict}: specs"] = str(sum(v.split(", ")[1] == verdict for k, v in out.items() if k.endswith("decided by")))
        out[f"{verdict}: fluxes"] = ", ".join(sorted(fs))
    from physverify.schemes import claims as table
    out["the relation table's note on the row names a convex flux"] = str("for a convex scalar flux" in table._TADMOR)
    return out


def _stating_lean(pairs: list) -> list:
    """Run lean_cert.certify on (spec, report) pairs without Lean: every theorem the judge states is
    taken as accepted (the projection that lean_measured_b2cafbe.json replaces; kept as a secondary number).
    Returns the stated (name, statement, proof) items; the reports' labels are upgraded in place."""
    from physverify import lean_backend
    from physverify.schemes import lean_cert
    stated, real = [], lean_backend.check_batch
    lean_backend.check_batch = lambda items, **kw: stated.extend(items) or {
        n: lean_backend.LeanResult(True, set(), "assumed accepted, not run") for n, _, _ in items}
    try:
        lean_cert.certify(pairs)
    finally:
        lean_backend.check_batch = real
    return stated


def _bench_pairs() -> tuple[dict, list, list]:
    """The benchmark's (spec, override) groups, checked: (data, keys, (spec, report) pairs)."""
    data = json.loads((B / "claims.json").read_text())
    groups: dict = {}
    for c in bench.components(data):
        if "unformalized" not in c:
            groups.setdefault(bench._key(c), (c, []))[1].append(c["claim"])
    pairs, keys = [], []
    for key, (c, names) in groups.items():
        spec = bench._spec(B, c["spec"], c.get("override", {}), list(dict.fromkeys(names)))
        pairs.append((spec, check(spec)))
        keys.append(key)
    return data, keys, pairs


def _reading_labels(data: dict, keys: list, pairs: list) -> dict:
    """The decisive readings and those carrying a Lean label, from the claim verdicts' guarantees (which
    lean_cert.certify has set). A VERIFIED reading carries one if every component's named-claim verdict
    does; a REFUTED reading if one of its refuting components does."""
    verdicts = {k: {v["claim"]: v for v in rep["claims"]} for k, (_, rep) in zip(keys, pairs)}
    rows = bench.evaluate(data, verdicts)
    decisive = [r for r in rows if r["score"] == "match"]

    def deciding(r):
        cs = [(c, verdicts[bench._key(c)][c["claim"]]) for c in r["_r"]["formalization"] if "unformalized" not in c]
        return cs if r["verdict"] == "VERIFIED" else [(c, v) for c, v in cs if v["verdict"] == r["verdict"]]

    lean = lambda v: v["guarantee"].startswith("proven (Lean")
    quant = lambda r: all if r["verdict"] == "VERIFIED" else any
    label = [r for r in decisive if quant(r)(lean(v) for _, v in deciding(r))]
    whole = [r for r in label if quant(r)(lean(v) and not v["guarantee"].startswith("proven (Lean, per cell")
                                          for _, v in deciding(r))]
    return {"rows": rows, "decisive": decisive, "label": label, "whole": whole, "deciding": deciding}


def bench_lean_labels() -> dict:
    """How many of the benchmark's decisive verdicts carry a Lean label in the measured Lean run
    (lean_measured_b2cafbe.json): a named-claim verdict carries one by lean_cert's own rule (`relabel_claims`,
    `lean_carrier`: one deciding check whose required checks' theorems were all accepted), applied to the
    measured statuses; readings by `_reading_labels`. Also the projection this replaces (every stated
    theorem taken as accepted), and the readings whose decisive named claims all have a meaning theorem in
    physverify/claimkinds.py. About two minutes (the benchmark's checks, twice)."""
    import copy
    from physverify.claimkinds import KINDS
    data, keys, pairs = _bench_pairs()
    projected = copy.deepcopy(pairs)
    used, _, unmeasured = _measured_lean(pairs)
    m = _reading_labels(data, keys, pairs)
    stated = _stating_lean(projected)
    p = _reading_labels(data, keys, projected)
    recs = [t for u in used for _, t in u]
    decisive, label, whole = m["decisive"], m["label"], m["whole"]
    meaning = [r for r in decisive if all(KINDS[c["claim"]]["meaning"] for c, _ in m["deciding"](r))]
    lost = [f"{r['id']} {r['reading'][:40]}" for r in p["label"]
            if (r["id"], r["reading"]) not in {(x["id"], x["reading"]) for x in label}]
    return {"readings": str(len(m["rows"])), "decisive verdicts": str(len(decisive)),
            "theorems stated": str(len(recs)),
            "theorems accepted": str(sum(t["status"] == "accepted" for t in recs)),
            "stated now, not measured by the pinned run (NOT_IN_PAPER_RUN)": ", ".join(unmeasured) or "none",
            "theorems not accepted": "; ".join(sorted({f"{n}: {t['status']}" for u in used for n, t in u
                                                       if t["status"] != "accepted"})) or "none",
            "decisive with a Lean label": str(len(label)),
            "of which proven (Lean), not per cell": str(len(whole)),
            "of which per cell": str(len(label) - len(whole)),
            "decisive VERIFIED with a Lean label": str(sum(r["verdict"] == "VERIFIED" for r in label)),
            "decisive REFUTED with a Lean label": str(sum(r["verdict"] == "REFUTED" for r in label)),
            "without a Lean label": "; ".join(f"{r['id']} {r['reading'][:40]}" for r in decisive if r not in label),
            "projected (every stated theorem accepted): decisive with a Lean label": str(len(p["label"])),
            "projected: of which per cell": str(len(p["label"]) - len(p["whole"])),
            "projected: theorems stated": str(len(stated)),
            "labelled in the projection, not in the measured run": ", ".join(lost) or "none",
            "decisive whose claims all have a meaning theorem": str(len(meaning))}


def claim_kinds() -> dict:
    """The claim-kind registry (physverify/claimkinds.py): kinds, and those with a Lean meaning theorem."""
    from physverify.claimkinds import KINDS
    with_meaning = [n for n, k in KINDS.items() if k["meaning"]]
    schemes = [n for n, k in KINDS.items() if "schemes" in k["layers"]]
    return {"kinds": str(len(KINDS)), "with a meaning theorem": str(len(with_meaning)),
            "scheme kinds": str(len(schemes)),
            "scheme kinds with a meaning theorem": str(sum(n in with_meaning for n in schemes)),
            "names with a meaning theorem": ", ".join(with_meaning)}


_TEX = {"\\": "\\textbackslash{}", "_": "\\_", "^": "\\^{}", "&": "\\&", "%": "\\%", "#": "\\#", "$": "\\$",
        "{": "\\{", "}": "\\}", "~": "\\~{}", "<=": "$\\le$", ">=": "$\\ge$", "->": "$\\to$", "·": "$\\cdot$",
        "–": "--", "<": "$<$", ">": "$>$", "|": "$|$"}


def _tex(s: str) -> str:
    """Plain text from claimkinds.py as LaTeX text, in one pass so nothing is escaped twice."""
    import re
    return re.sub("|".join(map(re.escape, sorted(_TEX, key=len, reverse=True))), lambda m: _TEX[m.group()], s)


CLAIM_KINDS_TEX = Path(__file__).resolve().parent / "claim_kinds_table.tex"


def _claim_kinds_tex() -> str:
    """The rows of the glossary's claim-kind table, generated from physverify/claimkinds.py. main.tex
    inputs claim_kinds_table.tex (written by `paper_numbers.py --write-table`); tests/test_paper_numbers.py
    fails if that file drifts from this function."""
    from physverify.claimkinds import KINDS
    code = lambda s: "\\code{" + _tex(s).replace("\\_", "\\_\\allowbreak{}").replace(".", ".\\allowbreak{}") + "}"
    # in the text columns too a line may break after an underscore: a kind name in a quantifier
    # (`local_max_principle_monotone_class negated`) is wider than its column otherwise. The words do not change
    text = lambda s: _tex(s).replace("\\_", "\\_\\allowbreak{}")
    out = ["% generated from physverify/claimkinds.py by `paper_numbers.py --write-table`; do not edit"]
    for name, k in KINDS.items():
        params = f" ({', '.join(k['params'])})" if k["params"] else ""
        meaning = code(k["meaning"]) if k["meaning"] else "gloss only"
        out.append(f"{code(name)}{_tex(params)} & {text(k['gloss'])} & {text(k['quantifier'])} & {meaning} \\\\")
    # the closing rule is part of the file: after \input, \bottomrule would be a misplaced \noalign
    return "\n".join(out + ["\\bottomrule"]) + "\n"


def _run_dev():
    import importlib.util
    spec = importlib.util.spec_from_file_location("run_dev", ROOT / "benchmark" / "outside" / "run_dev.py")
    rd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rd)
    return rd


def _tally():
    return _load_module(ROOT / "benchmark" / "tally.py", "pn_tally")


_SPECIAL_CACHE: dict = {}


def _special_unscored_outside() -> dict:
    """Amendment (e) for the outside rounds (benchmark/outside_special_unscored.py, which writes the companion page
    OUTSIDE_SPECIAL_UNSCORED.md): per rule-off row of benchmark/tally.py, keyed (bench, split, pin, expected, set),
    the scored fields decided on a special case counted by verdict (a Counter) and the generated label of every
    field a decisive reading covers. No checker runs."""
    from collections import Counter
    if "rows" not in _SPECIAL_CACHE:
        O = _load_module(ROOT / "benchmark" / "outside_special_unscored.py", "pn_outside_special_unscored")
        _SPECIAL_CACHE["rows"] = {e["key"]: {"scored": Counter(x[3] for x in e["scored"]),
                                             "labels": {(x[0], x[1]): x[4] for x in e["all"]}}
                                  for e in O.compute()}
    return _SPECIAL_CACHE["rows"]


def outside_dev() -> dict:
    """The dev half of the outside benchmark (benchmark/outside/run_dev.py summary), scored by benchmark/tally.py
    from the verdicts stored in dev_readings.json (tests/test_outside_dev.py checks that they are the checker's
    now). The heldout half is never run here."""
    rd = _run_dev()
    data, items, rows = _tally().dev_scored()
    s = rd.summary(rows)
    all_items = [json.loads(x) for x in (ROOT / "benchmark" / "outside" / "items.jsonl").read_text().splitlines()]
    out = {"items, all": str(len(all_items)), "sources, all": str(len({i["source_id"] for i in all_items})),
           "items, dev": str(s["items"]), "sources, dev": str(len({i["source_id"] for i in items.values()})),
           "items, heldout": str(sum(rd.half(i["source_id"]) == "heldout" for i in all_items)),
           "stated": str(s["stated"]), "stated alone": str(s["stated_by_field"]["alone"]),
           "stated with hypotheses": str(s["stated_by_field"]["with_hypotheses"]),
           "readings": str(s["readings"]), "decided": str(s["decided"]), "wrong": str(len(s["wrong"])),
           "fields differ": str(s["fields_differ"]), "fields differ, stated": str(len(s["fields_differ_stated"])),
           "narrowed matches": str(s["narrowed_matches"]),
           "tuned readings": str(s["tuned_readings"]), "tuned matches": str(s["tuned_matches"]),
           "items listing reconstruction": str(sum(any("reconstruction" in u["reasons"] for u in e["unformalized"])
                                                   for e in data["items"])),
           "instance from justification": ", ".join(
               e["id"] for e in data["items"] for r in e["readings"] if r.get("instance_from_justification"))}
    for k, v in s["verdicts"].items():
        out[f"verdict {k}"] = str(v)
    for p, (a, b) in s["stated_by_property"].items():
        out[f"property {p}"] = f"{a}/{b}"
    for f in rd.FIELDS:
        out[f"TRUE/FALSE fields {f}"] = str(sum(i[f"expected_{f}"] != "UNSURE" for i in items.values()))
        for k, v in s["scores"][f].items():
            out[f"score {f} {k}"] = str(v)
    for k, v in s["gaps_any"].items():
        out[f"gap any {k}"] = str(v)
    for k, v in s["gaps_primary"].items():
        out[f"gap primary entries {k}"] = str(v)
    for k, v in s["gaps_primary_by_field"].items():
        out[f"gap primary {k}"] = str(v)
    for k, v in s["fields_differ_pairs"].items():
        out[f"differ {k}"] = str(v)
    out["differ, stated"] = "; ".join(f"{i}: {a} {sa}, {h} {sh}" for i, a, sa, h, sh in s["fields_differ_stated"])
    out["instance from justification, readings"] = str(sum(
        bool(r.get("instance_from_justification")) for e in data["items"] for r in e["readings"]))
    for f in rd.FIELDS:     # the complement of the runner's tuned_matches, per field
        out[f"matches not only on tuned readings {f}"] = str(sum(
            r["score"][f] == "MATCH" and not all(x.get("tuned_on") for x in r["_e"]["readings"] if f in rd.fields_of(x))
            for r in rows))
    return out


DEV_FIRST_RUN = "93b591c"   # the commit that added the dev half's readings and scored them first


def outside_dev_first_run() -> dict:
    """The first scoring of the dev half, before any checker addition: the scores stored in dev_readings.json at
    commit 93b591c (read with git show; nothing is re-run)."""
    git = subprocess.run(["git", "show", f"{DEV_FIRST_RUN}:benchmark/outside/dev_readings.json"], cwd=ROOT,
                         capture_output=True, text=True, check=True)
    items = json.loads(git.stdout)["items"]
    readings = [r for e in items for r in e["readings"]]
    out = {"commit": DEV_FIRST_RUN, "items": str(len(items)), "stated": str(sum(bool(e["readings"]) for e in items)),
           "readings": str(len(readings)),
           "decided": str(sum(r["actual"]["verdict"] in _run_dev().DECIDED for r in readings))}
    for f in ("alone", "with_hypotheses"):
        for s in ("MATCH", "WRONG"):
            out[f"{s} {f}"] = str(sum(e["score"][f] == s for e in items))
    return out


# the gap reasons of benchmark/outside/run_dev.py (REASONS), as the paper's gap table names and explains them
GAP_REASONS = {
    "scheme-class": ("class of schemes", "theorems about every scheme with a property (monotone implies TVD, "
                     "the Lax--Wendroff theorem); a spec is one scheme"),
    "reconstruction": ("reconstruction", "discontinuous data, ENO of higher order, DG and finite-volume schemes "
                       "with time stepping"),
    "multi-d": ("multi-D", "2D rectangles and triangles"),
    "system": ("system", "Euler, general systems with entropy variables"),
    "claim-kind-missing": ("claim kind missing", "semi-discrete order, order away from extrema, energy identities "
                           "summed over the grid, E-fluxes"),
    "not-checkable": ("not checkable", "numerical observations, comparisons, existential wording, a clause whose "
                      "reading is a judgment call"),
    "family_unspecified": ("$\\varepsilon$ family unspecified", "a gap in the source: $\\varepsilon = 10^{-6}$ is "
                           "fixed but its scaling with $\\Delta x$ is left open, and the truth depends on it"),
    "illegible": ("illegible", "the formula is illegible in the scan"),
    "variable-coefficients": ("variable coefficients", "a velocity that varies in space"),
    "not-expressible": ("not expressible", "a formula that divides by a state difference"),
    "time-stepping": ("time stepping", "Runge--Kutta or multistep methods beyond a five-point update"),
}
OUTSIDE_GAPS_TEX = Path(__file__).resolve().parent / "outside_gaps_table.tex"


def _outside_gaps_tex(numbers: dict | None = None) -> str:
    """The rows of the outside benchmark's gap table (primary entries, entries listing the reason at all), from
    the runner's counts, most primary first. main.tex inputs outside_gaps_table.tex (written by
    `paper_numbers.py --write-table`); tests/test_paper_numbers.py fails if that file drifts from this function."""
    n = numbers or outside_dev()
    count = lambda kind, r: int(n.get(f"gap {kind} {r}", "0"))
    rows = sorted(_run_dev().REASONS, key=lambda r: (-count("primary entries", r), -count("any", r), r))
    out = ["% generated from benchmark/outside/run_dev.py by `paper_numbers.py --write-table`; do not edit"]
    for r in rows:
        label, what = GAP_REASONS[r]
        out.append(f"{label} & {count('primary entries', r)} & {count('any', r)} & {what} \\\\")
    return "\n".join(out + ["\\bottomrule"]) + "\n"


# ---------------------------------------------------------------- generated tables (main.tex inputs them)

LEAN_KINDS = {"schemes": "example specs", "bench": "our benchmark", "outside": "outside set 1 (development half)",
              "variational": "update maps, variational", "kernels": "kernels"}


def _lean_measured_tex(store: dict | None = None) -> str:
    """The rows of the measured-run table, from lean_measured_b2cafbe.json: per spec set, the specs, the distinct
    theorems by status, and the sum of their wall times (each theorem is its own Lean process, import
    included). Theorems shared by several sets count once in the last row. The store's status `rejected` is split
    into two columns by `_lean_failure`: "proof failed" (a tactic failure or the heartbeat cap) and "proved false"
    (anything else), so that a failed proof is not printed as a rejected statement. Pass 9: the column "timeout"
    counts what the run did, a theorem whose first attempt reached the run's limit (`_lean_timed_out`), whatever
    its one retry with the longer limit gave; such a theorem is in no other column, and a note under the table
    gives the retry's status and time and says which of the two times the last column sums."""
    store = store or _measure_lean().load_store(PAPER_STORE)
    out = ["% generated from lean_measured_b2cafbe.json by `paper_numbers.py --write-table`; do not edit"]
    every: set = set()

    limit = store["limits"]["per_theorem_s"]

    def row(label, specs, hs):
        th = [store["theorems"][h] for h in hs]
        late = [t for t in th if _lean_timed_out(t, limit)]
        assert all(t["status"] == "rejected" for t in late)      # else the note below would not cover the retry
        rest = [t for t in th if not _lean_timed_out(t, limit)]
        rej = [_lean_failure(t) for t in rest if t["status"] == "rejected"]
        n = [sum(t["status"] == "accepted" for t in rest), sum(f != "found false" for f in rej),
             sum(f == "found false" for f in rej), sum(t["status"] == "error" for t in rest),
             len(late) + sum(t["status"] == "timeout" for t in rest)]
        return f"{label} & {len(specs)} & {len(th)} & " + " & ".join(map(str, n)) + f" & {sum(t['seconds'] for t in th):.0f} \\\\"

    for kind, label in LEAN_KINDS.items():
        specs = [s for s in store["specs"].values() if s["kind"] == kind]
        hs = {h for s in specs for _, h in s["theorems"]}
        every |= hs
        out.append(row(label, specs, hs))
    out.append("\\midrule")
    out.append(row("all, distinct theorems", list(store["specs"].values()), every))
    # where every number comes from: the commit (and the one the file is named after), the machine, Lean
    h, k = store["host"], store["key"]
    same = "" if store["file_commit"] == store["commit"] else \
        f" (Lean project, judges, planners and checks the same as at \\code{{{store['file_commit'][:7]}}})"
    name = f"lean\\_measured\\_{store['file_commit'][:7]}.json"
    out += ["\\midrule", "\\multicolumn{9}{@{}p{\\linewidth}@{}}{\\footnotesize Every number above: commit "
            f"\\code{{{store['commit'][:7]}}}{same}, on {h['name']} ({h['machine']}, {h['cpus']} vCPU, "
            f"{h['ram_gb']}\\,GB), Lean {k['lean_toolchain'].split(':v')[-1]}, Mathlib \\code{{{k['mathlib_rev'][:7]}}}; "
            f"file \\code{{{name}}}.}} \\\\"]
    for t in (store["theorems"][h] for h in sorted(every)):
        if _lean_timed_out(t, limit):
            first, retry = t["attempts"]
            kind = {"heartbeat cap": "a failed proof, stopped at Lean's heartbeat cap",
                    "tactic failure": "a failed proof"}[_lean_failure(t)]
            out += ["\\multicolumn{9}{@{}p{\\linewidth}@{}}{\\footnotesize The timeout: \\code{" + _tex(t["name"]) + "} "
                    f"reached the limit of {first['limit_s']}\\,s. One retry with a limit of {retry['limit_s']}\\,s: "
                    f"{retry['status']} ({kind}) after {retry['seconds']:.0f}\\,s. The last column counts the "
                    f"retry's {retry['seconds']:.0f}\\,s for this theorem, not the {first['seconds']:.0f}\\,s of the "
                    "first attempt.} \\\\"]
    return "\n".join(out + ["\\bottomrule"]) + "\n"


LEAN_TEX = HERE / "lean_measured_table.tex"
VERDICT_TEX = {"VERIFIED": "\\V", "REFUTED": "\\R", "REFUTED_EMPIRICALLY": "\\RE", "NOT_REFUTED": "\\NR",
               "UNKNOWN": "\\U", "UNFORMALIZED": "\\UF", "INCONSISTENT": "\\IC"}
# the benchmark table's short wording of each reading, in claims.json order (the verdicts come from the checker)
BENCH_READINGS = [
    r"Lax--Wendroff: conservative and order 2 on smooth solutions",
    r"Lax--Wendroff: local truncation error $O(\Delta x^2)$",
    r"Lax--Wendroff: TVD for every $\nu \in [0, 1]$",
    r"the same, in flux-limiter form",
    r"Lax--Wendroff on Burgers: Tadmor entropy stable (semi-discrete)",
    r"Lax--Wendroff on Burgers: converges to the entropy solution",
    r"upwind: max-norm stable for every $\nu \ge 0$",
    r"upwind: von Neumann stable for every $\nu \ge 0$",
    r"Lax--Friedrichs: max-norm stable for $\nu \in [-1, 1]$",
    r"Lax--Friedrichs: von Neumann stable for $\nu \in [-1, 1]$",
    r"central flux + forward Euler: consistent, conservative, stable for small $\nu$",
    r"Rusanov, local $\alpha$: monotone under $\lambda\max|u| \le 1$",
    r"Rusanov numerical flux is monotone",
    r"Rusanov with one global $\alpha$: monotone under $\lambda\alpha \le 1$",
    r"Engquist--Osher: monotone under $\lambda\max|u| \le 1$, entropy limit",
    r"Engquist--Osher flux (integral form): Tadmor entropy stable",
    r"Engquist--Osher flux: entropy stable for every convex entropy",
    r"Roe: fully discrete limit is the entropy solution",
    r"Roe: method-of-lines limit is the entropy solution",
    r"Roe + Harten fix: converges to the fan on transonic rarefactions",
    r"Lax--Friedrichs on Burgers: order 1, flux form, correct shock speed",
    r"shock clause, conditional (every bounded limit is a weak solution)",
    r"shock clause, unconditional",
    r"quasilinear upwind: shocks at the Rankine--Hugoniot speed",
    r"quasilinear upwind: every bounded limit is a weak solution",
    r"upwind (update form): consistent, flux form, positive on $[0, 1]$",
    r"Lax--Friedrichs (update form): non-negative coefficients on $[-1, 1]$",
    r"Lax--Friedrichs on Burgers: Tadmor entropy stable for every $\Delta t/\Delta x$",
    r"fully discrete entropy inequality for every $\Delta t/\Delta x$",
    r"Godunov flux, $\max$ transcribed literally: consistent, entropy stable",
    r"the same flux rewritten as $\max(a, -b)^2/2$, $a = \max(u_L, 0)$, $b = \min(u_R, 0)$",
    r"minmod MUSCL: order 2 in $L^1$ without extrema",
    r"minmod MUSCL: order 2 in $L^\infty$ with extrema",
    r"minmod MUSCL: truncation error $O(\Delta x^2)$ at every point, extrema included",
    r"minmod MUSCL: order 2 in $L^1$ on sine data",
    r"upwind: global order 1 at fixed $\Delta t/\Delta x$ ($\ell^2$ or $L^1$)",
    r"upwind: order 1 in $L^1$ for discontinuous solutions",
    r"upwind: local truncation error $O(\Delta x)$",
    r"upwind: order 1 in $\Delta x$ and in $\Delta t$, separate refinements",
    r"Rusanov for $u_t + (u^2)_x = 0$: consistent, entropy stable for $\eta = u^2$",
    r"minmod: TVD on $[0, 1]$",
    r"superbee: TVD on $[0, 1]$",
    r"superbee: TVD on $[0, 3/2]$",
    r"minmod flux-limited scheme: monotone for $\nu \in (0, 1]$",
]
BENCH_TEX = HERE / "bench_table.tex"
BENCH_COUNTS_TEX = HERE / "bench_counts_table.tex"
OUTSIDE_PROPERTY_TEX = HERE / "outside_property_table.tex"


def _bench_rows() -> list:
    data = json.loads((B / "claims.json").read_text())
    return bench.evaluate(data, bench.run(data, B))


def _bench_tex(rows: list | None = None) -> str:
    """The rows of the benchmark's longtable: our short wording, the expected value and the checker's
    verdict and score now (`bench.evaluate`)."""
    rows = rows or _bench_rows()
    if len(rows) != len(BENCH_READINGS):
        raise ValueError("BENCH_READINGS must have one wording per reading of claims.json")
    out, last = ["% generated from benchmark/scheme-claims/claims.json and the checker by "
                 "`paper_numbers.py --write-table`; do not edit"], None
    for r, text in zip(rows, BENCH_READINGS):
        exp = {True: "T", False: "F"}.get(r["expected"], "u")
        out.append(f"{r['id'] if r['id'] != last else '   '} & {text} & {exp} & {VERDICT_TEX[r['verdict']]} & {r['score']} \\\\")
        last = r["id"]
    return "\n".join(out + ["\\bottomrule"]) + "\n"


def _bench_counts_tex(rows: list | None = None) -> str:
    """The benchmark's score table (match, gap, wrong by expected value)."""
    rows = rows or _bench_rows()
    n = lambda s, e=None: sum(r["score"] == s and (e is None or r["expected"] is e) for r in rows)
    out = ["% generated from the checker's benchmark run by `paper_numbers.py --write-table`; do not edit"]
    for label, s in (("decisive and correct (match)", "match"), ("gap", "gap"), ("wrong", "WRONG")):
        out.append(f"{label} & {n(s, True)} & {n(s, False)} & {n(s)} \\\\")
    return "\n".join(out + ["\\bottomrule"]) + "\n"


def _outside_property_tex(numbers: dict | None = None) -> str:
    """The outside benchmark's stated / items per property tag, two columns of pairs, most items first."""
    n = numbers or outside_dev()
    props = sorted(((k.removeprefix("property "), v) for k, v in n.items() if k.startswith("property ")),
                   key=lambda kv: (-int(kv[1].split("/")[1]), kv[0]))
    half = (len(props) + 1) // 2
    left, right = props[:half], props[half:]
    cell = lambda p: f"{ {'tvd': 'TVD'}.get(p[0], p[0])} & {p[1].replace('/', ' / ')}" if p else " & "
    out = ["% generated from benchmark/outside/run_dev.py by `paper_numbers.py --write-table`; do not edit"]
    for i in range(half):
        out.append(f"{cell(left[i])} & {cell(right[i] if i < len(right) else None)} \\\\")
    return "\n".join(out + ["\\bottomrule"]) + "\n"


def outside_lean_labels() -> dict:
    """The outside benchmark's decided dev readings that carry a Lean label in the measured run
    (lean_measured_b2cafbe.json): the named-claim verdicts are labelled by lean_cert's rule on the measured
    statuses, readings as in `_reading_labels` (VERIFIED: every component; REFUTED: one refuting component;
    a negated component keeps its named claim's label). Reconstruction, limiter and ENO claims are checked in
    Python only and have no Lean statement. About 10 s."""
    from physverify import reconstruction
    rd = _run_dev()
    data = rd.load()
    groups: dict = {}
    for c in rd.components(data):
        groups.setdefault(rd._key(c), (c, []))[1].append(c["claim"])
    flat = rd.run(data)                     # the runner's own verdicts, reconstruction claims included
    named = {k: {n: {"verdict": v, "guarantee": ""} for n, v in d.items()} for k, d in flat.items()}
    pairs, keys = [], []
    for key, (c, names) in groups.items():
        if c["claim"] not in reconstruction.CLAIMS:
            spec = bench._spec(rd.SPECS, c["spec"], c.get("override", {}), list(dict.fromkeys(names)))
            pairs.append((spec, check(spec)))
            keys.append(key)
    _measured_lean(pairs)
    for key, (_, rep) in zip(keys, pairs):
        named[key] = {v["claim"]: v for v in rep["claims"]}
        assert {n: v["verdict"] for n, v in named[key].items()} == flat[key]
    lean = lambda v: v["guarantee"].startswith("proven (Lean")
    decided, label, python_only, per_cell = 0, [], 0, 0
    whole = lambda v: lean(v) and not v["guarantee"].startswith("proven (Lean, per cell")
    for e in data["items"]:
        for r in e["readings"]:
            rv = rd.reading_verdict(r, flat)
            if rv["verdict"] not in rd.DECIDED:
                continue
            decided += 1
            comps = [(c, x) for c, x in zip(r["formalization"], rv["components"]) if "unformalized" not in c]
            if rv["verdict"] != "VERIFIED":
                comps = [(c, x) for c, x in comps if x["reading"] == rv["verdict"]]
            quant = all if rv["verdict"] == "VERIFIED" else any
            if quant(lean(named[rd._key(c)][c["claim"]]) for c, _ in comps):
                label.append(e["id"])
                per_cell += not quant(whole(named[rd._key(c)][c["claim"]]) for c, _ in comps)
            elif quant(c["claim"] in reconstruction.CLAIMS for c, _ in comps):
                python_only += 1
    return {"decided readings": str(decided), "decided with a Lean label": str(len(label)),
            "of which per cell": str(per_cell),
            "decided resting on claims with no Lean statement": str(python_only),
            "items with a Lean-labelled reading": ", ".join(dict.fromkeys(label)) or "none"}


def outside_naive_readings() -> dict:
    """The two naive readings of DEV_RESULTS.md that we rejected because they would have been WRONG. Neither
    is in dev_readings.json; this runs them, plus the exact arithmetic behind tecno:04's printed identity."""
    out = {}
    # fjordholm_mishra_tadmor_2012_tecno:04, read as "the scheme with flux (3.2) is entropy stable" on Burgers:
    # entropy conservative flux (uL^2 + uL uR + uR^2)/6 for eta = u^2/2 (v = u), D = 1
    spec = {"name": "tecno:04 naive", "pde": {"flux": "u^2/2"},
            "scheme": {"numerical_flux": "(uL^2 + uL*uR + uR^2)/6 - (uR - uL)/2"},
            "named_claims": ["consistent", "entropy_stable_tadmor"], "claims": {"entropy_stability": {}}}
    for v in check(spec)["claims"]:
        out[f"tecno:04 {v['claim']}"] = f"{v['verdict']} ({v['guarantee']})"
    # the printed identity (3.3) at f = 0 (so ~F = ~Q = 0), E = u^2/2, D = 1, dx = 1, (u_{i-1}, u_i, u_{i+1}) = (0, 0, 1)
    u = [Fraction(0), Fraction(0), Fraction(1)]
    flux = lambda a, b: -(b - a) / 2                                # F = ~F - D [v] / 2 with ~F = 0
    dE = u[1] * -(flux(u[1], u[2]) - flux(u[0], u[1]))              # dE(u_i)/dt = v_i du_i/dt
    jump = lambda a, b: b - a
    Q = lambda a, b, s: s * (a + b) / 2 * jump(a, b) / 2            # ^Q = ~Q + s (1/2) vbar D [v]
    rhs = -(jump(u[1], u[2]) ** 2 + jump(u[0], u[1]) ** 2) / 4
    for s, name in ((1, "printed (+)"), (-1, "corrected (-)")):
        out[f"tecno:04 dE/dt the identity requires, {name}"] = str(rhs - (Q(u[1], u[2], s) - Q(u[0], u[1], s)))
    out["tecno:04 dE/dt of the scheme"] = str(dE)
    # the stored reading's stated_identity check on the printed identity: its residual at the item's witness
    r = next(r for r in check(load(S / "identity" / "broken-entropy-balance-zero-flux-printed.json"))["checks"]
             if r["check"] == "stated_identity")
    out["tecno:04 stated_identity residual at (0, 0, 1)"] = r["witness"]["counterexample"]["LHS - RHS"]
    # mfa_oslo_notes:02, read as "the central scheme is not von Neumann stable": FTCS on linear advection
    spec = load(S / "broken-advection-ftcs.json")
    spec["named_claims"] = ["von_neumann_stable_under_cfl", "stable_for_small_cfl"]
    spec.pop("test", None)
    for v in check(spec)["claims"]:
        out[f"mfa:02 {v['claim']} on [{', '.join(spec['claims']['von_neumann_cfl'])}]"] = \
            f"{v['verdict']} ({v['guarantee']}), so the negated reading is {'VERIFIED' if v['verdict'] == 'REFUTED' else '?'}"
    # the literal sentence fails: U_j = (-1)^j on an even periodic grid is a fixed point of FTCS
    U = [(-1) ** j for j in range(8)]
    nxt = [U[j] - Fraction(1, 2) * (U[(j + 1) % 8] - U[j - 1]) for j in range(8)]
    out["mfa:02 energy before, after one step of (-1)^j at nu = 1"] = f"{sum(x * x for x in U)}, {sum(x * x for x in nxt)}"
    out["mfa:02 energy before"], out["mfa:02 energy after"] = str(sum(x * x for x in U)), str(sum(x * x for x in nxt))
    return out


def _load_module(path: Path, name: str):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def outside_heldout() -> dict:
    """The held-out half of the outside benchmark, scored once at the pin b2cafbe (benchmark/outside/
    heldout_verdicts.json, which HELDOUT_RESULTS.md renders; tests/test_outside_heldout.py checks the record).
    Nothing is re-run: the counts are benchmark/tally.py's frozen rows, scored from the stored verdicts."""
    v = json.loads((ROOT / "benchmark" / "outside" / "heldout_verdicts.json").read_text())
    out = {"pin": v["pin"]["checker"][:7], "contaminated sources": ", ".join(v["contaminated"]),
           "contaminated items": str(len(v["contaminated_items"]))}
    T = _tally()
    rows = T.heldout_rows()
    for s in T.HELDOUT_SETS:
        c = _tally_counts(T.find(rows, set=s, rule="off"))
        for k in ("items", "stated", "readings", "decided_readings", "decided_fields", "match", "wrong", "spec_error"):
            out[f"{s}: {k}"] = str(c[k])
    a = v["agreement"]
    out["agreement: subset items"] = str(a["items"])
    out["agreement: same statable items"] = f"{a['same_statable_items']}/{a['items']}"
    out["agreement: same primary reason"] = f"{a['same_primary_reason']}/{a['both_unformalized_fields']}"
    out["agreement: same kinds, both formalized"] = f"{a['same_kinds_quantifiers']}/{a['both_formalized_fields']}"
    e = v["erratum_candidate"]
    out["erratum candidate"] = (f"{e['id']} expected {e['expected']['alone']}/{e['expected']['with_hypotheses']}; "
                                f"as printed {e['as_printed']['claim_verdict']}, with the factor "
                                f"{e['with_dv_factor']['claim_verdict']}")
    out["checker bugs"] = str(len(v["checker_bugs"]))
    # the gaps: reader A1's unformalized entries (one per field or both), by primary reason, clean items only
    from collections import Counter
    rd, dirty = _run_dev(), set(v["contaminated_items"])
    a1 = json.loads((ROOT / "benchmark" / "outside" / "heldout_readings.json").read_text())["items"]
    c = Counter(rd.primary(u["reasons"]) for e in a1 if e["id"] not in dirty for u in e["unformalized"])
    out["clean gap entries"] = str(sum(c.values()))
    for r, n in c.most_common():
        out[f"clean gap primary {r}"] = str(n)
    return out


def _tally_counts(row: dict) -> dict:
    """A benchmark/tally.py row under the names of the scorers' own tallies (wrong counts BUG too, as theirs do)."""
    o = row["outcomes"]
    return {"items": row["items"], "stated": row["statable"], "readings": row["readings"],
            "decided_readings": row["decided_readings"], "decided_fields": row["decided_fields"], "match": o["MATCH"],
            "wrong": o["WRONG"] + o["BUG"], "spec_error": o["SPEC_ERROR"], "not_statable": o["NOT_STATABLE"],
            "gap": o["GAP"], "unscored": o["UNSCORED"]}


def _v2():
    return _load_module(ROOT / "benchmark" / "outside_v2" / "run_v2.py", "pn_run_v2")


def outside_v2() -> dict:
    """Bench v2's frozen first score (benchmark/outside_v2/run_v2.py `compute`, from verdicts_new.json and
    verdicts_old.json; V2_RESULTS.md renders it): row P at NEW, clean / contaminated, per topic, the OLD -> NEW
    verdict differences, reader agreement, the SSP split and the exact errata checks. About 10 s."""
    from collections import Counter
    R, T = _v2(), _tally()
    v = R.compute()
    out = {"NEW": R.NEW[:7], "OLD": R.OLD[:7], "frozen": R.FROZEN}
    rows = T.v2_rows()
    for s in T.V2_SETS:
        out.update({f"{s}: {k}": str(x) for k, x in _tally_counts(
            T.find(rows, pin=R.NEW, expected="P", set=s, rule="off")).items()})
        for k in ("match_narrowed", "wrong_checker", "wrong_reading"):      # classifications, not outcomes: run_v2's
            out[f"{s}: {k}"] = str(v["headline"]["NEW/P"][s][k])
    out["OLD/P = NEW/P"] = str(v["headline"]["OLD/P"] == v["headline"]["NEW/P"])
    out["OLD -> NEW verdicts compared"] = str(v["pin_diff"]["verdicts"])
    out["OLD -> NEW verdicts changed"] = str(len(v["pin_diff"]["components"]) + len(v["pin_diff"]["readings"]))
    for t in v["by_topic"]:
        out[f"topic {t['topic']}"] = f"{t['stated']}/{t['items']} stated, {t['match']} MATCH, {t['wrong']} WRONG"
    a = v["agreement"]
    out["agreement: same statable items"] = f"{a['same_statable_items']}/{a['items']}"
    out["agreement: same primary reason"] = f"{a['same_primary_reason']}/{a['both_unformalized_fields']}"
    out["agreement: same kinds, both formalized"] = f"{a['same_kinds_quantifiers']}/{a['both_formalized_fields']}"
    rel = [r for r in v["ssp"]["rows"] if r["relevant"] != "no"]
    out["SSP-relevant items"] = str(len(rel))
    for k, n in sorted(Counter(r["statable"] for r in rel).items()):
        out[f"SSP statable: {k}"] = str(n)
    ok = [c for c in v["errata_checks"].values() if c["confirmed"]]
    out["errata confirmed exactly"] = str(len(ok))
    out["errata items"] = ", ".join(c["id"] for c in ok)
    return out


V2_TOPIC_TEX = Path(__file__).resolve().parent / "v2_topic_table.tex"


def _v2_topic_tex(v: dict | None = None) -> str:
    """Bench v2's frozen first score per source (the collector's topic for it), row P at NEW: items, stated,
    MATCH (all on instances) and WRONG, in V2_RESULTS.md's order. main.tex inputs v2_topic_table.tex."""
    v = v or _v2().compute()
    dirty = set(_v2().CONTAMINATED)
    out = ["% generated from benchmark/outside_v2/run_v2.py by `paper_numbers.py --write-table`; do not edit"]
    for t in v["by_topic"]:
        mark = " (contaminated)" if t["source"] in dirty else ""
        out.append(f"{_tex(t['topic'])}{mark} & {t['items']} & {t['stated']} & {t['match']} & {t['wrong']} \\\\")
    return "\n".join(out + ["\\bottomrule"]) + "\n"


def outside_v2_posthoc() -> dict:
    """POST-HOC (benchmark/outside_v2/posthoc.py; POSTHOC_NARROWING.md, POSTHOC_SSP.md; asserted in
    tests/test_narrowing.py): row P re-scored in memory with the narrowing polarity rule, and the new SSP class
    kinds on the posthoc specs. Not a result: written after the frozen verdicts were seen."""
    P = _load_module(ROOT / "benchmark" / "outside_v2" / "posthoc.py", "pn_posthoc")
    n = P.narrowing()["P"]
    T, out = _tally(), {}
    rows = T.v2_rows()
    for variant, rule in (("before", "off"), ("unrecorded", "on"), ("annotated", "on, annotated")):
        c = _tally_counts(T.find(rows, pin=_v2().NEW, expected="P", set="all", rule=rule))
        for k in ("match", "wrong", "gap", "unscored", "decided_fields"):
            out[f"{variant}: {k}"] = str(c[k])
        out[f"{variant}: match_narrowed"] = str(n[variant]["match_narrowed"])     # a classification: posthoc's
    for m, k in n["moves"].items():
        out[f"moved {m}"] = str(k)
    out["moved items"] = ", ".join(dict.fromkeys(m["id"] for m in n["moved"]))
    ssp = P.ssp()
    # the "too narrow" SSP items of V2_RESULTS.md with a post-hoc spec (each spec's name or about starts with its item)
    narrow = {i for i, (_, cat, _) in _v2().SSP_JUDGED.items() if cat == "too narrow"}
    specs = [json.loads(f.read_text()) for f in sorted((ROOT / "benchmark/outside_v2/posthoc_specs").glob("*.json"))]
    out["too narrow, now statable"] = str(len(narrow & {d.get("name", d.get("about", "")).split(",")[0] for d in specs}))
    out["posthoc SSP specs run"] = str(len(ssp))
    out["posthoc SSP verdicts"] = "; ".join(f"{s['file']} {s['name']}: {s['verdicts']}" for s in ssp)
    return out


# ---------------------------------------------------------------- one outside sentence, followed end to end

EXAMPLE_ITEM = "barsukow_uzh_notes:13"      # the one reading error of outside set 2 (run_v2.WRONG_CLASS)
# The item's sentence in TeX. `_detex` undoes the markup, and tests/test_paper_numbers.py checks that the result is
# the `sentence` of the item file character for character.
EXAMPLE_SENTENCE_TEX = (
    r"The following numerical method for linear advection $\partial_t q + c\partial_x q = 0$ is stable and "
    r"second-order accurate: $(q^{n+1}_i - q^n_i)/\Delta t + c (q^n_i - q^n_{i-1})/\Delta x + (1/2)(s_i - s_{i-1}) c "
    r"(1 - c\Delta t/\Delta x) = 0$, $c > 0$; $(q^{n+1}_i - q^n_i)/\Delta t + c (q^n_{i+1} - q^n_i)/\Delta x + "
    r"(1/2)(s_{i+1} - s_i) |c| (1 - |c|\Delta t/\Delta x) = 0$, $c \le 0$, as long as "
    r"$s_i = (\partial_x q)(x_i) + O(\Delta x)$.")
EXAMPLE_SENTENCE_FILE = HERE / "outside_example_sentence.tex"
EXAMPLE_TABLE_FILE = HERE / "outside_example_table.tex"
_SCORE_WORD = {"MATCH": "match", "WRONG": "wrong", "GAP": "gap", "UNSCORED": "not scored"}


def _detex(s: str) -> str:
    """The plain text of a sentence written with EXAMPLE_SENTENCE_TEX's markup: inside $...$ a hyphen is a minus
    sign, \\partial, \\Delta and \\le are their characters; the dollars go."""
    parts = s.split("$")
    assert len(parts) % 2 == 1
    for i in range(1, len(parts), 2):
        parts[i] = (parts[i].replace("-", "−").replace("\\partial", "∂").replace("\\Delta ", "Δ")
                    .replace("\\le", "≤").replace("\\varepsilon", "ε").replace("\\bar{u}", "ū"))
    return "".join(parts)


def outside_example() -> dict:
    """One sentence of outside set 2 from the printed sentence to its score: the item whose two fields are the
    WRONG fields of the frozen first score (classed "reading" in run_v2.WRONG_CLASS). Read from the frozen files:
    the item (items.jsonl), reader A1's reading (readings.json), the stored verdicts at the newer pin
    (verdicts_new.json, scored by run_v2.compute) and the post hoc re-scoring under the narrowing rule
    (posthoc.narrowing). Nothing is run by the checker here."""
    R = _v2()
    d = ROOT / "benchmark" / "outside_v2"
    (item,) = [x for x in map(json.loads, (d / "items.jsonl").read_text().splitlines()) if x["id"] == EXAMPLE_ITEM]
    (entry,) = [x for x in json.loads((d / "readings.json").read_text())["items"] if x["id"] == EXAMPLE_ITEM]
    (reading,) = entry["readings"]
    v = R.compute()
    (row,) = [r for r in v["rows"]["NEW/P"] if r["id"] == EXAMPLE_ITEM]
    (scored,) = row["readings"]
    wrong = [(r["id"], f) for r in v["rows"]["NEW/P"] for f in R.FIELDS if r["score"][f] in ("WRONG", "BUG")]
    stored = json.loads((d / "verdicts_new.json").read_text())["a1"]["groups"]
    (group,) = [g for k, g in stored.items() if json.loads(k)[0] == "benchmark/" + reading["formalization"][0]["spec"]
                and set(g) >= {c["claim"] for c in reading["formalization"]}][:1]
    P = _load_module(d / "posthoc.py", "pn_posthoc")
    moved = {m["field"]: m for m in P.narrowing()["P"]["moved"] if m["id"] == EXAMPLE_ITEM}
    spec = json.loads((ROOT / "benchmark" / reading["formalization"][0]["spec"]).read_text())
    out = {"id": item["id"], "location": item["location"], "property": item["property"],
           "sentence in TeX equals the item file's sentence": str(_detex(EXAMPLE_SENTENCE_TEX) == item["sentence"]),
           "hypotheses recorded": str(len(item["hypotheses"])),
           "hypotheses": "; ".join(h["hypothesis"] for h in item["hypotheses"]),
           "readings": str(len(entry["readings"])), "unformalized entries": str(len(entry["unformalized"])),
           "reading covers": ", ".join(scored["fields"]),
           "reading narrows": str(bool(reading["narrowing"]) and row["narrowed"]),
           "narrowing as the reader wrote it": reading["narrowing"],
           "named claims": ", ".join(c["claim"] for c in reading["formalization"]),
           "relations": ", ".join(c["relation"] for c in reading["formalization"]),
           "spec": reading["formalization"][0]["spec"], "spec update": spec["scheme"]["update"],
           "named verdicts": ", ".join(c["named"] for c in scored["components"]),
           "labels": ", ".join(group[c["claim"]]["guarantee"] for c in reading["formalization"]),
           "wrong fields of the first score": str(len(wrong)),
           "wrong fields of the first score on this item": str(sum(i == EXAMPLE_ITEM for i, _ in wrong)),
           "class of the wrong fields": ", ".join(sorted({R.WRONG_CLASS[w][0] for w in wrong}))}
    for f in R.FIELDS:
        m = moved[f]
        (inst,), (sent,) = m["instance_verdict"], m["sentence_verdict"]
        assert inst == scored["verdict"] and m["before"] == row["score"][f] and m["expected"] == row["expected"][f]
        out.update({f"{f}: expected": row["expected"][f], f"{f}: verdict on the special case": inst,
                    f"{f}: first score": row["score"][f], f"{f}: verdict as printed, under the narrowing rule": sent,
                    f"{f}: score under the rule": m["annotated"]})
    return out


def _outside_example_sentence_tex() -> str:
    return ("% generated by `paper_numbers.py --write-table` (EXAMPLE_SENTENCE_TEX; a test compares it with the item "
            "file); do not edit\n``" + EXAMPLE_SENTENCE_TEX + "''%\n")


def _outside_example_table_tex(t: dict | None = None) -> str:
    """The two fields of the followed sentence, one row each (outside_example_table.tex, input by main.tex)."""
    t = t or outside_example()
    out = ["% generated from benchmark/outside_v2/ by `paper_numbers.py --write-table`; do not edit"]
    for f, name in (("alone", "alone"), ("with_hypotheses", "with the hypotheses")):
        g = lambda k: t[f"{f}: {k}"]
        out.append(f"{name} & {g('expected')} & {VERDICT_TEX[g('verdict on the special case')]} & "
                   f"{_SCORE_WORD[g('first score')]} & {VERDICT_TEX[g('verdict as printed, under the narrowing rule')]} & "
                   f"{_SCORE_WORD[g('score under the rule')]} \\\\")
    return "\n".join(out + ["\\bottomrule"]) + "\n"


SPEC_DIRS = ("schemes", "benchmark/scheme-claims/specs", "benchmark/outside/specs", "benchmark/outside_v2/specs",
             "benchmark/outside_v2/posthoc_specs", "benchmark/outside_v3/specs")


def fault_exposure() -> dict:
    """Could the first fault of the trust section (a formula that divides by an identically zero expression was
    verified) have produced a verdict this paper reports? Every spec file the paper's verdicts were computed from
    (SPEC_DIRS, with sub-directories) is asked, with the code of main, whether an expression it writes divides by
    something identically zero (`physverify.schemes.undefined`, which is the fix's own test, so this shows no more
    than that test can see). And where the interval library of the second fault is imported: the files under
    physverify/ that name mpmath's interval context, and how many of them are under physverify/schemes/."""
    from physverify import schemes
    files = [f for d in SPEC_DIRS for f in sorted((ROOT / d).rglob("*.json"))]
    files += [ROOT / p for p in _measure_lean().REPLACED.values()]       # the Burgers rows generated from specs/burgers.json
    specs = [(f, s) for f, s in ((f, json.loads(f.read_text())) for f in files) if isinstance(s, dict)]
    bad = [str(f.relative_to(ROOT)) for f, s in specs for sp in s.get("specs", [s]) if schemes.undefined(sp)]
    iv = sorted(str(p.relative_to(ROOT)) for p in (ROOT / "physverify").rglob("*.py")
                if re.search(r"\bfrom mpmath import [^\n]*\biv\b|\bmpmath\.iv\b", p.read_text()))
    return {"spec files": str(len(specs)), "spec directories": ", ".join(SPEC_DIRS),
            "spec files that divide by an identically zero expression": str(len(set(bad))),
            "which": ", ".join(sorted(set(bad))) or "none",
            "files that import the interval library": ", ".join(iv),
            "of them under physverify/schemes/": str(sum(p.startswith("physverify/schemes/") for p in iv))}


def _v3():
    return _load_module(ROOT / "benchmark" / "outside_v3" / "run_v3.py", "pn_run_v3")


def _git_ok(*args: str) -> bool:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True).returncode == 0


def _git_out(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


V3_GAPS = ("scheme-class", "not-checkable", "illegible", "reconstruction", "system")


def outside_v3() -> dict:
    """Bench v3 (benchmark/outside_v3/), scored once, frozen: every count from benchmark/tally.py's v3 rows and
    run_v3.compute() (both read verdicts_new.json and verdicts_old.json; V3_RESULTS.md renders them), the readers'
    counts from readings.json and readings_a2.json, and the commits of the protocol from the scorer's constants and
    git (the freeze, the rule, the class kinds, the translation commit on this history and as the verdict files
    record it, the first commit holding a verdict file). No checker runs."""
    from collections import Counter
    R, T = _v3(), _tally()
    v = R.compute()
    V = R.verdict_files()
    rows = T.v3_rows()
    kinds_commit = R.RANGE[0][0]
    assert {"tvd_monotone_class", "tvd_limiter_class"} == R.RANGE[0][2]
    paths = [f"benchmark/outside_v3/{f}" for f in R.VERDICT_FILES]
    first_run = _git_out("log", "--reverse", "--format=%H", "--", *paths).split()[0]
    translation = R.translation_commit()
    prov = json.loads((R.HERE / "V3_PROVENANCE.json").read_text())["translation_commit"]
    out = {"items": str(len(R.items())), "sources": str(len(v["stats"]["per_source"])),
           "frozen": R.FROZEN[:7], "NEW": R.NEW[:7], "OLD": R.OLD[:7], "rule commit": R.RULE_COMMIT,
           "class kinds commit": kinds_commit,
           "freeze is an ancestor of the class kinds": str(_git_ok("merge-base", "--is-ancestor", R.FROZEN, kinds_commit)),
           "freeze is the OLD pin": str(R.FROZEN == R.OLD),
           "class kinds are in NEW": str(_git_ok("merge-base", "--is-ancestor", kinds_commit, R.NEW)),
           "rule is an ancestor of the freeze": str(_git_ok("merge-base", "--is-ancestor", R.RULE_COMMIT, R.FROZEN)),
           "translation commit": translation[:7],
           "translation commit recorded in the verdict files": V["NEW"]["translation_commit"][:7],
           "recorded translation commit is the same at both pins":
               str(V["NEW"]["translation_commit"] == V["OLD"]["translation_commit"] == prov["recorded"]),
           "translation trees match V3_PROVENANCE.json":
               str(all(_git_out("rev-parse", f"{translation}:{path}") == tree for path, tree in prov["trees"].items())),
           "first run commit": first_run[:7],
           "translation precedes the first run":
               str(translation != first_run and _git_ok("merge-base", "--is-ancestor", translation, first_run)),
           "timeout set": ", ".join(f"{p} {V[p]['timeout']}" for p in ("NEW", "OLD")),
           "timeout fields": str(sum(v["t"][p][k]["timeout"] for p in ("NEW", "OLD") for k in v["t"][p])),
           "NEW rerun byte-identical": str(v["rerun_identical"]),
           "errata rows": str(v["errata_rows"])}
    sets = {"all": dict(expected="P", set="all", rule=T.V3_RULE),
            "without O-C": dict(expected="P", set=f"without {R.OC}", rule=T.V3_RULE),
            "without Yee": dict(expected="P", set=f"without {R.YEE}", rule=T.V3_RULE),
            "nontrivial": dict(expected="nontrivial", set="all", rule=T.V3_RULE),
            "instance": dict(expected="P", set="all", rule="off")}
    phrase = {"all": "all", "without O-C": "without_oc", "without Yee": "without_yee", "nontrivial": "nontrivial"}
    for pin, commit in (("NEW", R.NEW), ("OLD", R.OLD)):
        for name, want in sets.items():
            row = T.find(rows, bench="v3", pin=commit, **want)
            c = _tally_counts(row)
            out.update({f"{pin} {name}: {k}": str(x) for k, x in c.items()})
            out[f"{pin} {name}: label"] = row["label"]
            if name in phrase:        # the row as V3_RESULTS.md words it (run_v3._phrase); the two must agree
                t = v["t"][pin][phrase[name]]
                assert (t["items"], t["stated"], t["decided_fields"], t["match"], t["wrong"]) == (
                    c["items"], c["stated"], c["decided_fields"], c["match"], c["wrong"]), (pin, name)
                out[f"{pin} {name}: as V3_RESULTS.md"] = R._phrase(t)
        # the row added after scoring (rendering only): instance level without the O-C items
        t = v["t"][pin]["instance_without_oc"]
        out.update({f"{pin} instance without O-C: {k}": str(t[k]) for k in ("items", "stated", "decided_fields",
                                                                         "match", "wrong")})
    h = v["sensitivity_hits"]
    out["O-C items"], out["Yee items"] = str(h["without_oc"]["items"]), str(h["yee_apart"]["items"])
    out["nontrivial items re-read"] = str(h["nontrivial"]["items"])
    # the stated readings (NEW, A1)
    stated = [(r["id"], a) for r in v["rows"]["NEW"] for a in r["readings"]]
    out["stated ids"] = ", ".join(i for i, _ in stated)
    out["stated readings: claim kinds"] = ", ".join(sorted({x["claim"] for _, a in stated for x in a["components"]
                                                           if "claim" in x}))
    out["stated readings that state the sentence"] = str(sum(bool(a["states_sentence"]) for _, a in stated))
    out["stated readings: sentence verdicts"] = ", ".join(a["verdict"] for _, a in stated)
    out["stated readings: instance verdicts"] = ", ".join(a["instance_verdict"] for _, a in stated)
    out["named verdicts compared OLD -> NEW"] = str(v["pin_diff"]["verdicts"])
    out["kernel-checked verdicts at NEW"] = str(sum(x["NEW"] == "kernel-checked" for x in v["lean"]))
    out["Lean status at NEW"] = ", ".join(f"{x['claim']}: {x['verdict']} ({x['guarantee']}), {x['NEW']}" for x in v["lean"])
    # the same named verdicts in the measured run on main: since the pin the class spec's claim is stated in Lean
    # (lean_cert.class_obligations) and the spec is a unit of measure_lean.py (kind "classes"); the verdict files
    # of the scored run are not rewritten
    main = _measure_lean().load_store(MAIN_STORE)["specs"]

    def on_main(x: dict) -> list:
        unit = main.get(f"benchmark/outside_v3/specs/{x['spec']}", {"claims": []})
        return [c for c in unit["claims"] if c["claim"] == x["claim"] and c["verdict"] == x["verdict"]
                and c["guarantee"] == "proven (Lean)" and "lean_check" in c]
    out["kernel-checked verdicts on main"] = str(sum(bool(on_main(x)) for x in v["lean"]))
    out["Lean status on main"] = ", ".join(f"{x['claim']}: {c['verdict']} ({c['guarantee']}), by {c['lean_check']}"
                                           for x in v["lean"] for c in on_main(x))
    # the readers
    a1, a2 = R.load("readings.json")["items"], R.load("readings_a2.json")["items"]
    out["A1 items"], out["A1 stated"] = str(len(a1)), str(sum(bool(e["readings"]) for e in a1))
    out["A1 unformalised"] = str(sum(not e["readings"] for e in a1))
    c = Counter(R.primary(u["reasons"]) for e in a1 for u in e["unformalized"])
    out["A1 unformalised entries"] = str(sum(c.values()))
    for r, k in c.most_common():
        out[f"A1 gap primary {r}"] = str(k)
    assert set(c) == set(V3_GAPS), sorted(c)
    out["A2 items"], out["A2 stated"] = str(len(a2)), str(sum(bool(e["readings"]) for e in a2))
    a = v["agreement"]
    out["agreement: same statable items"] = f"{a['same_statable_items']}/{a['items']}"
    out["agreement: same statable fields"] = f"{a['same_statable_fields']}/{a['fields']}"
    out["agreement: same primary reason"] = f"{a['same_primary_reason']}/{a['both_unformalized_fields']}"
    out["agreement: fields both formalized"] = str(a["both_formalized_fields"])
    out["agreement: disagreements"] = str(len(a["disagreements"]))
    out["agreement: disagreements from the policy ambiguity"] = str(a["policy_disagreements"])
    # the most frequent primary reason of A1's unformalised entries, per blind set (v1 held-out and v2: clean items)
    out["most frequent primary gap, v3"] = c.most_common(1)[0][0]
    held = json.loads((ROOT / "benchmark" / "outside" / "heldout_verdicts.json").read_text())
    h1 = json.loads((ROOT / "benchmark" / "outside" / "heldout_readings.json").read_text())["items"]
    ch = Counter(_run_dev().primary(u["reasons"]) for e in h1 if e["id"] not in set(held["contaminated_items"])
                 for u in e["unformalized"])
    out["most frequent primary gap, v1 held-out clean"] = ch.most_common(1)[0][0]
    R2 = _v2()
    its2, dirty2 = R2.items(), set(R2.CONTAMINATED)
    c2 = Counter(min(u["reasons"], key=R2.REASONS.index) for e in R2.load("readings.json")["items"]
                 if its2[e["id"]]["source_id"] not in dirty2 for u in e["unformalized"])
    out["most frequent primary gap, v2 clean"] = c2.most_common(1)[0][0]
    for name, cc in (("v1 held-out clean", ch), ("v2 clean", c2), ("v3", c)):
        (top, k), (_, k2) = cc.most_common(2)
        out[f"primary gap counts, {name}"] = f"{top} {k} of {sum(cc.values())}, next {k2}"
        out[f"primary gap, {name}: entries"], out[f"primary gap, {name}: {top}"] = str(sum(cc.values())), str(k)
    return out


# ---------------------------------------------------------------- pass 7: one class reading of outside set 3, followed

V3_EXAMPLE_ITEM = "shu_am257_notes:09"      # Harten's lemma: one of the two stated readings, and the whole of its reading
# The item's sentence in TeX; `_v3_detex` undoes the markup and a test compares the result with the item file.
V3_EXAMPLE_SENTENCE_TEX = (
    r"If a scheme can be written as $\bar{u}_j^{n+1} = \bar{u}_j + \lambda(C_{j+1/2} \Delta_+\bar{u}_j - D_{j-1/2} "
    r"\Delta_-\bar{u}_j)$ with $C_{j+1/2} \ge 0$, $D_{j+1/2} \ge 0$, $1 - \lambda(C_{j+1/2} + D_{j+1/2}) \ge 0$ and "
    r"$\lambda = \Delta t/\Delta x$, then it is TVD.")
V3_EXAMPLE_CONDITIONS = ["a_lo >= 0", "b_hi <= 0", "lam >= 0", "lam*(a_hi - b_lo) <= 1"]
V3_EXAMPLE_CONDITIONS_TEX = r"$a_{lo} \ge 0$, $b_{hi} \le 0$, $\lambda \ge 0$, $\lambda(a_{hi} - b_{lo}) \le 1$"
V3_EXAMPLE_FILE = HERE / "set_three_example.tex"


def _v3_detex(s: str) -> str:
    """The plain text of V3_EXAMPLE_SENTENCE_TEX as the item file has it (the file's increment sign is U+2206)."""
    parts = s.split("$")
    assert len(parts) % 2 == 1
    for i in range(1, len(parts), 2):
        for a, b in (("\\bar{u}", "ū"), ("\\lambda", "λ"), ("\\Delta_+", "∆+"), ("\\Delta_-", "∆−"), ("\\Delta ", "∆"),
                     ("\\ge", "≥"), ("-", "−")):
            parts[i] = parts[i].replace(a, b)
    return "".join(parts)


def v3_example() -> dict:
    """One of the two stated readings of outside set 3 from the printed sentence to its two verdicts, read from the
    frozen files: the item (items.jsonl: the sentence, the collector's quantifier), reader A1's reading
    (readings.json: the class claim, its conditions, `states_sentence`, the `narrowed` list and the reader's note on
    what was narrowed), the class spec the scorer wrote from the draft (specs/), the stored verdicts at the newer
    pin (verdicts_new.json: the verdict on the class claim, the reading's verdict on its special case and its
    verdict for the sentence), and the relation the narrowing module gives a universal quantifier. Nothing is run
    by the checker."""
    from physverify.schemes import claims as C, narrowing as N
    d = ROOT / "benchmark" / "outside_v3"
    (item,) = [x for x in map(json.loads, (d / "items.jsonl").read_text().splitlines()) if x["id"] == V3_EXAMPLE_ITEM]
    readings = json.loads((d / "readings.json").read_text())["items"]
    (entry,) = [x for x in readings if x["id"] == V3_EXAMPLE_ITEM]
    (reading,) = entry["readings"]
    (comp,) = reading["formalization"]
    (narrowed,) = reading["narrowed"]
    spec = json.loads((d / "specs" / "three-point-monotone-flux-class.json").read_text())
    stored = json.loads((d / "verdicts_new.json").read_text())["a1"]
    (scored,) = [r for r in stored["readings"] if r["id"] == V3_EXAMPLE_ITEM]
    (part,) = scored["components"]
    named = stored["groups"][part["key"]][comp["claim"]]
    note = reading["narrowing"]
    stated = [e["id"] for e in readings if e["readings"]]
    return {"id": item["id"], "location": item["location"],
            "sentence in TeX equals the item file's sentence": str(_v3_detex(V3_EXAMPLE_SENTENCE_TEX) == item["sentence"]),
            "collector's quantifier": item["quantifier"], "collector's quantifier kind": item["quantifier_kind"],
            "quantified over": ", ".join(item["quantified_over"]),
            "expected alone": item["expected_alone"], "expected with_hypotheses": item["expected_with_hypotheses"],
            "sentences of the set with a reading": ", ".join(stated),
            "readings": str(len(entry["readings"])), "reading covers": ", ".join(scored["fields"]),
            "parts of the reading": str(len(reading["formalization"])),
            "parts left unformalised": str(sum("unformalized" in c for c in reading["formalization"])),
            "claim kind": comp["claim"], "relation": comp["relation"],
            "conditions": "; ".join(comp["params"]["conditions"]),
            "conditions are the spec's": str(spec["claims"][comp["claim"]]["conditions"] == comp["params"]["conditions"]
                                             == V3_EXAMPLE_CONDITIONS and json.loads(part["key"])[2]["conditions"] == V3_EXAMPLE_CONDITIONS),
            "spec name": spec["name"], "spec has a scheme block": str("scheme" in spec or "pde" in spec),
            "reading states the sentence": str(reading["states_sentence"]),
            "narrowed parameter": narrowed["param"], "its quantifier, by the reader": narrowed["quantifier"],
            "its quantifier, as scored": ", ".join(n["quantifier"] for n in scored["rule5_narrowed"]),
            "note: the lemma allows any coefficients": str(
                "the lemma allows any increment coefficients C_{j+1/2}, D_{j-1/2} (functions of the whole state, e.g. "
                "the data-dependent coefficients of limited wide-stencil schemes)" in note),
            "note: narrowed to the flux difference quotients": str(
                "narrowed to three-point conservative schemes with the natural increments (difference quotients of "
                "the flux F in its second and first arguments)" in note),
            "note: the pointwise bound is strengthened to a uniform one": str(
                "is strengthened to the uniform lam (a_hi - b_lo) <= 1 (the class kind takes box bounds)" in note),
            "note: the reading not taken": str(
                "Other reading, not taken: the whole lemma, which needs a class kind over arbitrary incremental "
                "coefficients (none exists)" in note),
            "verdict on the class claim": named["verdict"], "its label": named["guarantee"],
            "verdict of the reading on its special case": scored["verdict"],
            "verdict for the sentence as printed": scored["sentence_verdict"],
            "relation of a special case to a universal sentence": N.RELATION[N.UNIVERSAL],
            "a VERIFIED necessary condition gives": N.for_reading(reading, C.VERIFIED)}


def _v3_example_tex(t: dict | None = None) -> str:
    """The display of the set-3 example (set_three_example.tex, input by main.tex): the printed sentence, the class claim
    the reader wrote with its conditions, what the reading fixed, and the two verdicts. The verdicts, the claim
    kind, the item and the quantifier are read from `v3_example`; the words around them are fixed here and a test
    checks each against the same record."""
    t = t or v3_example()
    assert t["sentence in TeX equals the item file's sentence"] == t["conditions are the spec's"] == "True"
    assert (t["narrowed parameter"], t["its quantifier, by the reader"], t["its quantifier, as scored"]) == (
        "increment coefficients C, D", "universal", "universal")
    assert t["spec name"].startswith("Every three-point conservative scheme v_i = u_i - lam (F(u_i, u_i+1) - F(u_i-1, u_i)) "
                                     "whose flux has difference quotients dF/da in [a_lo, a_hi]")
    assert all(t[k] == "True" for k in t if k.startswith("note: ")) and t["reading states the sentence"] == "False"
    assert t["a VERIFIED necessary condition gives"] == t["verdict for the sentence as printed"]
    VT = {k: v + "{}" for k, v in VERDICT_TEX.items()}
    kind = t["collector's quantifier kind"]
    rows = [
        ("the sentence, as printed", f"``{V3_EXAMPLE_SENTENCE_TEX}'' (item \\code{{{_tex(t['id'])}}}; the collector "
         f"recorded it as {kind} over ``{t['quantified over']}'')"),
        ("the class claim the reader wrote", f"\\code{{{_tex(t['claim kind'])}}}: every scheme $u_i^{{\\mathrm{{new}}}} = "
         "u_i - \\lambda\\bigl(F(u_i, u_{i+1}) - F(u_{i-1}, u_i)\\bigr)$ whose flux $F(a, b)$ has difference quotients "
         "in $a$ within $[a_{lo}, a_{hi}]$ and in $b$ within $[b_{lo}, b_{hi}]$ is TVD, under the conditions "
         + V3_EXAMPLE_CONDITIONS_TEX),
        ("what the reading fixed", "the increment coefficients $C$, $D$, which the sentence leaves free (the reader "
         f"recorded its quantifier over them as {t['its quantifier, by the reader']}): here $C_{{j+1/2}} = -\\bigl(F(u_j, u_{{j+1}}) - F(u_j, u_j)\\bigr)/"
         "\\Delta_+u_j$ and $D_{j-1/2} = \\bigl(F(u_j, u_j) - F(u_{j-1}, u_j)\\bigr)/\\Delta_-u_j$, each within one "
         "bound for all states"),
        ("the verdicts", f"on the class claim {VT[t['verdict on the class claim']]} (label ``{t['its label']}''); on the "
         f"sentence as printed {VT[t['verdict for the sentence as printed']]}"),
    ]
    out = ["% generated from benchmark/outside_v3/ by `paper_numbers.py --write-table`; do not edit",
           "\\begin{tabularx}{\\linewidth}{@{}>{\\raggedright\\arraybackslash}p{2.9cm}>{\\raggedright\\arraybackslash}X@{}}",
           "\\toprule"]
    out += [f"{a} & {b} \\\\" + ("" if i == len(rows) - 1 else " \\addlinespace") for i, (a, b) in enumerate(rows)]
    return "\n".join(out + ["\\bottomrule", "\\end{tabularx}"]) + "\n"


TIMELINE_FILE = HERE / "timeline_table.tex"
# The steps of the timeline of outside sets 2 and 3 (timeline_table.tex): what happened, and the keys of the commits
# that hold it. The words are fixed here; `timeline` reads each commit from the scorers' constants, the records and
# git, and checks that each step is an ancestor of the next.
TIMELINE = (
    ("outside set 2 is frozen", ("v2.frozen",)),
    ("a claim kind for SSP time stepping, \\code{ssp\\_preserves}, is added: by the records before the set was "
     "opened; they do not name the session that wrote it", ("tl.v2.kind",)),
    ("two pins are fixed for outside set 2 before any of its sentences is read: the pin of the held-out half, and a "
     "newer one that has the kind of step 2", ("v2.old", "v2.new")),
    ("outside set 2 is read blind and scored at both pins, each reading's verdict on its own special case against "
     "the value expected for the sentence: the \\emph{first score}", ("tl.v2.firstrun",)),
    ("the class kind for SSP time stepping and the kind for the SSP coefficient of one method are added",
     ("tl.v2.classkinds",)),
    ("the narrowing rule is written and the quantifiers of outside set 2 are marked, both with its verdicts in view; "
     "under the rule the set is scored again, \\emph{as printed}, and no frozen file is changed", ("v3.rule",)),
    ("outside set 3 is frozen, with the narrowing rule fixed; this commit is its older pin", ("v3.freeze",)),
    ("the two TVD class kinds are added, by a session that was not shown the sentences; a later commit is the newer "
     "pin", ("v3.kinds.commit", "v3.new")),
    ("outside set 3 is read blind, the reader recording each quantifier, and scored once at both pins: "
     "\\emph{primary}, the sentence as printed under the rule; \\emph{secondary}, each reading's verdict on its own "
     "special case, as in step 4", ("v3.firstrun",)),
)


def timeline() -> dict:
    """The order of events for outside sets 2 and 3, from the records and git (no checker runs): the freeze of each
    set and the pins (the scorers' constants), the commit that added the kind `ssp_preserves` (the first commit in
    which physverify/claimkinds.py has it; V2_RESULTS.md names the same commit), the first commit holding a verdict
    file of each set, the commit that added the SSP class kinds, the commit of the narrowing rule (which is also the
    first to hold the marking of outside set 2's quantifiers, POSTHOC_NARROWING.md), and the commit of the TVD class
    kinds. Each step is an ancestor of the next."""
    R2, R3 = _v2(), _v3()
    first = lambda *args: _git_out("log", "--reverse", "--format=%H", *args).split()[0][:7]
    kind = first('-S"ssp_preserves"', "--", "physverify/claimkinds.py")
    classkinds = first('-S"ssp_class_preserves"', "--", "physverify/claimkinds.py")
    coefficient = first('-S"ssp_coefficient"', "--", "physverify/claimkinds.py")
    run2 = first("--", "benchmark/outside_v2/verdicts_new.json", "benchmark/outside_v2/verdicts_old.json")
    run3 = first("--", *(f"benchmark/outside_v3/{f}" for f in R3.VERDICT_FILES))
    marking = first("--", "benchmark/outside_v2/POSTHOC_NARROWING.md")
    results = " ".join((ROOT / "benchmark" / "outside_v2" / "V2_RESULTS.md").read_text().split())
    pin = (ROOT / "benchmark" / "outside_v2" / "V2_PIN.md").read_text()
    chain = [R2.FROZEN, kind, R2.NEW[:7], run2, classkinds, R3.RULE_COMMIT, R3.FROZEN[:7], R3.RANGE[0][0], R3.NEW[:7], run3]
    return {"set 2 frozen": R2.FROZEN, "kind for SSP time stepping": kind,
            "V2_RESULTS.md names that commit, after the freeze": str(
                f"v2 was frozen ({R2.FROZEN}) before both (82218f5, {kind})" in results),
            "the records say the kind was built before the set was opened": str(
                "kind were built after v1's gaps were seen, before v2 was opened" in results),
            "set 2 older pin": R2.OLD[:7], "set 2 newer pin": R2.NEW[:7],
            "the pins were fixed before any reading": str("before any reading of v2" in pin),
            "the kind is in the newer pin": str(_git_ok("merge-base", "--is-ancestor", kind, R2.NEW)),
            "the kind is in the older pin": str(_git_ok("merge-base", "--is-ancestor", kind, R2.OLD)),
            "set 2 first run": run2, "SSP class kinds": classkinds,
            "the SSP coefficient kind is of the same commit": str(coefficient == classkinds),
            "rule": R3.RULE_COMMIT, "the rule's commit is the first with the marking of set 2": str(marking == R3.RULE_COMMIT),
            "set 3 frozen": R3.FROZEN[:7], "set 3 older pin is the freeze": str(R3.OLD == R3.FROZEN),
            "TVD class kinds": R3.RANGE[0][0], "set 3 newer pin": R3.NEW[:7], "set 3 first run": run3,
            "steps": str(len(TIMELINE)),
            "each step is an ancestor of the next": str(all(a != b and _git_ok("merge-base", "--is-ancestor", a, b)
                                                            for a, b in zip(chain, chain[1:])))}


def _timeline_tex(t: dict | None = None) -> str:
    """timeline_table.tex (input by main.tex): one row per step, with its commits printed by key."""
    t = t or timeline()
    assert all(v == "True" for k, v in t.items() if v in ("True", "False") and k != "the kind is in the older pin"), t
    assert t["the kind is in the older pin"] == "False" and int(t["steps"]) == len(TIMELINE)
    out = ["% generated by `paper_numbers.py --write-table` (TIMELINE; the commits by key, from `timeline`); do not edit",
           "\\begin{tabularx}{\\linewidth}{@{}r>{\\raggedright\\arraybackslash}X>{\\raggedright\\arraybackslash}p{2.6cm}@{}}",
           "\\toprule", "step & what happened & commit \\\\ \\midrule"]
    for i, (what, keys) in enumerate(TIMELINE, 1):
        commits = ", ".join(f"\\code{{\\rn{{{k}}}}}" for k in keys)
        out.append(f"{i} & {what} & {commits} \\\\" + ("" if i == len(TIMELINE) else " \\addlinespace"))
    return "\n".join(out + ["\\bottomrule", "\\end{tabularx}"]) + "\n"


EXCERPT_FILE = HERE / "rusanov_excerpt.tex"
EXCERPT_SPEC = "broken-rusanov-wide-cfl.json"
EXCERPT_ITEM = "C07"
EXCERPT_BREAK = " + sqrt((sqrt("          # the one line of the spec that is broken in two for the page, before this


def rusanov_excerpt() -> dict:
    """What the worked example's sentence is on disk: the three entries of its spec that the check reads (the flux
    of the equation, the numerical flux, the claimed bound) and the named claim of the first reading of our
    benchmark's item for the sentence (which spec, which claim kind, which relation, the expected value). Read from
    the two files; nothing is run."""
    spec = json.loads((G / EXCERPT_SPEC).read_text())
    (item,) = [c for c in json.loads((B / "claims.json").read_text())["claims"] if c["id"] == EXCERPT_ITEM]
    reading = item["readings"][0]
    (comp,) = reading["formalization"]
    return {"spec": EXCERPT_SPEC, "pde flux": spec["pde"]["flux"], "numerical flux": spec["scheme"]["numerical_flux"],
            "claimed bound": spec["claims"]["monotone_cfl"], "item": item["id"], "readings of the item": str(len(item["readings"])),
            "reading: spec": comp["spec"], "reading: claim": comp["claim"], "reading: relation": comp["relation"],
            "reading: expected": json.dumps(comp["expected"]),
            "reading: spec is the spec above": str((B / comp["spec"]).resolve() == (G / EXCERPT_SPEC).resolve())}


def _rusanov_excerpt_lines(t: dict | None = None) -> list:
    t = t or rusanov_excerpt()
    flux = t["numerical flux"]
    assert flux.count(EXCERPT_BREAK) == 1 and t["reading: spec is the spec above"] == "True"
    a, b = flux.split(EXCERPT_BREAK)
    return [f'spec     "pde": {{"flux": "{t["pde flux"]}"}},',
            f'         "scheme": {{"numerical_flux": "{a}',
            f'             {EXCERPT_BREAK.strip()}{b}"}},',
            f'         "claims": {{"monotone_cfl": "{t["claimed bound"]}"}}',
            f'reading  "spec": "{t["reading: spec"]}",',
            f'         "claim": "{t["reading: claim"]}", "relation": "{t["reading: relation"]}", '
            f'"expected": {t["reading: expected"]}']


def _rusanov_excerpt_tex(t: dict | None = None) -> str:
    """rusanov_excerpt.tex (input by main.tex, in a figure): at most eight lines, verbatim."""
    lines = _rusanov_excerpt_lines(t)
    assert len(lines) <= 8 and max(map(len, lines)) <= 92
    return "\n".join(["% generated from the spec and the benchmark's item by `paper_numbers.py --write-table`; do not edit",
                      "\\begin{verbatim}", *lines, "\\end{verbatim}"]) + "\n"


FUNNEL_TEX = HERE / "funnel_figure.tex"


def _funnel_rows() -> list:
    """The funnel figure's rows, read from benchmark/tally.py (the same rows the text's outside_* numbers come from;
    tests/test_paper_numbers.py checks that they agree): (label, note, sentences, stated sentences, fields decided
    on a special case, of these the fields that match the value expected for the sentence, the wrong ones, fields
    decided as printed as benchmark/tally.py scores them, and a dict of what pass 6 added). "On a special case" is
    each scorer's row with the narrowing rule off: the verdict on what the reader wrote, which in every row here is
    a special case (a test checks that no decided reading of these rows states its sentence without narrowing it).
    "As printed" is the row with the rule on: for outside set 3 the frozen headline; for outside set 2 the post hoc
    row with our annotation of the quantifiers; for the two halves of outside set 1 the post hoc row as
    benchmark/tally.py scores it, where no reading records a quantifier and a narrowed decided reading therefore
    gives UNKNOWN by default. Fields are the scored ones (expected TRUE or FALSE).

    The dict (index 8). "fields with a reading": the fields that at least one reading of the row's sentences
    covers, counted from the readings file. "spec error fields": fields whose reading names a spec the checker
    could not run. "decided readings" and "REFUTED readings": the readings with a decisive verdict on their
    special case. "quantifier": how the quantifier of the narrowed parameter is known for the readings decided on a
    special case: "recorded" (every reading of the file carries a `narrowed` list: the reader wrote it), "marked
    afterwards" (the file has none and the row is scored with our post hoc annotation), "not recorded" (the file
    has none and nothing was marked), or "nothing decided" (no reading of the row has a decisive verdict on its
    special case, so no quantifier is needed: nothing can pass to the sentence). "as printed": the count of fields
    decided as printed, or None where it is not determined ("not recorded")."""
    T = _tally()
    held, v2, v3, dev = T.heldout_rows(), T.v2_rows(), T.v3_rows(), T.dev_rows()
    new, new3 = _v2().NEW, _v3().NEW
    H, R2, R3, RD = (T._mod(n) for n in ("run_heldout", "run_v2", "run_v3", "run_dev"))
    hi, v2i = H.heldout_items(), R2.items()
    a1 = H.load()["items"]
    readings = {"held clean": [e for e in a1 if hi[e["id"]]["source_id"] not in H.CONTAMINATED], "held all": a1,
                "v2": [e for e in R2.load("readings.json")["items"] if v2i[e["id"]]["source_id"] not in R2.CONTAMINATED],
                "v3": R3.load("readings.json")["items"], "dev": RD.load()["items"]}

    def row(label, note, special, printed, entries, annotated=False):
        c, p = _tally_counts(special), _tally_counts(printed)
        assert (c["items"], c["stated"]) == (p["items"], p["stated"]) and p["match"] == p["wrong"] == 0
        f = _readings_to_fields(entries)
        assert f["sentences"] == c["items"] and f["sentences with a reading"] >= c["stated"]
        rs = [r for e in entries for r in e["readings"]]
        recorded = sum("narrowed" in r for r in rs)
        assert recorded in (0, len(rs))
        how = ("nothing decided" if c["decided_readings"] == 0 else "recorded" if recorded else
               "marked afterwards" if annotated else "not recorded")
        # amendment (e): the column on a special case by verdict, not by MATCH / WRONG (the same fields)
        by = _special_unscored_outside()[tuple(special[k] for k in ("bench", "split", "pin", "expected", "set"))]["scored"]
        assert sum(by.values()) == c["decided_fields"] and set(by) <= {"VERIFIED", "REFUTED"}, by
        more = {"VERIFIED fields": by["VERIFIED"], "REFUTED fields": by["REFUTED"],
                "fields with a reading": f["fields with a reading"], "spec error fields": c["spec_error"],
                "decided readings": c["decided_readings"], "REFUTED readings": special["verdicts"].get("REFUTED", 0),
                "VERIFIED readings": special["verdicts"].get("VERIFIED", 0),
                "quantifier": how, "as printed": None if how == "not recorded" else p["decided_fields"]}
        return (label, note, c["items"], c["stated"], c["decided_fields"], c["match"], c["wrong"], p["decided_fields"], more)

    clean = "without both contaminated sources"
    # the row labels are the fixed names of the paper's table of benchmarks (tab:names)
    return [row("outside set 1 (held-out half)", "clean sources", T.find(held, set=clean, rule="off"),
                T.find(held, set=clean, rule="on"), readings["held clean"]),
            row("outside set 1 (held-out half)", "all, incl.\\ two contaminated sources",
                T.find(held, set="all", rule="off"), T.find(held, set="all", rule="on"), readings["held all"]),
            row("outside set 2", "clean sources", T.find(v2, pin=new, expected="P", set="clean", rule="off"),
                T.find(v2, pin=new, expected="P", set="clean", rule="on, annotated"), readings["v2"], annotated=True),
            row("outside set 3", "all sources", T.find(v3, pin=new3, expected="P", set="all", rule="off"),
                T.find(v3, pin=new3, expected="P", set="all", rule=T.V3_RULE), readings["v3"]),
            row("outside set 1 (development half)", "tuned on, readers not blind", T.find(dev, rule="off"),
                T.find(dev, rule="on"), readings["dev"])]


def funnel() -> dict:
    """The funnel figure (funnel_figure.tex): per benchmark row, sentences -> stated, then in fields: with a
    reading, decided on a special case, of these VERIFIED and REFUTED (not scored since amendment (e); before it
    the scorers' MATCH and WRONG, which the rows still carry at index 5 and 6), and decided as printed (or not determined,
    where no quantifier is on record for the fields decided on a special case); from benchmark/tally.py and the
    readings files."""
    out = {}
    for r in _funnel_rows():
        m = r[8]
        printed = "not determined" if m["as printed"] is None else str(m["as printed"])
        out[f"{r[0]} ({r[1]})"] = (f"{r[2]} sentences -> {r[3]} stated; fields with a reading {m['fields with a reading']}"
                                   f" (spec error {m['spec error fields']}); fields decided on a special case {r[4]}, of "
                                   f"these {m['VERIFIED fields']} VERIFIED and {m['REFUTED fields']} REFUTED (not "
                                   f"scored, amendment (e)); fields decided as printed {printed} "
                                   f"(quantifier: {m['quantifier']})")
    return out


def funnel_steps() -> dict:
    """Pass 7: the arithmetic from one column of the funnel to the next, for the two rows where a reader could not
    follow it, and what the column "decided on a special case" counts, as the scorers count it.

    The column is benchmark/tally.py's `decided_fields` with the narrowing rule off: the fields whose score is
    MATCH or WRONG. A scorer gives a field one of these only if its expected value is TRUE or FALSE and a reading
    that covers it has a decisive verdict (run_dev.score: an expected UNSURE is UNSCORED whatever the verdict; a
    verdict that is not decisive is a GAP). So a field with a reading falls into exactly one of: decided; not
    scored (expected UNSURE); spec error; undecided (expected TRUE or FALSE, no decisive reading). Counted here from
    the scorers' own rows (run_heldout.evaluate, run_dev.evaluate through benchmark/tally.py), and checked against
    the funnel's rows. Nothing is run by the checker."""
    from collections import Counter
    T = _tally()
    H, R3, RD = (T._mod(n) for n in ("run_heldout", "run_v3", "run_dev"))
    held_clean, held_all, _, v3, dev = _funnel_rows()
    name = {"MATCH": "decided", "WRONG": "decided", "UNSCORED": "not scored", "GAP": "undecided", "SPEC_ERROR": "spec error"}

    def split(pairs) -> Counter:
        """pairs: (readings entry, {field: score}). Counts the fields that a reading covers, by outcome."""
        c: Counter = Counter()
        for e, score in pairs:
            for f in sorted({f for r in e["readings"] for f in _cover(r)}):
                c[name[score[f]]] += 1
        return c

    a1, items = H.load(), H.heldout_items()
    v = json.loads((T.V1 / "heldout_verdicts.json").read_text())
    rows = H.evaluate(a1, items, T.heldout_verdicts(v, a1), False)
    entries = {e["id"]: e for e in a1["items"]}
    is_clean = lambda r: r["source"] not in H.CONTAMINATED
    held = {"all": split((entries[r["id"]], r["score"]) for r in rows),
            "clean": split((entries[r["id"]], r["score"]) for r in rows if is_clean(r)),
            "contaminated": split((entries[r["id"]], r["score"]) for r in rows if not is_clean(r))}
    _, _, drows = T.dev_scored(False)
    d = split((r["_e"], r["score"]) for r in drows)
    open_dev = [r for r in drows if any(a["verdict"] not in ("VERIFIED", "REFUTED", "REFUTED_EMPIRICALLY") for a in r["actual"])]
    for c, row in ((held["all"], held_all), (held["clean"], held_clean), (d, dev)):
        assert c["decided"] == row[4] and sum(c.values()) == row[8]["fields with a reading"] and c["spec error"] == 0
    out = {}
    for label, c in (("held-out, all sources", held["all"]), ("held-out, clean sources", held["clean"]),
                     ("held-out, contaminated sources", held["contaminated"]), ("development", d)):
        out[f"{label}: fields with a reading"] = str(sum(c.values()))
        out.update({f"{label}: of these {k}": str(c[k]) for k in ("decided", "not scored", "undecided", "spec error")})
    out["development: readings without a decisive verdict"] = str(sum(
        a["verdict"] not in ("VERIFIED", "REFUTED", "REFUTED_EMPIRICALLY") for r in drows for a in r["actual"]))
    out["development: fields of those readings, by outcome"] = ", ".join(
        f"{n} {k}" for k, n in sorted(split((r["_e"], r["score"]) for r in open_dev).items()))
    # from stated sentences to fields with a reading: two fields per sentence where every reading covers both
    clean_entries = [entries[r["id"]] for r in rows if is_clean(r)]
    for label, es in (("held-out, clean sources", clean_entries), ("set 3", R3.load("readings.json")["items"]),
                      ("development", RD.load()["items"])):
        f = _readings_to_fields(es)
        out.update({f"{label}: {k}": str(f[k]) for k in ("sentences with a reading", "readings", "readings covering both fields",
                                                        "readings covering one field", "fields with more than one reading")})
        out[f"{label}: every reading covers both fields"] = str(f["readings covering one field"] == 0)
    assert int(out["set 3: readings covering both fields"]) * 2 == v3[8]["fields with a reading"]
    # the scorers' rule, read from their code: an expected UNSURE is not scored whatever the verdict
    from physverify.schemes import claims as C
    scorers = [T._mod(n) for n in ("run_dev", "run_heldout", "run_v2", "run_v3")]
    out["a VERIFIED reading of a field expected UNSURE scores"] = ", ".join(S.score("UNSURE", C.VERIFIED) for S in scorers)
    out["an UNKNOWN reading of a field expected TRUE scores"] = ", ".join(S.score("TRUE", C.UNKNOWN) for S in scorers)
    out["a VERIFIED reading of a field expected TRUE scores"] = ", ".join(S.score("TRUE", C.VERIFIED) for S in scorers)
    return out


def _funnel_tex(rows: list | None = None) -> str:
    """A TikZ picture: one row per benchmark and six boxes: sentences, stated, fields with a reading, fields
    decided on a special case, of these the fields VERIFIED (the REFUTED ones beside it: by verdict, not scored,
    amendment (e) of 2026-12-02), and fields decided as printed ("n.d.", not
    determined, where no quantifier is on record). Under each count a bar shows it as a share of what it could be:
    the sentences for the first two, two fields per sentence for the others. The unit changes after the second
    box, so each part carries its unit as a label, a dashed line separates them and no arrow crosses it; a second
    dashed line stands before the last box, which counts another thing. main.tex inputs funnel_figure.tex inside a
    figure."""
    rows = rows if rows is not None else _funnel_rows()
    W, X, XW = 1.15, (4.0, 5.45, 7.0, 8.65, 10.3, 13.2), 11.6     # bar width (cm), the boxes' x positions, the wrong count
    out = ["% generated from the outside benchmarks' results by `paper_numbers.py --write-table`; do not edit",
           "\\begin{tikzpicture}[x=1cm,y=1cm,font=\\small]"]
    heads = ("sentences", "stated", "with a\\\\[-2pt]reading", "decided on a\\\\[-2pt]special case",
             "of these,\\\\[-2pt]\\V", "decided\\\\[-2pt]as printed")
    for x, t in zip(X, heads):
        out.append(f"\\node[font=\\scriptsize\\bfseries,align=center,anchor=south] at ({x},0.38) {{{t}}};")
    out.append(f"\\node[font=\\scriptsize\\bfseries,anchor=south] at ({XW + 0.12:.2f},0.38) {{\\R}};")
    # the unit changes between the second and the third column: a label over each part and a line between them
    mid, last, bottom = (X[1] + X[2]) / 2, (XW + 0.6 + X[5] - W / 2) / 2, -1.05 * (len(rows) - 1) - 0.45
    for a, b, unit in ((X[0] - W / 2, X[1] + W / 2, "counted in sentences"),
                       (X[2] - W / 2, X[5] + W / 2, "counted in fields, two per sentence")):
        out.append(f"\\draw[black!50] ({a:.3f},1.25) -- ({b:.3f},1.25);")
        out.append(f"\\node[font=\\footnotesize\\itshape] at ({(a + b) / 2:.3f},1.47) {{{unit}}};")
    out.append(f"\\draw[dashed,black!50] ({mid:.3f},1.65) -- ({mid:.3f},{bottom:.3f});")
    out.append(f"\\draw[dashed,black!50] ({last:.3f},1.15) -- ({last:.3f},{bottom:.3f});")
    for k, (label, note, items, stated, special, _, _, _, more) in enumerate(rows):
        verified, refuted = more["VERIFIED fields"], more["REFUTED fields"]      # by verdict, not scored (amendment (e))
        y = -1.05 * k
        out.append(f"\\node[anchor=east,align=right,font=\\footnotesize] at ({X[0] - W / 2 - 0.1:.2f},{y:.2f}) "
                   f"{{{label}\\\\[-1pt]{{\\itshape {note}}}}};")
        counts = (items, stated, more["fields with a reading"], special, verified, more["as printed"])
        for i, (x, n, den) in enumerate(zip(X, counts, (items, items) + (2 * items,) * 4)):
            out.append(f"\\node[font=\\bfseries] at ({x},{y + 0.12:.2f}) {{{'n.d.' if n is None else n}}};")
            out.append(f"\\draw[black!25,fill=black!8] ({x - W / 2:.3f},{y - 0.28:.3f}) rectangle "
                       f"({x + W / 2:.3f},{y - 0.16:.3f});")
            if n:
                out.append(f"\\fill[black!60] ({x - W / 2:.3f},{y - 0.28:.3f}) rectangle "
                           f"({x - W / 2 + W * n / den:.3f},{y - 0.16:.3f});")
            if i in (1, 3, 4):                    # no arrow across a dashed line
                out.append(f"\\draw[->,black!50] ({X[i - 1] + W / 2 + 0.1:.3f},{y + 0.12:.3f}) -- "
                           f"({x - W / 2 - 0.1:.3f},{y + 0.12:.3f});")
        out.append(f"\\node[anchor=west] at ({XW},{y + 0.12:.2f}) {{{refuted}}};")
    return "\n".join(out + ["\\end{tikzpicture}"]) + "\n"


def outside_v4() -> dict:
    """The fourth outside set (benchmark/outside_v4): what its freeze record says, and that this repository holds no
    reading, spec or verdict for it. Only FROZEN.md and the directory listing are read, never an item."""
    d = ROOT / "benchmark" / "outside_v4"
    frozen = (d / "FROZEN.md").read_text()
    rows = re.findall(r"^\| `(\w+)` \| (\d+) \| (\d+) \|$", frozen, re.M)
    total = re.search(r"^\| \*\*total\*\* \| \*\*(\d+)\*\* \|", frozen, re.M).group(1)
    names = sorted(p.name for p in d.iterdir())
    return {"status": re.search(r"^Status: \*\*(\w+)\*\*", frozen, re.M).group(1), "items": total,
            "items, summed over the sources": str(sum(int(n) for _, n, _ in rows)),
            "sources": str(len(rows)), "files": ", ".join(names),
            "reading, spec, verdict or result files": str(sum(bool(re.search(r"reading|verdict|spec|result", n, re.I))
                                                              for n in names))}


LATER = ROOT / "benchmark" / "later_readings"


def _pct(n: int, d: int) -> str:
    return f"{100 * n / d:.1f}"


def _span(values: list) -> str:
    """The range of a list of percent strings, low to high, as the paper prints it ("3.2--7.2\\%")."""
    lo, hi = min(values, key=float), max(values, key=float)
    return f"{lo}\\%" if lo == hi else f"{lo}--{hi}\\%"


def outside_v4_result() -> dict:
    """Outside set 4, read and scored (READING_POLICY_PREREG.md, section 11): the generated pages of the scored run
    (RESULTS_v4.md, from the two verdict files), of the coverage bins (COVERAGE_V4.md, from the two binners' files)
    and of the printed-rounding value (PRINTED_ROUNDING_v4.md). Each count is read from those pages and, where the
    frozen files hold it too, recounted from them: the special-case verdicts from verdicts_v4_r{1,2}.json, the bins
    from bins_v4_b{1,2}.json, the bound from the exact enclosure of C. Nothing here runs a checker."""
    from collections import Counter
    res = (LATER / "RESULTS_v4.md").read_text()
    cov = (LATER / "COVERAGE_V4.md").read_text()
    rnd = (LATER / "PRINTED_ROUNDING_v4.md").read_text()
    out = {}
    head = re.search(r"\*\*(\d+) of (\d+) fields with an expected value TRUE or FALSE are decided as printed: (\d+) "
                     r"match, (\d+) wrong\.\*\* Items: (\d+); items stated \(a spec of at least one claim was run\): "
                     r"(\d+); fields decided on a special case: (\d+)\.", res)
    out["primary"] = re.search(r"\| (r\d) \(PRIMARY\) \|", res).group(1)
    out["items"] = head.group(5)
    rows = re.findall(r"^\| (r\d) \([^)]*\) \| (as printed|as printed, the sensitivity|on a special case) \| (\d+) \| "
                      r"(\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|$", res, re.M)
    assert len(rows) == 6, rows
    for r, how, fields, dec, match, wrong, gap, spec_err, look_err, unscored in rows:
        tag = {"as printed": "printed", "as printed, the sensitivity": "sensitivity",
               "on a special case": "special"}[how]
        out[f"{r}: fields"], out[f"{r}: unscored"] = fields, unscored
        out.update({f"{r}: {tag}": dec, f"{r}: {tag} match": match, f"{r}: {tag} wrong": wrong,
                    f"{r}: {tag} spec errors": spec_err})
    assert (head.group(1), head.group(2), head.group(3), head.group(4), head.group(7)) == (
        out["r1: printed"], out["r1: fields"], out["r1: printed match"], out["r1: printed wrong"], out["r1: special"])
    for r in ("r1", "r2"):
        sec = res[res.index(f"## Claims of reader {r}"):]
        m = re.search(r"- claims: (\d+); with a candidate kind \(layer B\): (\d+); run: (\d+)\.", sec)
        out[f"{r}: claims"], out[f"{r}: with a kind"], out[f"{r}: run"] = m.groups()
        out[f"{r}: without a kind"] = str(int(m.group(1)) - int(m.group(2)))
        m = re.search(r"- no kind, by layer-B miss: direction (\d+), existential_scheme (\d+), no_row (\d+)\.", sec)
        out[f"{r}: miss direction"], out[f"{r}: miss existential"], out[f"{r}: miss no row"] = m.groups()
        # recounted from the verdict file: the fields decided on a special case, and the claims run
        v = json.loads((LATER / f"verdicts_v4_{r}.json").read_text())
        special = [f for f in v["fields"] if f["special"] in ("VERIFIED", "REFUTED")]
        # decided as printed in the verdict file: only fields the page leaves unscored (expected value UNSURE)
        out[f"{r}: printed, unscored fields"] = str(sum(f["printed"] in ("VERIFIED", "REFUTED") for f in v["fields"]))
        stated = {f["id"] for f in v["fields"] if f["claims"]}
        out[f"{r}: stated"] = str(len(stated))
        assert len(special) >= int(out[f"{r}: special"])         # the page scores only TRUE/FALSE fields of these
        lean = {e["lean"] for g in v["groups"].values() for k, e in g.items() if not k.startswith("_")}
        out[f"{r}: Lean labels"] = ", ".join(sorted(lean))
        n = int(out[f"{r}: run"])
        # 95% upper bound with 0 wrong in n: about 3/n; above 100% (n < 3) it says nothing, and is not printed
        out[f"{r}: rule of three, %"] = str(round(300 / n)) if n >= 3 else "no information"
    # the coverage bins: each reader's claims without a kind, both binners, percent of those claims
    m = re.search(r"exactly the claims of .* whose layer-B entry has no kind \(r1: (\d+), r2: (\d+)\)", cov)
    assert m.groups() == (out["r1: without a kind"], out["r2: without a kind"]), m.groups()
    bins = {b: json.loads((LATER / f"bins_v4_{b}.json").read_text()) for b in ("b1", "b2")}
    for r in ("r1", "r2"):
        sec = cov[cov.index(f"### {r} ("):]
        sec = sec[:sec.index("| total |")]
        cells = {name: (int(a), int(b)) for name, a, b in
                 re.findall(r"^\| ([^|]+?) \| (\d+) \([\d.]+%\) \| (\d+) \([\d.]+%\) \|$", sec, re.M)}
        n = int(out[f"{r}: without a kind"])
        for b_i, b in enumerate(("b1", "b2")):           # recount from the binners' files
            entries = [e for e in bins[b]["entries"] if e["reader"] == r]
            assert len(entries) == n, (b, r, len(entries))
            got = Counter(e["bin"] for e in entries)
            got["F?"] = sum(e["bin"] == "L" and bool(e["f_query"]) for e in entries)
            got["K direction"] = sum(e["bin"] == "K" and e["sub"] == "direction" for e in entries)
            assert (got["K"], got["X"], got["F"], got["L"], got["F?"], got["K direction"]) == (
                cells["K"][b_i], cells["X"][b_i], cells["F"][b_i], cells["L (with F?)"][b_i],
                cells["F? (L with F?)"][b_i], cells["K: direction"][b_i]), (r, b, got)
            for name in ("K", "X", "F"):
                out[f"{r} {b}: {name}"] = str(cells[name][b_i])
            out[f"{r} {b}: F?"] = str(cells["F? (L with F?)"][b_i])
            out[f"{r} {b}: L"] = str(cells["L (with F?)"][b_i])
            out[f"{r} {b}: L without F?"] = str(cells["L without F?"][b_i])
            out[f"{r} {b}: K direction"] = str(cells["K: direction"][b_i])
            out[f"{r} {b}: K no_row"] = str(cells["K: no_row"][b_i])
            assert sum(cells[x][b_i] for x in ("K", "X", "F", "L (with F?)")) == n
        bb = ("b1", "b2")
        out[f"{r}: K range"] = _span([_pct(int(out[f"{r} {b}: K"]), n) for b in bb])
        out[f"{r}: X range"] = _span([_pct(int(out[f"{r} {b}: X"]), n) for b in bb])
        # a new kind inside the format: F to F + F?; a new layer: L without F? to L (both binners)
        out[f"{r}: F range"] = _span([_pct(int(out[f"{r} {b}: F"]) + d * int(out[f"{r} {b}: F?"]), n)
                                      for b in bb for d in (0, 1)])
        out[f"{r}: L range"] = _span([_pct(int(out[f"{r} {b}: L without F?"]) + d * int(out[f"{r} {b}: F?"]), n)
                                      for b in bb for d in (0, 1)])
        out[f"{r}: K count range"] = "--".join(sorted({out[f"{r} {b}: K"] for b in bb}, key=int))
        out[f"{r}: K direction range"] = "--".join(sorted({out[f"{r} {b}: K direction"] for b in bb}, key=int))
        out[f"{r}: K no_row range"] = "--".join(sorted({out[f"{r} {b}: K no_row"] for b in bb}, key=int))
    m = re.search(r"^\| pooled \| (\d+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \|$", cov, re.M)
    out["bins: claims"], out["bins: raw four"], out["bins: kappa four"], out["bins: raw five"], \
        out["bins: kappa five"] = m.groups()
    assert int(out["bins: claims"]) == int(out["r1: without a kind"]) + int(out["r2: without a kind"])
    out["bins: disagree"] = re.search(r"^## Disagreements \(four bins\)\n\n(\d+) claims\.", cov, re.M).group(1)
    dis = dict(((a, b), c) for a, b, c in re.findall(r"^\| ([KXFL]) \| ([KXFL]) \| (\d+) \|$", cov, re.M))
    out["bins: disagree F/L"] = str(int(dis.get(("F", "L"), 0)) + int(dis.get(("L", "F"), 0)))
    out["bins: disagree K/L"] = str(int(dis.get(("K", "L"), 0)) + int(dis.get(("L", "K"), 0)))
    out["bins: disagree other"] = str(int(out["bins: disagree"]) - int(out["bins: disagree F/L"])
                                      - int(out["bins: disagree K/L"]))
    # recounted from the binners' files: the four-bin disagreements, and how many involve an L marked F?
    by = {b: {(e["reader"], e["id"], e["claim_index"]): e for e in bins[b]["entries"]} for b in ("b1", "b2")}
    dis4 = [k for k in by["b1"] if by["b1"][k]["bin"] != by["b2"][k]["bin"]]
    assert str(len(dis4)) == out["bins: disagree"]
    out["bins: disagree with F?"] = str(sum(any(by[b][k]["bin"] == "L" and by[b][k]["f_query"] for b in by)
                                           for k in dis4))
    # both readers together: claims layer B mapped, and claims a binner put in K (per binner)
    out["kinded"] = str(int(out["r1: with a kind"]) + int(out["r2: with a kind"]))
    out["K count range, both readers"] = "--".join(sorted({str(int(out[f"r1 {b}: K"]) + int(out[f"r2 {b}: K"]))
                                                           for b in ("b1", "b2")}, key=int))
    # the post hoc text match (labelled post hoc on the page): every binner, every reader, the same count
    ph = re.findall(r"^\| (r\d) \| (\d+) \| (b\d) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|$",
                    cov[cov.index("## Post hoc"):], re.M)
    assert len(ph) == 4 and len({p[1] for p in ph}) == 1 and all(p[7] == p[1] for p in ph), ph
    out["post hoc: CFL text match"] = ph[0][1]
    rep = _load_module(LATER / "coverage_bins_v4_report.py", "coverage_bins_v4_report")
    hits = sorted({v["id"] for v in map(json.loads, (LATER / "view_v4.jsonl").read_text().splitlines())
                   if rep.cfl_phrase(v)})
    assert len(hits) == 1, hits
    out["post hoc: item"] = hits[0]
    for r in ("r1", "r2"):        # every binned claim of the item, per reader: the count of the page, all bin L
        got = [by[b][k]["bin"] for b in by for k in by[b] if k[0] == r and k[1] == hits[0]]
        assert len(got) == 2 * int(out["post hoc: CFL text match"]) and set(got) == {"L"}, (r, got)
    # printed rounding: the exact enclosure of C, the printed value and the bound of section 11
    lo = Fraction(re.search(r"^- lo = (\d+/\d+)$", rnd, re.M).group(1))
    hi = Fraction(re.search(r"^- hi = (\d+/\d+)$", rnd, re.M).group(1))
    printed = Fraction("1.508")
    bound = Fraction(1, 2 * 10 ** 3)
    assert lo < hi and abs(lo - printed) <= bound and abs(hi - printed) <= bound
    assert "The row `r1`, `ssp54-printed-coefficient` is labelled `printed_rounding`." in rnd
    out["rounding: C"] = f"{float(lo):.6f}"
    assert f"{float(hi):.6f}" == out["rounding: C"]
    out["rounding: width"] = f"{float(hi - lo):.1e}"
    out["rounding: difference"] = f"{float(lo - printed):.1e}"
    out["rounding: bound"] = f"{float(bound):.0e}"
    out["rounding: printed"] = "1.508"
    labels = (LATER / "RESULTS_v4_LABELS.md").read_text()
    out["rounding: = rows"] = re.search(r"value printed as a finite decimal: (\d+)\.", labels).group(1)
    out["rounding: labelled"] = "1"             # the one row PRINTED_ROUNDING_v4.md labels (asserted above)
    return out


DIFFERENTIAL = ROOT / "benchmark" / "differential"


def differential() -> dict:
    """The full differential run (benchmark/differential): every number of the three sentences RESULTS_FULL.md
    prints, read from the summary of results_full.json (which report.py writes, and which
    tests/test_differential.py checks against the rows), the solvers' limit and the case at which the run stopped
    for the encoding error, read from RESULTS_FULL.md. No solver or checker runs here."""
    res = json.loads((DIFFERENTIAL / "results_full.json").read_text())
    s, md = res["summary"], (DIFFERENTIAL / "RESULTS_FULL.md").read_text()
    cm, em, pw = s["compared"], s["emptying"], s["power"]
    p = cm["parts"]
    groups = {g["group"]: g for g in cm["not_compared_groups"]}
    assert list(groups) == ["sufficient", "checker_undecided", "both_timeout"], list(groups)
    assert p["solvers differ"] == p["not defined"] == p["denominator undecided"] == 0
    word = lambda n: "none" if n == 0 else str(n)
    limit = re.search(r"limits (\d+) s and", md).group(1)
    stop = re.search(r"the run stopped at case (g\d+) before any solver", md).group(1)
    # the 30 "emptying spellings" (PREREG_FULL.md, section 3.4) are of two sorts, told apart by the well-formedness
    # rule's own reason: a key whose form empties the domain (a reversed range, a negative bound), and the `uR/uR`
    # spelling, whose domain is not empty but where a term is undefined (a denominator vanishes)
    wf = [r for r in res["cases"] if r["purpose"] == "well_formed"]
    undef = [r for r in wf if r["well_formed"]["why"].startswith("a denominator vanishes")]
    empty = [r for r in wf if r not in undef]
    assert all(r["well_formed"]["why"].endswith(("no nu", "<= -1/2")) for r in empty), [r["id"] for r in empty]
    flagged = lambda rows: sum(r["well_formed"]["well_formed"] == "no" for r in rows)
    agreed = lambda rows: sum(r["checker"] == "VERIFIED" and r["comparison"] == "agreement" for r in rows)
    assert len(wf) == em["cases"] and flagged(wf) == em["flagged_by_well_formedness"]
    assert agreed(empty) == em["agreement_with_a_wrong_verified"] and not any(r["checker"] == "VERIFIED" for r in undef)
    # an agreement needs at least one deciding solver and no other decision against it: count the agreements by how
    # many solvers decided (the other one timed out)
    deciding = collections.Counter(sum(x["outcome"] in ("holds", "fails") for x in r["solvers"].values())
                                   for r in res["cases"] if r["purpose"] == "compare" and r["comparison"] == "agreement")
    assert set(deciding) <= {1, 2} and sum(deciding.values()) == p["agreement"], deciding
    return {"agreement, both solvers decided": str(deciding[2]), "agreement, one solver decided": str(deciding[1]),"cases": str(cm["cases"]), "cases generated": str(len(res["cases"])), "kinds run": str(cm["kinds_run"]),
            "scheme kinds": str(cm["scheme_kinds"]), "agreement": str(p["agreement"]),
            "consistent (weaker sentence)": str(p["consistent (weaker sentence)"]),
            "disagreement": word(p["DISAGREEMENT"]), "not compared": str(p["not compared"]),
            **{f"not compared: {k}": str(g["count"]) for k, g in groups.items()},
            "timeout, at least one solver": str(cm["timeout_any"]),
            "timeout, decided by the other": str(cm["timeout_decided_by_the_other"]),
            "timeout, undecided by both": str(cm["timeout_undecided_by_both"]),
            "emptying spellings": str(em["cases"]),
            "emptying: agreement with a wrong VERIFIED": str(em["agreement_with_a_wrong_verified"]),
            "emptying: flagged by well-formedness": str(em["flagged_by_well_formedness"]),
            "emptying: empty domain": str(len(empty)),
            "emptying: empty domain, agreement with a wrong VERIFIED": str(agreed(empty)),
            "emptying: empty domain, flagged": str(flagged(empty)),
            "emptying: undefined term": str(len(undef)), "emptying: undefined term, flagged": str(flagged(undef)),
            "emptying: undefined term, VERIFIED": word(sum(r["checker"] == "VERIFIED" for r in undef)),
            "power: instances": str(pw["instances"]), "power: wrong answers": str(pw["wrong_answers"]),
            "power: inputs": str(pw["inputs"]), "power: FAULTS rows": str(pw["faults_rows"]),
            "power: well-formedness only": str(pw["well_formedness_only"]),
            "power: solvers too": str(pw["solvers_too"]), "power: missed": word(pw["missed"]),
            "solver limit, s": limit, "stopped at case": stop,
            "retry: case outcomes changed": word(s["retry"]["case_outcomes_changed"]),
            **_differential_unknowns(res, groups["checker_undecided"]["count"]),
            **_irrational_models([json.loads(x) for x in (DIFFERENTIAL / "full_rows.jsonl").read_text().splitlines()],
                                 lambda r: (r["checker"], r["comparison"]))}


NOT_RATIONAL = "not rational: not checked"     # run.py's judge(): a sat model with a value that is not rational


def _irrational_models(rows: list, verdict) -> dict:
    """The solver answers whose sat model holds a value that is not rational (a z3 algebraic number, say): run.py's
    judge() cannot put such a model into the sentence exactly, marks it 'not rational: not checked' and counts the
    answer as `fails` (the preregistration, PREREG.md, says so). Counted per answer and per case; a case is `checked`
    if some solver's model in it was put into the sentence exactly and violates it, else `unchecked` (its agreement
    rests on the solvers' sat answer). Every such case must be a REFUTED that agrees (`verdict(row)` gives the
    checker's verdict and the comparison), so the checker's own exact counterexample stands behind each."""
    answers, checked, unchecked = 0, 0, 0
    for r in rows:
        sv = (r.get("solvers") or {}).values()
        n = sum(s.get("witness_check") == NOT_RATIONAL for s in sv)
        if not n:
            continue
        assert r["outcome"] == "fails" and verdict(r) == ("REFUTED", "agreement"), (r["id"], verdict(r))
        answers += n
        if any((s.get("witness_check") or "").startswith("violates the sentence") for s in sv):
            checked += 1
        else:
            unchecked += 1
    return {"irrational: answers": str(answers), "irrational: cases": str(checked + unchecked),
            "irrational: a model checked": str(checked), "irrational: no model checked": str(unchecked)}


def _differential_unknowns(res: dict, group: int) -> dict:
    """The cases the checker left UNKNOWN and the solvers decided (the group `checker_undecided`), split after the run
    by benchmark/differential/unknown_classes.json (from UNKNOWN_INVESTIGATION.md). Its ids must be exactly the
    cases of that group in results_full.json, each with its row's kind, verdict and answer."""
    cases = json.loads((DIFFERENTIAL / "unknown_classes.json").read_text())["cases"]
    und = {r["id"]: r for r in res["cases"] if r["purpose"] == "compare" and r["comparison"] == "not compared"
           and r["checker"] not in ("VERIFIED", "REFUTED") and r["outcome"] in ("holds", "fails")
           and r["relation"] == "equivalent"}
    ids = [c["id"] for c in cases]
    assert len(ids) == len(set(ids)) == group and set(ids) == set(und), sorted(set(ids) ^ set(und))
    assert all((c["kind"], c["checker"], c["solvers"]) == (und[c["id"]]["kind"], und[c["id"]]["checker"],
                                                           und[c["id"]]["outcome"]) for c in cases)
    n = lambda *k: str(sum(c["class"] in k for c in cases))
    return {"unknown: coverage loss": n("A", "C"), "unknown: missing procedure": n("A"),
            "unknown: witness where a denominator vanishes": n("C"),
            "unknown: invalid entropy pair": n("B-pair", "B-convexity"), "unknown: not an entropy pair": n("B-pair"),
            "unknown: eta'' >= 0 false": n("B-convexity")}


DIFFERENTIAL_BAR_TEX = HERE / "differential_bar_figure.tex"


def _differential_bar_tex(d: dict | None = None) -> str:
    """Section 4's compared run as one stacked bar, each case the same width: agreements, the one case consistent on
    a weaker sentence, the disagreements (none: no width) and the cases not compared; below, the not compared
    enlarged and split by reason (only sufficient / the checker said UNKNOWN, itself split into coverage loss and
    invalid entropy pair / both solvers timed out). Every count is read from `differential()`; the parts must add
    up to the run."""
    d = d or differential()
    n = lambda k: 0 if d[k] == "none" else int(d[k])
    cases, agree, weaker, disagree, nc = (n(k) for k in ("cases", "agreement", "consistent (weaker sentence)",
                                                          "disagreement", "not compared"))
    suff, unk, both = (n(f"not compared: {k}") for k in ("sufficient", "checker_undecided", "both_timeout"))
    cov, pair = n("unknown: coverage loss"), n("unknown: invalid entropy pair")
    assert agree + weaker + disagree + nc == cases and suff + unk + both == nc and cov + pair == unk
    W, H, Z0, ZY = 15.0, 0.6, 3.0, -1.9          # bar width and height (cm); the enlarged bar's left end and its top
    HL = 0.8                                      # the enlarged bar's height: room for its two-line labels
    x = lambda k: W * k / cases                   # the top bar: k cases from its left end
    z = lambda k: Z0 + (W - Z0) * k / nc          # the enlarged bar: k of the not compared from its left end
    word = lambda k: "none" if k == 0 else str(k)
    xa, xw = x(agree), x(agree + weaker + disagree)
    out = ["% generated from benchmark/differential/results_full.json by `paper_numbers.py --write-table`; do not edit",
           "\\begin{tikzpicture}[x=1cm,y=1cm,font=\\footnotesize]",
           f"\\fill[black!12] (0,0) rectangle ({xa:.3f},{H});",
           f"\\fill[black] ({xa:.3f},0) rectangle ({xw:.3f},{H});",
           f"\\fill[black!35] ({xw:.3f},0) rectangle ({W},{H});",
           f"\\draw (0,0) rectangle ({W},{H}); \\draw ({xw:.3f},0) -- ({xw:.3f},{H});",
           f"\\node at ({xa / 2:.3f},{H / 2}) {{{agree} agree with the checker}};",
           f"\\draw ({xa:.3f},{H}) -- ({xa:.3f},{H + 0.3}) node[anchor=south east,inner sep=1pt,xshift=3pt] "
           f"{{{word(weaker)} consistent on a weaker sentence; {word(disagree)} disagree}};",
           f"\\node[anchor=north east,inner sep=2pt] at ({W - 0.05},-0.05) {{{nc} not compared}};",
           f"\\draw[densely dashed,black!60] ({xw:.3f},0) -- ({Z0},{ZY}) ({W},0) -- ({W},{ZY});"]
    parts = [(0, suff, "black!20", f"{suff} the sentence is only sufficient"),
             (suff, suff + cov, "black!40", f"{cov} coverage\\\\loss"),
             (suff + cov, unk + suff, "black!25", f"{pair} invalid\\\\entropy pair"),
             (suff + unk, nc, "black!55", None)]
    for a, b, fill, label in parts:
        out.append(f"\\fill[{fill}] ({z(a):.3f},{ZY - HL:.3f}) rectangle ({z(b):.3f},{ZY});")
        if label:
            out.append(f"\\node[align=center,inner sep=1pt] at ({(z(a) + z(b)) / 2:.3f},{ZY - HL / 2:.3f}) {{{label}}};")
    out += [f"\\draw ({Z0},{ZY - HL:.3f}) rectangle ({W},{ZY});"]
    out += [f"\\draw ({z(k):.3f},{ZY - HL:.3f}) -- ({z(k):.3f},{ZY});" for k in (suff, suff + cov, suff + unk)]
    out += [f"\\draw[decorate,decoration={{brace,mirror,amplitude=3pt}}] ({z(suff):.3f},{ZY - HL - 0.08:.3f}) -- "
            f"({z(suff + unk):.3f},{ZY - HL - 0.08:.3f});",
            f"\\node[anchor=north,inner sep=1pt] at ({(z(suff) + z(suff + unk)) / 2:.3f},{ZY - HL - 0.22:.3f}) "
            f"{{{unk} the checker said \\U}};",
            f"\\node[anchor=south east,inner sep=2pt,align=right] at ({W - 0.05},{ZY:.3f}) "
            f"{{{both} both solvers\\\\timed out}};",
            f"\\node[left,align=right,inner sep=4pt] at ({Z0},{ZY - HL / 2:.3f}) {{the {nc} not compared,\\\\by reason}};",
            "\\end{tikzpicture}"]
    return "\n".join(out) + "\n"


PRINTED_INTERVAL_TEX = HERE / "printed_interval_figure.tex"


def _printed_interval_tex(v4: dict | None = None, xc: dict | None = None) -> str:
    """A printed decimal is an interval: two rulers, each around one printed number, with its half-unit box (the
    numbers that print as it) and the exact value as a dot. (a) Set 4's SSP coefficient, printed 1.508 and stated as
    the exact point, against the checker's enclosure of C (outside_v4_result); (b) one entry of RK4 rounded to 6
    places, read as a box, against the witness the step found in it (crosscheck_rk). The box ends, the half unit and
    the exact values are read from those functions and asserted against each other here."""
    v4 = v4 or outside_v4_result()
    xc = xc or crosscheck_rk()
    W, G = 7.0, 1.0                               # one ruler's width and the gap between the two (cm)

    def panel(x0, s, exact, exact_tex, ends, title, note):
        dec = len(s.split(".")[1])
        ulp, p = Fraction(1, 10 ** dec), Fraction(s)
        lo, hi = p - ulp / 2, p + ulp / 2
        assert lo <= exact <= hi, (s, exact)
        assert ends is None or (Fraction(ends[0]), Fraction(ends[1])) == (lo, hi), (s, ends)
        X = lambda v: x0 + W * float((v - (p - 3 * ulp / 2)) / (3 * ulp))
        fmt = lambda v, k: f"{v.numerator / v.denominator:.{k}f}"
        lo_s, hi_s = ends or (fmt(lo, dec + 1), fmt(hi, dec + 1))
        o = [f"\\node[anchor=south,align=center] at ({x0 + W / 2:.3f},1.55) {{{title}}};",
             f"\\fill[black!12] ({X(lo):.3f},-0.18) rectangle ({X(hi):.3f},0.18);",
             f"\\draw[black!50] ({X(lo):.3f},-0.18) rectangle ({X(hi):.3f},0.18);",
             f"\\draw ({X(p - 3 * ulp / 2):.3f},0) -- ({X(p + 3 * ulp / 2):.3f},0);"]
        for t in (p - ulp, p, p + ulp):
            strong = t == p
            o.append(f"\\draw{'[very thick]' if strong else ''} ({X(t):.3f},-0.1) -- ({X(t):.3f},0.1) "
                     f"node[pos=0,below=2pt,{'' if strong else 'text=black!55'}] {{{fmt(t, dec)}}};")
        o += [f"\\node[anchor=south east,inner sep=1pt,font=\\scriptsize] at ({X(lo):.3f},0.18) {{{lo_s}}};",
              f"\\node[anchor=south west,inner sep=1pt,font=\\scriptsize] at ({X(hi):.3f},0.18) {{{hi_s}}};",
              f"\\draw[black!60] ({X(exact):.3f},0) -- ({X(exact):.3f},0.95);",
              f"\\fill ({X(exact):.3f},0) circle (2pt);",
              f"\\node[anchor=south,inner sep=1pt] at ({X(exact):.3f},0.95) {{{exact_tex}}};",
              f"\\node[anchor=north,align=center,text width={W - 0.4}cm] at ({x0 + W / 2:.3f},-0.75) {{{note}}};"]
        return o

    C, printed, bound = Fraction(v4["rounding: C"]), v4["rounding: printed"], Fraction(v4["rounding: bound"])
    assert Fraction(1, 2 * 10 ** len(printed.split(".")[1])) == bound      # the bound is half a unit of the last digit
    entry, wit = xc["example: entry"], Fraction(xc["example: entry witness"])
    out = ["% generated from paper_numbers.py outside_v4_result and crosscheck_rk by `--write-table`; do not edit",
           "\\begin{tikzpicture}[x=1cm,y=1cm,font=\\footnotesize]"]
    out += panel(0.0, printed, C, f"$C \\approx {v4['rounding: C']}$", None,
                 f"(a) the spec states $C = {printed}$, a point",
                 f"$C$ is not the point {printed}: \\R. It lies in the box of the numbers that print as {printed}, "
                 "so the row is labelled printed rounding.")
    out += panel(W + G, entry, wit, f"${xc['example: entry witness']}$, the witness",
                 (xc["example: entry lo"], xc["example: entry hi"]),
                 f"(b) RK4 at {xc['example: places']} places: an entry of $b$ read as a box",
                 f"The witness lies in the box, and the order conditions hold exactly there: \\V{{}} for a method "
                 "in the box, not for the printed one.")
    out.append("\\end{tikzpicture}")
    return "\n".join(out) + "\n"


def differential_fix1() -> dict:
    """The judged run of the key-path fix (benchmark/differential/fix1, PREREG_FIX1.md): its out-of-sample judgment,
    read from results_fix1.json (run_fix1.py --render, checked against the rows by tests/test_differential_fix1.py):
    the compared cases whose spec, kind and variant the full run did not draw, the cases among them where the
    checker said UNKNOWN and the solvers decided (before the fix and after it), and the disagreements after it.
    And the emptying spellings of that run that the later partial-domain rule moves to MALFORMED, which are in
    sample (partial_domain.json). No solver or checker runs here."""
    fix1 = DIFFERENTIAL / "fix1"
    t = json.loads((fix1 / "results_fix1.json").read_text())["totals"]
    b, a = t["base"], t["after"]
    pd = [x for x in json.loads((fix1 / "partial_domain.json").read_text())["b"] if x["run"].startswith("judged run")]
    # the solvers' models that are not rational, in this run: each case must agree before the fix and after it (so
    # none is among the disagreements or the cases left UNKNOWN that the paper counts)
    judged = {r["id"]: r for r in json.loads((fix1 / "results_fix1.json").read_text())["rows"]}

    def both(r):
        j = judged[r["id"]]
        before, after = [(j[f"checker_{w}"]["verdict"], j[f"comparison_{w}"]) for w in ("base", "after")]
        return before if before == after else (before, after)
    irr = _irrational_models([json.loads(x) for x in (fix1 / "rows_fix1.jsonl").read_text().splitlines()], both)
    return {**irr, "out of sample": str(t["compared_out_of_sample"]),
            "unknown, solvers decide, before": str(sum(b["unknown_solvers_decided_out_of_sample"].values())),
            "unknown, solvers decide, after": str(sum(a["unknown_solvers_decided_out_of_sample"].values())),
            "disagreements after": str(len(a["disagreements"])),
            "partial domain, in sample": str(sum(x["stored"] == "UNKNOWN" and "MALFORMED" in x["after"].values()
                                                 for x in pd))}


LAYER_B_V3 = {r: ROOT / "benchmark" / "later_readings" / f"layer_b_v3_{r}.json" for r in ("r1", "r2")}


def _layer_b_at_copies():
    """benchmark/reading_layer_b.py as it was at the commit that last wrote the two layer-B copies of set 3: the table
    the copies were made with (the rows for v4 of 2026-12-01 came later, with another registry hash; the copies are a
    record and are not made again). Loaded from the git history into a fresh module."""
    import importlib.util
    rels = [str(p.relative_to(ROOT)) for p in LAYER_B_V3.values()]
    commit = subprocess.run(["git", "log", "-1", "--format=%H", "--", *rels], cwd=ROOT, capture_output=True,
                            text=True, check=True).stdout.strip()
    src = subprocess.run(["git", "show", f"{commit}:benchmark/reading_layer_b.py"], cwd=ROOT, capture_output=True,
                         text=True, check=True).stdout
    spec = importlib.util.spec_from_loader(f"reading_layer_b_at_{commit[:12]}", loader=None)
    mod = importlib.util.module_from_spec(spec)
    mod.__file__ = str(ROOT / "benchmark" / "reading_layer_b.py")
    exec(compile(src, f"{commit[:12]}:benchmark/reading_layer_b.py", "exec"), mod.__dict__)
    return mod


def set3_layer_b() -> dict:
    """Set 3, the re-read (READING_POLICY_PREREG.md, section 11, the line of 2026-12-01): how many claims of the two
    readings layer B gives a kind, counted from the two layer-B copies that line names, with the frozen table
    (benchmark/reading_layer_b.py). Counts only; the misses `no_row` are split as that line splits them (no row
    names the family; a row names it but not the property; the property matches but another condition fails)."""
    B = _layer_b_at_copies()
    out = {}
    missing = (B.CLASS_MISSING, B.INSTANCE_MISSING)
    for r, path in LAYER_B_V3.items():
        claims = [c for it in json.loads(path.read_text())["items"] for c in it.get("claims", [])]
        assert all(B.lookup(c) == c["layer_b"] for c in claims), r        # the stored entries are the table's
        sub = {"family in no row": 0, "property in no row of the family": 0, "another condition fails": 0}
        for c in claims:
            if c["layer_b"].get("why") != "no_row":
                continue
            fam = [x for x in B.ROWS if x[1] in ("any", c["scope"]) and (x[2] is None or c["class_family"] in x[2])]
            sub["family in no row" if not fam else "property in no row of the family"
                if not [x for x in fam if x[3] == c["property"]] else "another condition fails"] += 1
        out.update({f"{r}: claims": str(len(claims)),
                    f"{r}: with a kind": str(sum(c["layer_b"]["kind"] not in missing for c in claims)),
                    f"{r}: scope class": str(sum(c["scope"] == "class" for c in claims)),
                    f"{r}: existential scheme": str(sum(c["layer_b"].get("why") == "existential_scheme" for c in claims)),
                    **{f"{r}: {k}": str(v) for k, v in sub.items()}})
    out["claims"] = str(int(out["r1: claims"]) + int(out["r2: claims"]))
    out["with a kind"] = str(int(out["r1: with a kind"]) + int(out["r2: with a kind"]))
    out["scope class"] = str(int(out["r1: scope class"]) + int(out["r2: scope class"]))
    # the line of section 11 states the same counts
    line = " ".join((ROOT / "benchmark" / "READING_POLICY_PREREG.md").read_text().split())
    said = (f"Layer B gives a kind to {out['with a kind']} of {out['claims']} claims ({out['r1: claims']} of `r1` "
            f"and {out['r2: claims']} of `r2`, all of scope `class`)")
    assert said in line and out["scope class"] == out["claims"], said
    assert (f"the family is in no row {out['r1: family in no row']} / {out['r2: family in no row']}" in line)
    return out


P2_BASELINE_REPORT = ROOT / "benchmark" / "p2_baseline" / "eval" / "report.txt"
def p2_baseline() -> dict:
    """The rule-based (non-model) baseline of the workshop paper (benchmark/p2_baseline), from its committed
    eval/report.txt only: the competence floor R6 as the report prints it (rate A: of the dev sentences the primary
    reader stated in full or in part, how many the frozen baseline states at least in part; the floor), and the one
    sentence the baseline states in full with the kind `conservative` while the primary reader states none of it
    (the "conservative" sentence of the result entry, 20261211T081307Z; tests/test_workshop_formalization_numbers.py
    checks that the entry pins this report by sha256 and names this sentence and these numbers). No entry under
    benchmark/prereg/ is read here (tests/test_paper_numbers.py::test_a_prereg_entry_moves_no_number)."""
    report = P2_BASELINE_REPORT.read_text(encoding="utf-8")
    m = re.search(r"^R6 \(as printed at freeze\): rate A (\d+)/(\d+) = ([\d.]+)% on dev, floor (\d+)% .*: NOT MET\.",
                  report, re.M)
    assert m, "no R6 line in report.txt"
    stated, of, rate, floor = m.groups()
    assert f"{100 * int(stated) / int(of):.1f}" == rate and int(stated) / int(of) < int(floor) / 100
    table = report.split("PER-SENTENCE TABLE:", 1)[1].splitlines()[1:]
    rows = [[c.strip() for c in ln.split("|")] for ln in table if re.match(r"\d \| ", ln)]
    # set | id | flags | baseline outcome | refusals | baseline kinds | primary outcome | ...
    trap = [r[1] for r in rows if r[3] == "in full" and r[5] == "conservative" and r[6] == "none"]
    assert len(trap) == 1, trap
    return {"rate A: stated": stated, "rate A: of": of, "rate A": rate, "floor": floor, "trap id": trap[0]}


EC_WHICH = ROOT / "benchmark" / "ec_s4" / "v4" / "out" / "a6" / "which.json"


def ec_dispatch_which() -> dict:
    """The Julia source reader's method choice checked against Julia's which() (benchmark/ec_s4/v4/which_a6.py, its
    committed output out/a6/which.json only): N cases of C3 and mutation round 2 whose reading calls a function with
    more than one method (or whose key name has more than one) and that the frozen reader decides or A6 tags; K of
    them whose verdict rests on a method that is not Julia's pick; and the cases that could not be loaded in Julia.
    The counts are recomputed from the per-case rows, so a summary edited by hand does not pass."""
    d = json.loads(EC_WHICH.read_text(encoding="utf-8"))
    s, rows = d["summary"], d["cases"]
    n, k = len(rows), sum(1 for r in rows if r["dead_method"])
    nc = sum(1 for r in rows if r["agree"] == "not checkable")
    assert (s["N"], s["K"], s["not_checkable"]) == (n, k, nc), "which.json summary disagrees with its rows"
    return {"N": n, "K": k, "not checkable": nc}


EC_STEP2_A4 = ROOT / "benchmark" / "ec_s4" / "v4" / "out" / "STEP2_A4.md"


def ec_a4_record() -> dict:
    """The Julia source reader's A4 (VERIFIED-UNDER on a log-mean helper's log branch) from its committed STEP 2
    record only (benchmark/ec_s4/v4/out/STEP2_A4.md): the round-2 refutations lost to the series branch, per batch,
    as the last comparison (the amendment of entry 20261211T165642Z against main's record) gives them, each equal to
    the record it compares with; the V1 sliver point, where Julia takes the series branch (its relative distance
    from the log mean); and the four amendment toys on which A4 as merged gave VERIFIED-UNDER and the amended A4
    UNKNOWN (W1, W2, W7, W8), with no verdict, reason, tag or label-head change on any set. No entry under
    benchmark/prereg/ is read here."""
    text = EC_STEP2_A4.read_text(encoding="utf-8")
    last = text.split("## Amendment 20261211T165642Z: every change against the record", 1)[1]
    loss = {}
    for b, rec, now in re.findall(r"^- round 2 batch ([ABC]): 0 changed; REFUTED -> UNKNOWN 'series branch' "
                                  r"\(a loss\): (\d+) in the record, (\d+) now$", last, re.M):
        assert rec == now, (b, rec, now)
        loss[b] = int(now)
    assert sorted(loss) == ["A", "B", "C"], loss
    changed = re.findall(r"^- [^:\n]+: (\d+) changed;", last, re.M)
    assert len(changed) >= 11 and set(changed) == {"0"}, changed
    sliver = re.search(r"^- V1 sliver point S \(x = 101/99, y = 1, q = 1/10000 exactly over the reals\).*?`u < 1\.0e-4` "
                       r"true, the value is the series branch's \(true\), which differs from the log mean there by "
                       r"([\d.]+)e-(\d+) \(relative\)", text, re.M)
    assert sliver, "no V1 sliver line"
    rows = {r[1]: r for r in (l.split(" | ") for l in text.splitlines() if re.match(r"\| \w+ \| [VW]\d \| ", l))}
    merged_wrong = [e for e, r in rows.items() if e.startswith("W") and r[3] == "UNKNOWN"
                    and r[-1].startswith("VERIFIED-UNDER;")]
    assert merged_wrong == ["W1", "W2", "W7", "W8"], merged_wrong
    assert all("argument y is rebound" in rows[w][-2] for w in ("W7", "W8"))
    return {"loss A": str(loss["A"]), "loss B": str(loss["B"]), "loss C": str(loss["C"]),
            "loss": str(sum(loss.values())),
            "sliver mantissa": f"{float(sliver.group(1)):.2f}", "sliver exponent": sliver.group(2),
            "merged wrong": str(len(merged_wrong)), "toys": str(len(rows))}


EC_J0 = ROOT / "benchmark" / "ec_s4" / "v4" / "out" / "j0" / "j0_results.json"


def ec_j0() -> dict:
    """J0 (a Julia gate on every recorded yes of the Julia source reader: a precondition, not a proof), counted in
    CASES (a case is a set and a key id) by benchmark/ec_s4/v4/j0_cases.py from the committed records only: J0
    applied retroactively (out/j0/j0_results.json; round 2's original run all 'not materialisable', its cases were
    generated in memory and not stored) and round 2, stored (out/r2_stored/run/j0/gated.json: J0 on every yes of the
    regenerated, stored cases). A row (a case in one reader stack) appears only as "... rows", for brackets. No entry
    under benchmark/prereg/ is read here."""
    J = _load_module(ROOT / "benchmark" / "ec_s4" / "v4" / "j0_cases.py", "pn_j0_cases")
    d = json.loads(EC_J0.read_text(encoding="utf-8"))
    s = d["summary"]
    assert {r["julia_version"] for r in d["rows"]} == {"1.10.14"}
    assert {r["staticarrays_version"] for r in d["rows"]} == {"1.9.26"}
    c, r2 = J.retro(EC_J0), J.r2_stored()
    assert r2 is not None, "round 2, stored is not on record (benchmark/ec_s4/v4/out/r2_stored/)"
    # the rows agree with the run's own summary
    assert (c["yes"][1], c["kept"][1], c["refused"][1], c["r2"][1]) == (
        s["rows_yes"], s["kept"], s["refused"], s["reasons"]["not materialisable"])
    assert c["yes"][0] == s["keys_yes"] and c["cited"][1] == s["cited_false_yes"]
    assert c["false"][1] == sum(v["before"] for v in s["false_yes"].values())
    out = {}
    for k, v in c.items():
        if isinstance(v, tuple):
            out[k], out[f"{k} rows"] = str(v[0]), str(v[1])
        elif isinstance(v, int):
            out[k] = str(v)
    out["moved"] = "; ".join(f"{st} {b}$\\to${a}" for st, b, a in c["moved"])
    out["moved sets"] = str(len(c["moved"]))
    for k, v in r2.items():
        if isinstance(v, tuple):
            out[f"r2s {k}"], out[f"r2s {k} rows"] = str(v[0]), str(v[1])
        else:
            out[f"r2s {k}"] = str(v)
    # over-refusals (a yes J0 refuses although Julia says EC) and untested yeses (J0 ran no Julia), per population
    f = J.refusals()
    pops = ("retroactive", "cited", "r2 stored")
    assert set(f) >= set(pops)
    over = collections.Counter()
    for p in pops:
        for why, n in f[p]["over"].items():
            over[why] += n[0]
    assert sum(over.values()) == f["over cases"]            # no case is an over-refusal in two populations
    assert set(over) <= {"no exact value"}, over               # the paper names this reason alone
    out["over refusals"], out["over refusals rows"] = str(f["over cases"]), str(f["over rows"])
    out["over no exact"] = str(over["no exact value"])
    out["over retro"] = str(sum(n[0] for n in f["retroactive"]["over"].values()))
    out["over r2s"] = str(sum(n[0] for n in f["r2 stored"]["over"].values()))
    assert out["over no exact"] == out["cited ec refused"]
    u = f["retroactive"]["untested"]
    out["untested"] = str(sum(n[0] for n in u.values()))
    out["untested rows"] = str(sum(n[1] for n in u.values()))
    assert (u["bytes not on record"][0], u["no point builder"][0]) == (c["r2"][0], c["reason no points"][0])
    r2u = f["r2 stored"]["untested"]
    assert sum(n[0] for n in r2u.values()) == r2["untested"][0]
    # the yeses J0 keeps although its own Float64 run is not EC, re-read from its Float64 and BigFloat values
    k = J.kept_not_ec()
    by = k["by kind"]
    # The paper says "Both of them, the blind toys B27 and B37": every kept-not-EC case is one of those two rounding
    # toys. A kind 'not EC in BigFloat' would be a false yes; 'outside the hypothesis' (Float64 not EC only where a
    # VERIFIED-UNDER's hypothesis excludes) has no case since amendment 20261213T102727Z and no sentence in the paper.
    assert set(by) == {"rounding"}, by
    assert by["rounding"] == c["kept not ec"] and c["kept not ec"][0] == 2, (by, c["kept not ec"])
    assert k["names"]["rounding"] == ["blind1 B27", "blind1 B37"]
    big = max(k["max bigfloat"], k["max exact"])
    out["kept not ec bigfloat exp"] = str(math.floor(math.log10(big)) + 1)
    out["kept not ec bigfloat not ec"] = str(by.get("not EC in BigFloat", (0, 0))[0])
    out["kept not ec float64"] = f"{k['max float64 rounding']:.1f}"
    out["kept not ec ratio"] = f"{k['max float64 rounding'] / k['tolerance']:.1e}"
    assert k["tolerance"] == 1e-10
    out["ec tolerance exp"] = str(round(math.log10(k["tolerance"])))
    # the truth of the kept yeses outside round 2, from committed records only (j0_cases.kept_truth): scored by a
    # toy's Julia record, recorded but not scored (rounding only: exact, failing in Float64 only), or no Julia record
    t = J.kept_truth()
    assert t["kept"] == c["rest kept"][0]
    assert t["julia wrong"] == 0 and c["false after"] == 0       # "none of them is known false"
    assert t["unscored names"] == k["names"]["rounding"]          # the two rounding toys, B27 and B37
    assert t["julia right"] + t["julia unscored"] + t["no julia record"] == t["kept"]
    for key in ("julia right", "julia wrong", "julia unscored", "no julia record", "c3", "c3 correct",
                "c3 not correct", "c3 not correct under", "c3 not correct ext"):
        out[f"truth {key}"] = str(t[key])
    return out


EC_J0B = ROOT / "benchmark" / "ec_s4" / "v4" / "out" / "j0b" / "j0b_results.json"
EC_J0B_R2 = ROOT / "benchmark" / "ec_s4" / "v4" / "out" / "r2_stored" / "j0b" / "j0b_r2.json"


def ec_j0b() -> dict:
    """J0b (J0 with point builders for euler2d, euler3d, swe1d, swe2d and advection and the normal-direction call;
    a precondition, not a proof), counted in CASES as ec_j0 counts J0, from J0b's committed results only: on the sets
    J0 covers (out/j0b/j0b_results.json, the same rows as out/j0/j0_results.json) and on round 2, stored
    (out/r2_stored/j0b/j0b_r2.json). J0's own figures stay in ec_j0 (J0 alone); every J0 outcome J0b's files restate
    is checked here against J0's records. No entry under benchmark/prereg/ is read here."""
    J = _load_module(ROOT / "benchmark" / "ec_s4" / "v4" / "j0_cases.py", "pn_j0b_cases")
    yes_v = ("VERIFIED", "VERIFIED-UNDER")
    d = json.loads(EC_J0B.read_text(encoding="utf-8"))
    j0 = {(r["set"], r["id"], r["stack"], r["group"]): r
          for r in json.loads(EC_J0.read_text(encoding="utf-8"))["rows"]}
    rows = d["rows"]
    assert len(rows) == len(j0) and all((r["set"], r["id"], r["stack"], r["group"]) in j0 for r in rows)
    # J0's population of ec_j0 ("rest"): every recorded yes (groups yes and blind1) outside round 2's first run
    yes = [r for r in rows if r["group"] in ("yes", "blind1") and r["verdict"] in yes_v]
    rest = [r for r in yes if not r["set"].startswith("r2")]
    old = lambda r: j0[(r["set"], r["id"], r["stack"], r["group"])]
    kept = lambda r: r["j0b"]["verdict"] in yes_v
    cases = lambda rs: {(r["set"], r["id"]) for r in rs}
    c = J.retro(EC_J0)
    assert (len(cases(rest)), len(rest)) == c["rest"]
    assert (len(cases([r for r in rest if old(r)["j0_verdict"] in yes_v])),
            len([r for r in rest if old(r)["j0_verdict"] in yes_v])) == c["rest kept"]
    # a case is kept or refused as a whole, as under J0
    by_case = collections.defaultdict(set)
    for r in rest:
        by_case[(r["set"], r["id"])].add(kept(r))
    assert all(len(v) == 1 for v in by_case.values())
    rest_kept = [r for r in rest if kept(r)]
    changed = [r for r in rest if kept(r) != (old(r)["j0_verdict"] in yes_v)]
    # every changed row: J0 'no points' -> kept, on frozen-toys; no row J0 kept is refused by J0b
    assert changed and all(old(r)["j0_reason"] == "J0: no points" and kept(r) for r in changed)
    assert {r["set"] for r in changed} == {"frozen-toys"}
    # every other row keeps J0's verdict and reason
    assert all(r["j0b"]["verdict"] == old(r)["j0_verdict"] and r["j0b"]["reason"] == old(r)["j0_reason"]
               for r in rest if r not in changed)
    # the differential refusals are J0's, case for case
    diff = lambda rs, f: cases([r for r in rs if f(r) == "J0: differential"])
    assert diff(rest, lambda r: r["j0b"]["reason"]) == diff(rest, lambda r: old(r)["j0_reason"])
    assert len(diff(rest, lambda r: r["j0b"]["reason"])) == c["reason differential"][0]
    nopoints = [r for r in rest if r["j0b"]["reason"] == "J0: no points"]
    false_kept = [r for r in rest_kept if old(r)["false_yes_before"] or old(r)["false_yes_after"]]
    per_set = {s: (sum(k[0] == s for k in cases(rest)), sum(k[0] == s for k in cases(rest_kept)))
               for s in sorted({r["set"] for r in rest})}
    assert all(b == c["per set"][s][0] for s, (b, _) in per_set.items())
    moved = [(s, b, a) for s, (b, a) in per_set.items() if a != c["per set"][s][1]]
    assert [s for s, *_ in moved] == ["frozen-toys"]
    # untested among the retroactive yeses under J0b: round 2's first run only (bytes not on record)
    r2first = [r for r in yes if r["set"].startswith("r2")]
    assert all(r["j0b"]["reason"] == "J0: not materialisable" for r in r2first)
    assert (len(cases(r2first)), len(r2first)) == c["r2"]
    # The RECORD (20261212T140022Z) counts kept rows over every yes row of the results file, every group: besides
    # J0's population above ("rest") that adds round 2's first run (kept by neither) and the rows of the toys faults
    # 8 to 12 cite (groups cited_false:*), of which J0 and J0b keep the same rows. The paper prints its own
    # population's rows, says how many cited rows the RECORD adds, and that the cases agree.
    rec_rows = [r for r in rows if r["verdict"] in yes_v]
    rec = {"j0b": [r for r in rec_rows if kept(r)], "j0": [r for r in rec_rows if old(r)["j0_verdict"] in yes_v]}
    rest_j0 = [r for r in rest if old(r)["j0_verdict"] in yes_v]
    cited_kept = {"j0b": [r for r in rec_rows if r["group"].startswith("cited_false") and kept(r)],
                  "j0": [r for r in rec_rows if r["group"].startswith("cited_false") and old(r)["j0_verdict"] in yes_v]}
    assert not any(kept(r) or old(r)["j0_verdict"] in yes_v for r in rec_rows if r["set"].startswith("r2"))
    assert len(rest_kept) + len(cited_kept["j0b"]) == len(rec["j0b"])
    assert len(rest_j0) + len(cited_kept["j0"]) == len(rec["j0"])
    assert cases(rest_kept) == cases(rec["j0b"]) and cases(rest_j0) == cases(rec["j0"])
    assert cited_kept["j0b"] == cited_kept["j0"] and len(cited_kept["j0"]) == c["cited kept"][1]
    assert sorted(f"{r['set']} {r['id']} ({r['stack']})" for r in cited_kept["j0"]) == c["cited kept names"]
    assert len(moved) == 1
    out = {"kept": str(len(cases(rest_kept))), "kept rows": str(len(rest_kept)),
           "changed": str(len(cases(changed))), "changed rows": str(len(changed)),
           "no points": str(len(cases(nopoints))), "false kept": str(len(cases(false_kept))),
           "moved": "; ".join(f"{s} {b}$\\to${a}" for s, b, a in moved),
           "moved counts": f"{moved[0][1]}$\\to${moved[0][2]}",
           "record kept rows": str(len(rec["j0b"])), "record j0 kept rows": str(len(rec["j0"])),
           "record cited rows": str(len(cited_kept["j0b"])),
           "untested": str(len(cases(r2first) | cases(nopoints))),
           "untested rows": str(len(r2first) + len(nopoints))}
    # round 2, stored: every yes of the three stacks
    g = json.loads(EC_J0B_R2.read_text(encoding="utf-8"))["rows"]
    r2 = J.r2_stored()
    assert all(r["verdict_run"] in yes_v and r["verdict_now"] == r["verdict_run"] for r in g)
    assert (len(cases(g)), len(g)) == r2["yes"]
    j0_kept = [r for r in g if r["j0"] == "kept"]
    assert (len(cases(j0_kept)), len(j0_kept)) == r2["kept"]           # J0's outcome as J0's own record has it
    r2_kept = [r for r in g if r["j0b"] == "kept"]
    r2_ref = [r for r in g if r["j0b"] != "kept"]
    # one outcome and one call form per case over its three stacks
    by_case = collections.defaultdict(set)
    for r in g:
        by_case[(r["set"], r["id"])].add((r["j0b"], r["form"]))
    assert all(len(v) == 1 for v in by_case.values())
    ec = [r for r in g if r["truth"] == "EC"]
    fixed = [r for r in g if r["j0"] == "J0: threw MethodError" and r["j0b"] == "kept"]
    assert {r["system"] for r in fixed} == {"burgers"} and {r["form"] for r in fixed} == {"normal"}
    assert len(cases(fixed)) == r2["normal direction"]
    normal = [r for r in g if r["form"] == "normal"]
    out.update({
        "r2s yes": str(len(cases(g))), "r2s yes rows": str(len(g)),
        "r2s kept": str(len(cases(r2_kept))), "r2s kept rows": str(len(r2_kept)),
        "r2s refused": str(len(cases(r2_ref))),
        # untested: a refusal on which J0b ran no Julia (no point builder, bytes not on record)
        "r2s untested": str(len(cases([r for r in r2_ref if r["j0b"] in ("J0: no points", "J0: not materialisable")]))),
        "r2s ec": str(len(cases(ec))),
        "r2s fixed": str(len(cases(fixed))), "r2s fixed rows": str(len(fixed)),
        "r2s normal form": str(len(cases(normal)))})
    return out


CROSSFAMILY = ROOT / "benchmark" / "crossfamily"


def crossfamily_p2() -> dict:
    """The cross-family reader of the second paper (benchmark/crossfamily), from its committed STEP 5 report
    (out/REPORT_STEP5.md) and the team's C2 verdict files (c2/): the four pinned headline rows (set 4 against its
    readers r1 and r2, set 3 against its re-reads r1 and r2): same outcome, of how many, and how many of the same
    outcomes are both readers stating none (the 3x3 table's corner); the "lower" rule per set (STEP 0: lower only
    where the Wilson intervals do not overlap): the sets on which every flag says they overlap; and C2: the two
    blind verdict files compared id by id (agreement before reconciliation, overall, on (c) and on (c')), and the
    final tallies of the reconciliation file, which must equal the lead (research)'s blind tallies. No entry under
    benchmark/prereg/ is read here."""
    report = (CROSSFAMILY / "out" / "REPORT_STEP5.md").read_text(encoding="utf-8")
    primary = report.split("## STEP 5 comparison rows, primary typing", 1)[1].split("## STEP 5 comparison rows, "
                                                                                    "secondary typing", 1)[0]
    out = {}
    for key, head in (("s4r1", "set 4 vs set 4 r1 (primary)"), ("s4r2", "set 4 vs set 4 r2 (second reader)"),
                      ("s3r1", "set 3 vs set 3 re-read r1"), ("s3r2", "set 3 vs set 3 re-read r2")):
        block = primary.split(f"### {head}, typing primary", 1)[1].split("\n### ", 1)[0]
        assert "pinned: true. Label: brief pinned to the primary's (same prompt sha256)" in block, head
        m = re.search(r"^- \(a\) same outcome (\d+)/(\d+) \(Wilson 95% ([\d.]+)-([\d.]+)\)", block, re.M)
        none = re.search(r"^\| none \| (\d+) \| (\d+) \| (\d+) \|$", block, re.M)
        kinds = re.search(r"^- \(b\) same set of kinds where both state: (\d+)/(\d+);", block, re.M)
        assert m and none and kinds, head
        out[f"{key} same"], out[f"{key} n"], out[f"{key} none"] = m.group(1), m.group(2), none.group(3)
        out[f"{key} b n"] = kinds.group(2)                     # (b): how many sentences both readers state
    flags = re.findall(r"^- set (\d), ids where .*?\n((?:  - cross-family .*\n)+)", primary.split(
        "### (a) on the within-family pair's ids, primary typing", 1)[1], re.M)
    sets = sorted({s for s, _ in flags})
    overlap = [s for s in sets if all(l.endswith("overlap the within-family one: True")
                                      for s2, b in flags if s2 == s for l in b.strip().splitlines())]
    out["sets"], out["sets not distinguishable"] = str(len(sets)), str(len(overlap))

    def verdicts(path):
        tables, cur = [], None
        for line in (CROSSFAMILY / "c2" / path).read_text(encoding="utf-8").splitlines():
            if re.match(r"^\| (set|id) \| ", line):
                cur = {}
                tables.append(cur)
            elif cur is not None and line.startswith("| ") and not line.startswith("|---"):
                cells = [c.strip() for c in line.strip("|").split(" | ")]
                ident = next(c for c in cells[:2] if re.match(r"^[a-z0-9_]+:\d\d$", c))
                cur[ident] = re.match(r"\W*(\w+)", cells[2]).group(1).upper()     # "**wrong**", "correct, ..."
            elif not line.startswith("|"):
                cur = None
        assert len(tables) == 2, path
        return tables
    (rc, rcp), (tc, tcp) = verdicts("c2_verdicts_lead_research.md"), verdicts("c2_verdicts_lead_technical.md")
    assert set(rc) == set(tc) and set(rcp) == set(tcp) and not set(rc) & set(rcp)
    agree_c, agree_cp = sum(rc[i] == tc[i] for i in rc), sum(rcp[i] == tcp[i] for i in rcp)
    out.update({"c": str(len(rc)), "c agree": str(agree_c), "c' n": str(len(rcp)), "c' agree": str(agree_cp),
                "agree": str(agree_c + agree_cp), "of": str(len(rc) + len(rcp))})
    rec = (CROSSFAMILY / "c2" / "c2_reconciliation.md").read_text(encoding="utf-8")
    fin = re.search(r"^- Final: \(c\) CORRECT (\d+), WRONG (\d+)\. \(c'\) CORRECT (\d+) \([^)]*\), WRONG (\d+) ", rec, re.M)
    assert fin, "no final line in c2_reconciliation.md"
    c_ok, c_bad, cp_ok, cp_bad = fin.groups()
    assert (int(c_ok), int(c_bad)) == (sum(v == "CORRECT" for v in rc.values()), sum(v == "WRONG" for v in rc.values()))
    assert (int(cp_ok), int(cp_bad)) == (sum(v == "CORRECT" for v in rcp.values()),
                                         sum(v == "WRONG" for v in rcp.values()))
    out.update({"final c correct": c_ok, "final c wrong": c_bad, "final c' correct": cp_ok, "final c' wrong": cp_bad})
    return out


LW_TV_TEX = HERE / "lw_tv_figure.tex"


def lw_tv() -> dict:
    """The Lax-Wendroff TV increase drawn in lw_tv_figure.tex: the checker's own witness (limiters.tv_increase on
    schemes/limiters/broken-advection-lw-flux-form-tvd.json), and the jumps |u_{i+1} - u_i| on the periodic grid
    before and after the step, summed in Fractions (their sums are the witness's TV values)."""
    w = limiters.tv_increase(load(S / "limiters" / "broken-advection-lw-flux-form-tvd.json"))["witness"]
    u, v = ([Fraction(x) for x in w[k]] for k in ("periodic state u^n", "u^{n+1}"))
    jumps = lambda z: [abs(z[(i + 1) % len(z)] - z[i]) for i in range(len(z))]
    assert str(sum(jumps(u))) == w["TV(u^n)"] and str(sum(jumps(v))) == w["TV(u^{n+1})"]
    return {"nu": w["nu"], "u^n": ", ".join(map(str, u)), "u^{n+1}": ", ".join(map(str, v)),
            "jumps before": ", ".join(map(str, jumps(u))), "jumps after": ", ".join(map(str, jumps(v))),
            "TV before": w["TV(u^n)"], "TV after": w["TV(u^{n+1})"]}


def _lw_tv_tex(t: dict | None = None) -> str:
    """Two TikZ panels: the cell values before and after one Lax-Wendroff step (paired bars), and the total
    variation as two stacked bars of the interface jumps. Every value is printed from lw_tv()."""
    t = t or lw_tv()
    u, v, ju, jv = ([Fraction(x) for x in t[k].split(", ")] for k in ("u^n", "u^{n+1}", "jumps before", "jumps after"))
    frac = lambda q: f"${'-' if q < 0 else ''}\\tfrac{{{abs(q.numerator)}}}{{{q.denominator}}}$" \
        if q.denominator != 1 else f"${q}$"
    H, B = 2.6, 0.32                               # cm per unit of u; bar width (cm)
    out = ["% generated from the checker's witness by `paper_numbers.py --write-table`; do not edit",
           "\\begin{tikzpicture}[x=1cm,y=1cm,font=\\footnotesize]",
           f"\\draw[black!40] (0.2,0) -- ({len(u) + 0.8},0);",
           f"\\node[anchor=south] at ({(len(u) + 1) / 2},{H * 1.12:.3f}) {{\\small cell values, $\\nu = {t['nu']}$}};"]
    for i, (a, b) in enumerate(zip(u, v), start=1):
        out.append(f"\\fill[black!30] ({i - B:.3f},0) rectangle ({i:.3f},{H * float(a):.3f});")
        out.append(f"\\fill[black!75] ({i:.3f},0) rectangle ({i + B:.3f},{H * float(b):.3f});")
        if b:
            out.append(f"\\node[anchor={'north' if b < 0 else 'south'},font=\\scriptsize] at ({i + B / 2:.3f},"
                       f"{H * float(b):.3f}) {{{frac(b)}}};")
        out.append(f"\\node[anchor=north,black!60] at ({i},{-0.75}) {{$i={i}$}};")
    out += [f"\\fill[black!30] (0.4,{H * 1.02:.3f}) rectangle (0.65,{H * 1.08:.3f}); "
            f"\\node[anchor=west] at (0.65,{H * 1.05:.3f}) {{$u^n$}};",
            f"\\fill[black!75] (1.5,{H * 1.02:.3f}) rectangle (1.75,{H * 1.08:.3f}); "
            f"\\node[anchor=west] at (1.75,{H * 1.05:.3f}) {{$u^{{n+1}}$}};"]
    x0, G = len(u) + 2.3, 1.2                      # the TV panel: origin, cm per unit of TV
    out.append(f"\\begin{{scope}}[shift={{({x0},0)}}]")
    out.append(f"\\draw[black!40] (-0.3,0) -- (3.3,0);")
    out.append(f"\\node[anchor=south] at (1.5,{H * 1.12:.3f}) {{\\small total variation $\\sum_i |u_{{i+1}} - u_i|$}};")
    for x, js, total, shade in ((0.6, ju, t["TV before"], 30), (2.2, jv, t["TV after"], 75)):
        y = Fraction(0)
        for j in js:
            if j:
                out.append(f"\\filldraw[draw=white,fill=black!{shade}] ({x - 0.35:.3f},{G * float(y):.3f}) rectangle "
                           f"({x + 0.35:.3f},{G * float(y + j):.3f});")
                y += j
        out.append(f"\\node[anchor=south] at ({x},{G * float(y):.3f}) {{{frac(Fraction(total))}}};")
    out.append(f"\\draw[dashed,black!50] (0.1,{G * float(Fraction(t['TV before'])):.3f}) -- "
               f"(2.7,{G * float(Fraction(t['TV before'])):.3f});")
    out += ["\\node[anchor=north] at (0.6,-0.75) {before};", "\\node[anchor=north] at (2.2,-0.75) {after};",
            "\\end{scope}", "\\end{tikzpicture}"]
    return "\n".join(out) + "\n"


# The TWIN of the measured run. Definition: with K the Lean key that the measured run's store records
# (MAIN_MEASURED_STORE["key"]: the git tree id of every key path, the toolchain, the Mathlib rev), the twin is the
# commit T on HEAD's first-parent history where K begins: lean_key(T) == K and T's first parent, if it has one, has
# another key. It is measure_lean.commit_with_key(K, "HEAD"). The measured run is made on a work branch, and the
# merge gate rebases the branch, which may give T a new id but keeps its trees. Since 2026-12-11 the paper prints no
# twin (numbers.tex had it as lean.main.twin, an id that moved with every rebase): lean_current runs this as a
# check only, beside the check the paper states (main_store_is_this_run). The measured commit itself
# (lean.main.measured.commit) stays the run's own commit. Whether it is on the history is git's to say, not ours:
# the gate's rebase gives the branch's commits new ids only if main moved past the branch's base; if the branch was
# already on main's tip the rebase is a no-op and the measured commit is on main (2026-12-17: the CI run of the gate for the exact square root).
# So no number depends on it (numbers.tex reads the same either way). Ids rewritten: the measured commit is off
# HEAD's history (tests/test_paper_numbers.py, OFF_HISTORY) and the twin is the rebased commit where the key begins.
# Ids kept: the measured commit is an ancestor of HEAD with the store's key, so the twin is it or an ancestor of it
# (the key began earlier); this checks that too.
def on_history(commit: str, head: str = "HEAD") -> bool:
    """`commit` is an ancestor of (or is) `head` (git merge-base --is-ancestor). False for an id git does not have,
    so a caller that requires `on_history(c) or c in <its listed exceptions>` fails closed on a made-up id."""
    return _git_ok("merge-base", "--is-ancestor", commit, head)


def measured_twin(ml=None) -> str:
    """The twin (definition above), checked: it exists, is an ancestor of HEAD, has the store's key, and its first
    parent (if any) has another; where the measured commit is itself on HEAD's history (a rebase that kept its id),
    the measured commit has the store's key and the twin is it or an ancestor of it. Raises, naming what is missing,
    where the history is shallow or absent, or where no commit of HEAD's first-parent history has the key; it never
    returns an unchecked id."""
    ml = ml or _measure_lean()
    key = ml.load_store(MAIN_MEASURED_STORE)["key"]
    if not _git_ok("rev-parse", "--git-dir"):
        raise RuntimeError("the twin of the measured Lean run needs the git history: this is no git checkout")
    if _git_out("rev-parse", "--is-shallow-repository") != "false":
        raise RuntimeError("the twin of the measured Lean run needs the full history: this clone is shallow "
                           "(CI checks out with fetch-depth: 0)")
    twin = ml.commit_with_key(key, "HEAD")
    if twin is None:
        raise RuntimeError(f"no commit on HEAD's first-parent history has the Lean key of {MAIN_MEASURED_STORE.name} "
                           f"(key digest {ml.key_digest(key)}): the key paths changed since that run without a new store")
    assert on_history(twin), twin
    assert ml.lean_key(twin) == key, twin
    parent = _git_out("rev-list", "--max-count=1", "--skip=1", "--first-parent", twin)
    if parent:
        try:
            before = ml.lean_key(parent, tuple(key["trees"]))
        except subprocess.CalledProcessError:       # a key path not there yet: another key
            before = None
        assert before != key, f"the key does not begin at {twin[:7]}: its parent {parent[:7]} has it too"
    measured = ml.load_store(MAIN_MEASURED_STORE)["file_commit"]
    if on_history(measured):
        if ml.lean_key(measured, tuple(key["trees"])) != key:
            raise RuntimeError(f"the measured commit {measured[:7]} is on HEAD's history but has not the Lean key "
                               f"{MAIN_MEASURED_STORE.name} records")
        if not on_history(twin, measured):
            raise RuntimeError(f"the twin {twin[:7]} is not the measured commit {measured[:7]} or an ancestor of it")
    return twin


def main_store_is_this_run(ml=None) -> None:
    """What Appendix A says of the run of the fourth row of the table of Lean runs (its store MAIN_MEASURED_STORE):
    its records are carried to main, not re-run, on identical theorem texts. Checked from the two store files and
    HEAD, it raises naming what fails:
    (a) MAIN_STORE's Lean key is HEAD's (the main store is current: the theorem files HEAD writes are those whose
        text hashes MAIN_STORE's specs list, as `measure_lean.py carry` computed them);
    (b) MAIN_STORE records MAIN_MEASURED_STORE's run as the one it was measured at (`carried`: measured_store,
        measured_commit; the same `measured` date and host) and no theorem re-run;
    (c) every theorem a spec of MAIN_STORE uses is in MAIN_MEASURED_STORE under the same text hash (measure_lean.sha
        of the whole theorem file, the key of `theorems`) and name, with the record unchanged (status included).
    The run's own key need not be HEAD's: the key covers whole code trees, so a checker change moves it while no
    theorem text changes."""
    ml = ml or _measure_lean()
    store, run = ml.load_store(MAIN_STORE), ml.load_store(MAIN_MEASURED_STORE)
    if ml.lean_key("HEAD", tuple(store["key"]["trees"])) != store["key"]:
        raise RuntimeError(f"the Lean key of {MAIN_STORE.name} is not HEAD's: the key paths changed since the carry "
                           "(carry the store again and repoint MAIN_STORE)")
    if MAIN_STORE != MAIN_MEASURED_STORE:
        c = store.get("carried")
        if c is None:
            raise RuntimeError(f"{MAIN_STORE.name} is neither {MAIN_MEASURED_STORE.name} nor carried from a run")
        if (c["measured_store"], c["measured_commit"]) != (MAIN_MEASURED_STORE.name, run["file_commit"]) \
                or (store["measured"], store["host"]) != (run["measured"], run["host"]):
            raise RuntimeError(f"{MAIN_STORE.name} records the run of {c['measured_store']} at "
                               f"{c['measured_commit'][:7]} ({store['measured']}), not {MAIN_MEASURED_STORE.name}")
        if c["theorems_rerun"] != 0:
            raise RuntimeError(f"{MAIN_STORE.name}: {c['theorems_rerun']} theorems re-run since {MAIN_MEASURED_STORE.name}")
    bad = []
    for uid, spec in store["specs"].items():
        for name, h in spec["theorems"]:
            t = run["theorems"].get(h)
            if t is None:
                bad.append(f"{uid}: {name} ({h}) is not in {MAIN_MEASURED_STORE.name} under that text hash")
            elif t["name"] != name or store["theorems"].get(h) != t:
                bad.append(f"{uid}: {name} ({h}) is {store['theorems'].get(h, {}).get('status')} in {MAIN_STORE.name}, "
                           f"{t['status']} ({t['name']}) in {MAIN_MEASURED_STORE.name}: its record changed")
    if bad:
        raise RuntimeError(f"{MAIN_STORE.name} does not hold the theorems of {MAIN_MEASURED_STORE.name} unchanged "
                           f"({len(bad)}):\n  " + "\n  ".join(bad[:20]))


def lean_current() -> dict:
    """The current Lean store on main (MAIN_STORE, the store whose Lean key is HEAD's; keys "main: ..."; measured
    there, or carried from a measured run with identical theorem texts: "main: measured commit" names that run;
    a carried store named after its key has no "main: commit" and no "main: file commit"),
    beside the paper's pinned run (b2cafbe) and the run that first accepted the pin's two failures (FIXED_STORE,
    "fixed: ..."): distinct theorems by status, the failures named by kind (Lean's message: the heartbeat cap,
    or a tactic error), and the registry's meaning theorems by status."""
    ml = _measure_lean()
    out = {}
    for name, path in (("b2cafbe", PAPER_STORE), ("main", MAIN_STORE), ("fixed", FIXED_STORE)):
        store = ml.load_store(path)
        used = {h for s in store["specs"].values() for _, h in s["theorems"]}
        th = [store["theorems"][h] for h in used]
        if path.name == ml.carried_path(store["key"]).name:
            # carried and named after its key: the commit it records is the HEAD it was carried at, on a branch
            # that a merge rebases, so it is no commit of the history and is not given (see the note at MAIN_STORE)
            out[f"{name}: store"] = path.name
            out[f"{name}: key digest"] = ml.key_digest(store["key"])
        else:
            out[f"{name}: commit"] = store["commit"][:7]
            out[f"{name}: file commit"] = store["file_commit"][:7]
        out[f"{name}: measured"] = store["measured"]
        # a carried store (measure_lean.py carry) records no run of its own: its theorems, their date and host are
        # those of the run at `measured commit`; Lean was not run again at `file commit`
        carried = store.get("carried", {})
        out[f"{name}: measured commit"] = carried.get("measured_commit", store["file_commit"])[:7]
        if name == "main":
            # the run's own commit was made on a work branch and is on main only if the gate's rebase kept its id
            # (see measured_twin); "main: measured commit" is the same either way. What the paper says instead is
            # checked here (the store on main has HEAD's key and holds the run's theorems unchanged; a commit of
            # HEAD's history where the run's key begins exists, and is at or before the measured commit if that
            # commit is on the history), no id given
            main_store_is_this_run(ml)
            measured_twin(ml)
        # "carried from": the store of that measured run (the paper prints it as the run's file). For a store carried
        # more than once it is the store the chain of carries starts at, not the last link (`carried["from"]`)
        out[f"{name}: carried from"] = (carried["measured_store"][len("lean_measured_"):-len(".json")] if carried
                                        else "not carried")
        out[f"{name}: theorems re-run since the measured commit"] = str(carried["theorems_rerun"]) if carried else "all"
        out[f"{name}: machine"] = store["host"]["machine"]
        out[f"{name}: specs"] = str(len(store["specs"]))
        out[f"{name}: theorems"] = str(len(th))
        out[f"{name}: accepted"] = str(sum(t["status"] == "accepted" for t in th))
        bad = [t for t in th if t["status"] != "accepted"]
        cap = [t for t in bad if _lean_failure(t) == "heartbeat cap"]
        tac = [t for t in bad if _lean_failure(t) == "tactic failure"]
        out[f"{name}: heartbeat cap"] = str(len(cap))
        out[f"{name}: tactic failure"] = str(len(tac))
        out[f"{name}: found false"] = str(len(bad) - len(cap) - len(tac))
        out[f"{name}: timeout status"] = str(sum(t["status"] == "timeout" for t in th))
        # pass 9: what the run did (first attempts that reached the run's limit), beside the last attempts' statuses
        out[f"{name}: timeouts at the limit (first attempt)"] = str(
            sum(_lean_timed_out(t, store["limits"]["per_theorem_s"]) for t in th))
        if name == "fixed":
            # pass 9: this store against the pin's specs: the specs the pin does not have, and the theorems that
            # only they state
            pin = ml.load_store(PAPER_STORE)["specs"]
            assert set(pin) <= set(store["specs"])
            over = {h for u, s in store["specs"].items() if u in pin for _, h in s["theorems"]}
            more = sorted(u for u in store["specs"] if u not in pin)
            out["fixed: theorems over the pin's specs"] = str(len(over))
            out["fixed: accepted over the pin's specs"] = str(sum(store["theorems"][h]["status"] == "accepted" for h in over))
            out["fixed: specs the pin does not have"] = str(len(more))
            out["fixed: theorems of no spec of the pin"] = str(len(used - over))
            out["fixed: directories of the specs the pin does not have"] = ", ".join(sorted({u.rsplit("/", 1)[0] for u in more}))
        out[f"{name}: not accepted"] = ", ".join(sorted(t["name"] for t in bad)) or "none"
        reg = store.get("registry")
        if reg:
            r = reg["theorems"].values()
            out[f"{name}: registry meanings accepted"] = f"{sum(t['status'] == 'accepted' for t in r)}/{len(r)}"
        # the reconstruction order claims (physverify/reconstruction_lean.py), measured since the main store of
        # this file: coefficient identities, labelled "coefficient identities Lean-checked", not "proven (Lean)"
        rec = [s for s in store["specs"].values() if s["kind"] == "reconstruction"]
        if rec:
            hs = {h for s in rec for _, h in s["theorems"]}
            claims = [c for s in rec for c in s["claims"] if c["claim"] == "reconstruction_order_p"]
            decided = [c for c in claims if c["verdict"] in ("VERIFIED", "REFUTED")]
            out[f"{name}: reconstruction specs"] = str(len(rec))
            out[f"{name}: reconstruction theorems"] = str(len(hs))
            out[f"{name}: reconstruction accepted"] = str(sum(store["theorems"][h]["status"] == "accepted" for h in hs))
            out[f"{name}: reconstruction order claims decided"] = str(len(decided))
            out[f"{name}: reconstruction order claims labelled"] = str(
                sum(c.get("guarantee") == "coefficient identities Lean-checked" for c in decided))
    out["main: entropy verdicts kept exact by flux_lipschitz"] = _entropy_kept_exact(ml.load_store(MAIN_STORE))
    out.update(_lean_v4pin(ml))
    return out


def _entropy_kept_exact(store: dict) -> str:
    """The VERIFIED `selects_entropy_solution` verdicts of a Lean store whose Crandall-Majda row (monotonicity,
    requiring conservation, consistency and, since 2026-12-17, flux_lipschitz) has a Lean label on every check
    but flux_lipschitz, which has no Lean theorem. Only that requirement keeps these verdicts at "exact"."""
    from physverify.schemes import claims as C, lean_cert as L
    claim = "selects_entropy_solution"
    need = C.rests_on(claim, ["monotonicity"])
    assert "flux_lipschitz" in need, need
    n = 0
    for unit in store["specs"].values():
        by = {r["check"]: r for r in unit.get("checks", [])}
        lean = lambda c: L.check_guarantee(by.get(c, {}), claim).startswith("proven (Lean")
        if lean("flux_lipschitz") or not all(lean(c) for c in need if c != "flux_lipschitz"):
            continue
        n += sum(v["claim"] == claim and v["verdict"] == "VERIFIED" and not v["guarantee"].startswith("proven (Lean")
                 for v in unit["claims"])
    return str(n)


V4_PIN = ROOT / "benchmark" / "later_readings" / "V4_PIN.md"


def _lean_v4pin(ml) -> dict:
    """The Lean run the fourth set's pin rests on (keys "v4pin: ..."): V4_PIN.md names a carried store
    (`lean_store`); its `carried` field names the measured run it copies (lean_measured_41167ab.json). The row of
    that run is printed from the measured store; the pin's store, its key digest and checker commit from V4_PIN.md,
    and how many Lean theorems the scored run answered from the store from RESULTS_v4.md (each reader)."""
    pin = json.loads(re.search(r"```json\n(.*?)\n```", V4_PIN.read_text(), re.S).group(1))
    carried_store = ml.load_store(ROOT / pin["lean_store"])
    assert ml.key_digest(carried_store["key"]) == pin["lean_store_key"]
    c = carried_store["carried"]
    store = ml.load_store(HERE / c["measured_store"])
    assert store["commit"] == store["file_commit"] == c["measured_commit"]      # measured there, not carried
    assert "carried" not in store
    used = {h for s in store["specs"].values() for _, h in s["theorems"]}
    reg = store["registry"]["theorems"].values()
    res = (LATER / "RESULTS_v4.md").read_text()
    answered = re.findall(r"- Lean \(not run\): theorems answered from the store (\d+); not measured \(in no store, "
                          r"so no verdict is upgraded on them\): (\d+)\.", res)
    assert len(answered) == 2, answered                                            # one line per reader
    return {"v4pin: measured commit": store["commit"][:7], "v4pin: measured": store["measured"],
            "v4pin: machine": store["host"]["machine"], "v4pin: specs": str(len(store["specs"])),
            "v4pin: theorems": str(len(used)),
            "v4pin: accepted": str(sum(store["theorems"][h]["status"] == "accepted" for h in used)),
            "v4pin: registry meanings accepted": f"{sum(t['status'] == 'accepted' for t in reg)}/{len(reg)}",
            "v4pin: store": Path(pin["lean_store"]).name, "v4pin: key digest": pin["lean_store_key"],
            "v4pin: theorems carried": str(c["theorems_carried"]), "v4pin: theorems re-run": str(c["theorems_rerun"]),
            "v4pin: checker commit": pin["checker_commit"][:7],
            "v4pin: answered from the store": "/".join(a for a, _ in answered),
            "v4pin: not measured": "/".join(n for _, n in answered)}


def product_rule() -> dict:
    """The telescoping trap in its scalar form: centred quasi-linear Burgers, u_i - (lam/2) u_i (u_{i+1} - u_{i-1})."""
    spec = {"name": "centred quasi-linear Burgers", "pde": {"flux": "u^2/2"},
            "scheme": {"update": "u0 - lam/2*u0*(up1 - um1)"}}
    r = checks.conservation(spec)
    return {"status": r["status"], "recovered flux": r["witness"].get("recovered_flux", ""),
            "consistency": checks.consistency(spec)["status"]}


def blind_totals() -> dict:
    """The three blind sets taken together, from the funnel's rows (benchmark/tally.py): the clean sentences of
    outside set 1 (held-out half) and of outside set 2 and all sentences of outside set 3, the sentences stated,
    and the fields decided at the level of the sentence (for outside set 2 under the narrowing rule adopted after
    its first score, the post hoc row). The abstract and the conclusion print these sums.

    Pass 6: what the zero "decided as printed" rests on, row by row. Where a row has fields decided on a special
    case, the narrowing rule needs the quantifier of the narrowed parameter. It is on record for outside set 3
    (the reader wrote it) and for outside set 2 (marked by us afterwards); the clean sentences of the held-out
    half have no decisive verdict to carry. It is not on record for the fields decided on a special case on the
    contaminated sources of the held-out half and in the development half: there the count as printed is not
    determined, and no zero is printed for it."""
    held_clean, held_all, v2, v3, dev = _funnel_rows()
    how = [r[8]["quantifier"] for r in (held_clean, held_all, v2, v3, dev)]
    assert how == ["nothing decided", "not recorded", "marked afterwards", "recorded", "not recorded"], how
    on_record = [r for r in (v2, v3)]
    return {"held-out half, all sources: fields decided as printed": str(held_all[7]),
            "sentences": str(held_clean[2] + v2[2] + v3[2]), "stated": str(held_clean[3] + v2[3] + v3[3]),
            "fields decided at sentence level": str(held_clean[7] + v2[7] + v3[7]),
            "fields decided on a special case": str(held_clean[4] + v2[4] + v3[4]),
            "unstated": str(held_clean[2] + v2[2] + v3[2] - held_clean[3] - v2[3] - v3[3]),
            "quantifier, per row": "; ".join(how),
            "clean held-out half: readings decided on a special case": str(held_clean[8]["decided readings"]),
            "quantifier on record: fields decided on a special case": str(sum(r[4] for r in on_record)),
            "quantifier on record: of these decided as printed": str(sum(r[8]["as printed"] for r in on_record)),
            "quantifier on record: readings decided on a special case": str(sum(r[8]["decided readings"] for r in on_record)),
            "quantifier on record: of these VERIFIED": str(sum(r[8]["VERIFIED readings"] for r in on_record)),
            "outside set 2: fields decided on a special case": str(v2[4]),
            "outside set 3: fields decided on a special case": str(v3[4]),
            "not determined: fields, held-out half (contaminated sources)": str(held_all[4] - held_clean[4]),
            "not determined: fields, development half": str(dev[4]),
            "not determined: fields": str(held_all[4] - held_clean[4] + dev[4]),
            "not determined: readings decided on a special case": str(
                held_all[8]["decided readings"] - held_clean[8]["decided readings"] + dev[8]["decided readings"]),
            "held-out half, all sources: readings decided on a special case": str(held_all[8]["decided readings"]),
            "held-out half, all sources: of these REFUTED": str(held_all[8]["REFUTED readings"]),
            "development half: readings REFUTED on a special case": str(dev[8]["REFUTED readings"]),
            **{f"fields with a reading: {r[0]} ({r[1]})": str(r[8]["fields with a reading"])
               for r in (held_clean, held_all, v2, v3, dev)},
            "outside set 2: spec error fields": str(v2[8]["spec error fields"]),
            "outside set 2: fields with a reading that are neither decided nor a spec error":
                str(v2[8]["fields with a reading"] - v2[4] - v2[8]["spec error fields"])}


# ---------------------------------------------------------------- what the trust section reports of our own tests

def _test_module(name: str):
    if str(ROOT / "tests") not in sys.path:             # as under pytest: a test module may import tests/conftest.py
        sys.path.insert(0, str(ROOT / "tests"))
    return _load_module(ROOT / "tests" / f"{name}.py", f"_paper_{name}")


def mutation() -> dict:
    """The mutation (sabotage) run over the exact checkers, read from its records in benchmark/mutation/ (the last
    record of each mutant in results.jsonl, the post hoc survivor readings in survivors_posthoc.json, the
    rule-picked external edits) and the commit the generated report names. Nothing is run. The survivor readings
    were made by one automated language-model session each and not checked by a second reader (the report says so)."""
    d = ROOT / "benchmark" / "mutation"
    last = {r["id"]: r for r in map(json.loads, (d / "results.jsonl").read_text().splitlines()[1:])}
    n = lambda **kw: sum(all(r.get(k) == v for k, v in kw.items()) for r in last.values())
    post = json.loads((d / "survivors_posthoc.json").read_text())
    survivors = {i for i, r in last.items() if r["outcome"] == "SURVIVED"}
    assert set(post) == survivors, "a survivor has no reading, or a reading no survivor"
    holes = [h for h in post.values() if h["class"] == "hole"]
    by_reading = [h for h in holes if "no input found" in h["kind"]]
    ext = [json.loads(x) for x in (d / "external_results.jsonl").read_text().splitlines()]
    sample = json.loads((d / "sample.json").read_text())
    commit = re.search(r"checkout of commit\s+`([0-9a-f]{40})`", (d / "MUTATION_RESULTS.md").read_text()).group(1)
    return {"commit": commit[:7], "sites": str(sum(sum(v.values()) for v in sample["sites"].values())), "modules": str(len(sample["sites"])),
            "mutants run": str(len(last)), "KILLED": str(n(outcome="KILLED")),
            "KILLED only by pinned-result tests": str(n(outcome="KILLED", kill="pinned_only")),
            "SURVIVED": str(len(survivors)), "TIMEOUT": str(n(outcome="TIMEOUT")),
            "survivors in a statement no test executes": str(n(outcome="SURVIVED", not_executed=True)),
            "survivors read": str(len(post)),
            "read as equivalent": str(sum(h["class"] == "equivalent" for h in post.values())),
            "read as dead code": str(sum(h["class"] == "dead" for h in post.values())),
            "read as a hole": str(len(holes)),
            "holes shown by an input": str(len(holes) - len(by_reading)),
            "holes by reading only (no input found)": str(len(by_reading)),
            "holes read as a wrong verdict, shown by an input": str(sum(h["kind"] == "wrong verdict" for h in holes)),
            "holes with a test that fails on the mutant": str(sum("closed_since" in h for h in holes)),
            "holes without one": str(sum("closed_since" not in h for h in holes)),
            "external edits run": str(len(ext)), "external edits KILLED": str(sum(r["outcome"] == "KILLED" for r in ext))}


def zero_denominator_table() -> dict:
    """The size of the table test of tests/test_division_by_zero.py (its SPELLINGS and CASES; the test file is
    imported, no case is run): spellings of an identically zero denominator, the cases (an expression entry of a
    spec at an entry point; the test file calls it a field), and how many of the cases are a scheme entry asked a
    second time with the exact
    checks one by one. The rows are cases of a test, not wrong answers: how many of them were answered wrongly
    before the fix is recorded nowhere in the repository."""
    t = _test_module("test_division_by_zero")
    twice = sum(name.endswith(" / exact checks alone") for name in t.CASES)
    return {"spellings": str(len(t.SPELLINGS)), "cases": str(len(t.CASES)), "entries": str(len(t.CASES) - twice),
            "entries asked twice": str(twice),
            "spellings also put in as a factor": str(sum(naive == 1 for _, naive in t.SPELLINGS.values()))}


def iv_rounding() -> dict:
    """What tests/test_iv_rounding.py records of mpmath's interval rounding and what physverify/tools/enclosure.py
    prints as its assumption (constants and docstrings are read; no test is run here): the seeded search, the
    arguments at which the raw upper endpoint of iv.exp lies below the true value, the number of exp and log
    evaluations checked through the padded evaluator, and the one-off replay of the Mercury refutation that the
    test's docstring records (made outside the suite: not reproducible from the repository)."""
    from physverify.tools import enclosure
    t = _test_module("test_iv_rounding")
    doc, mercury = t.__doc__, t.test_mercury_replay_first_steps_meet_no_wrong_direction_endpoint.__doc__
    e, g = (int(x) for x in re.search(r"(\d+) exp and (\d+) log\s+calls", mercury).groups())
    steps, of = re.search(r"the first (\d+) of its (\d+) steps", mercury).groups()
    return {"assumption line": enclosure.ASSUMED, "mpmath": re.search(r"mpmath ([\d.]+)", enclosure.ASSUMED).group(1),
            "padded evaluations checked": str(enclosure.IV_TESTED),
            "search: arguments per function": str(t.SEARCHED["exp"]), "search: seed": str(t.SEARCH_SEED),
            **{f"search: wrong upper endpoints, {fn}": str(len(t.WRONG_DIRECTION_FOUND[fn]))
               for fn in ("exp", "log", "sin", "cos")},
            "largest shortfall found (ulp)": re.search(r"by ([\d.e-]+) ulp at most", doc).group(1),
            "Mercury replay: steps": of, "Mercury replay: steps repeated in the suite": steps,
            "Mercury one-off replay: exp and log calls": str(e + g),
            "Mercury one-off replay: endpoints": str(2 * (e + g))}


PARTIAL_LINE = "every denominator the spec writes is non-zero: uL"
PARTIAL_NOT_DECIDED = "the spec divides by uL, a state variable the claim's data reach; the claim as stated is not decided"
PARTIAL_WHERE = "on the states where uL is non-zero"
PARTIAL_LINE_COMMIT = "b8f5bfc"      # main with the assumption line and without the quantifier rule


def partial_denominator() -> dict:
    """A fault that was open at d28397c, printed as the checker answers now. The upwind flux of linear advection
    multiplied by uL/uL, a quotient that is undefined at uL = 0 and equals 1 elsewhere. At d28397c the seven exact
    claims of schemes/advection-upwind.json stayed VERIFIED and nothing in the report mentioned the excluded
    state; at PARTIAL_LINE_COMMIT they stayed VERIFIED with the assumption line that names the denominator. Under
    the quantifier rule (`schemes.reached`, `schemes.QUANTIFIES`) a claim about every state is not VERIFIED on a
    spec that divides by a state variable: how many named claims the spec has, how many are VERIFIED, how many
    UNKNOWN, how many say in their detail that the claim as stated is not decided and what holds where uL is
    non-zero, and what the grid studies answer."""
    spec = json.loads((S / "advection-upwind.json").read_text())
    flux = f"({spec['scheme']['numerical_flux']})*(uL/uL)"
    out = {"flux": flux}
    for name, s in (("as committed", spec), ("with the factor uL/uL", {**spec, "scheme": {"numerical_flux": flux}})):
        rep = check(s)
        exact = [c for c in rep["claims"] if c["verdict"] == "VERIFIED" and c.get("guarantee") == "exact"]
        text = json.dumps(rep, default=str)
        out[f"{name}: named claims"] = str(len(rep["claims"]))
        out[f"{name}: claims VERIFIED (exact)"] = f"{len(exact)} of {len(rep['claims'])}"
        out[f"{name}: claims VERIFIED"] = str(sum(c["verdict"] == "VERIFIED" for c in rep["claims"]))
        out[f"{name}: claims UNKNOWN"] = str(sum(c["verdict"] == "UNKNOWN" for c in rep["claims"]))
        out[f"{name}: claims MALFORMED"] = str(sum(c["verdict"] == "MALFORMED" for c in rep["claims"]))
        out[f"{name}: other verdicts"] = ", ".join(f"{c['claim']} {c['verdict']}" for c in rep["claims"]
                                                    if c not in exact) or "none"
        out[f"{name}: VERIFIED (exact) claims that print '{PARTIAL_LINE}'"] = (
            f"{sum(PARTIAL_LINE in c.get('assumes', []) for c in exact)} of {len(exact)}")
        out[f"{name}: claims that say '{PARTIAL_NOT_DECIDED}' and what holds '{PARTIAL_WHERE}'"] = str(sum(
            PARTIAL_NOT_DECIDED in c["detail"] and "What holds: " in c["detail"] and PARTIAL_WHERE in c["detail"]
            for c in rep["claims"]))
        out[f"{name}: exact rows VERIFIED"] = str(sum(r["status"] == "VERIFIED" for r in rep["checks"]))
        out[f"{name}: grid-study rows"] = "; ".join(sorted({f"{r['status']} ({r['detail']})" if r["status"] == "UNKNOWN"
                                                            else r["status"] for r in rep["checks"]
                                                            if r["check"].startswith("order/")}))
        out[f"{name}: the report mentions uL != 0 or a division"] = str(
            any(w in text for w in ("uL != 0", "uL ≠ 0", "division", "denominator", "undefined")))
    return out


QUANTIFIER_RULE_STORE = HERE / "quantifier_rule_measured.json"


def quantifier_rule() -> dict:
    """What the quantifier rule changed on committed specs and on the probe table, from the stored measurement
    quantifier_rule_measured.json (measure_quantifier_rule.py: the checker of the commit before the rule and of
    the commit that introduced it; nothing is run here). No key names either commit: the rule arrives on a branch
    that is rebased before it is merged, so its commit ids do not last; the store records the tree id of
    physverify/ at both, and a test compares them. The set is the scheme specs of the Lean measurement
    (measure_lean.units()); the blind readings are not in it. Rows and claims "with the line" carried the
    assumption line "every denominator the spec writes is non-zero: ..." before the rule; "changed" counts a
    row or claim whose status, or whether it carries the line, differs after it. The probe table is that of
    tests/test_partial_domain.py, whose test fails today on any VERIFIED cell under a state denominator."""
    sys.path.insert(0, str(HERE))
    import measure_quantifier_rule as Q
    s = Q.summary(json.loads(QUANTIFIER_RULE_STORE.read_text()))
    state = "cells VERIFIED under a denominator that is 0 at a state the claims reach"
    other = "cells VERIFIED under a parameter or declared-domain denominator"
    return {"assumption line commit": PARTIAL_LINE_COMMIT, "set": Q.SET, "specs": str(s["specs"]),
            "rows": str(s["rows"]), "claims": str(s["claims"]),
            "specs with the line": str(s["specs with the line"]), "rows with the line": str(s["rows with the line"]),
            "claims with the line": str(s["claims with the line"]),
            "rows with the line that changed": str(s["rows with the line changed"]),
            "claims with the line that changed": str(s["claims with the line changed"]),
            "rows that changed, all": str(s["rows changed"]), "claims that changed, all": str(s["claims changed"]),
            "probe: cells": str(s["probe cells"]), "probe: denominators": str(s["probe denominators"]),
            "probe: cases": str(s["probe cases"]),
            **{f"probe {side}: {name}": str(s[f"probe {side}: {k}"]) for side in ("before", "after")
               for name, k in (("VERIFIED under a state denominator", state),
                               ("VERIFIED under a parameter or declared-domain denominator", other),
                               ("crashes", "crashes"))}}


TRUST_MD = ROOT / "docs" / "TRUST.md"


def trust_size() -> dict:
    """The "total" row of the Size table of docs/TRUST.md (the file is read; nothing is counted here): top-level
    functions and classes of the package, the lines of those marked trusted (T) and untrusted (U) by that
    document's rule, and the trusted share in whole percent. The count is the document's, made at the commit the
    document names; this function does not recount the package."""
    text = TRUST_MD.read_text()
    size = text[text.index("\n## Size\n"):]
    size = size[:size.index("\n## ", 5)]
    (row,) = [line for line in size.splitlines() if line.startswith("| total |")]
    functions, t, u = (int(c.strip().split()[0].replace(",", "")) for c in row.strip("|").split("|")[1:])
    return {"functions": str(functions), "lines trusted": str(t), "lines untrusted": str(u), "lines": str(t + u),
            "trusted percent": str(round(100 * t / (t + u))),
            "percent the document states": re.search(r"So (\d+)% of the package is trusted today", size).group(1),
            "lines the document states": re.search(r"functions and classes, ([\d,]+) lines\.", size).group(1).replace(",", "")}


def reading_policy() -> dict:
    """Round 1 of the reading-policy agreement measurement, from benchmark/policy_dev/agreement.json as compare.py
    wrote it (the preregistered bar: READING_POLICY_PREREG.md, section 3), and the one count of the dated section
    of AGREEMENT_NOTES.md on what the two reader sessions were shown (computed outside the repository; read from
    the notes, not reproducible here). Round 2 is not read."""
    d = ROOT / "benchmark" / "policy_dev"
    a = json.loads((d / "agreement.json").read_text())
    bar = a["sets"][a["bar"]["set"]]["full"]
    notes = (d / "AGREEMENT_NOTES.md").read_text()
    shown = re.search(r"In each session, (\d+) of the (\d+) items had at least one field that was not\s+delivered whole",
                      notes)
    assert shown and int(shown.group(2)) == a["n_items"]
    pct = lambda x: f"{100 * x:.1f}".rstrip("0").rstrip(".")
    return {"items": str(a["n_items"]), "bar subset items": str(a["bar"]["n"]),
            "items for which a reader wrote a full reading (S)": str(a["sets"]["S"]["n"]),
            "of these, items the policy prints as examples": str(a["sets"]["S"]["n"] - a["bar"]["n"]),
            "items the policy prints as examples, listed": str(len(a["excluded_listed"])),
            "bar: full-form agreement at least (%)": pct(a["thresholds"]["full_form"]),
            "bar: kappa at least": str(a["thresholds"]["kappa"]),
            "full-form agreement: items": str(bar["full_form"]["n_agree"]),
            "full-form agreement (%)": pct(bar["full_form"]["rate"]),
            "kappa property": f"{bar['kappa']['property']['kappa']:.3f}",
            "kappa class_family": f"{bar['kappa']['class_family']['kappa']:.3f}",
            "result": a["bar"]["result"].upper(),
            "items with a slot not delivered whole, each reader": shown.group(1)}


def iv_fault_point() -> dict:
    """What mpmath returns for exp(2^-63) at 64 bits, for the number line of the rounding fault (the library before
    our padding; helpers of tests/test_iv_rounding.py, exact Fractions). exp(x) > 1 + x + x^2/2 for x > 0 is the
    series with positive terms, so the true value lies more than x^2/2 above an upper endpoint 1 + x."""
    t = _test_module("test_iv_rounding")
    x, old = Fraction(1, 2 ** 63), t.iv.prec
    try:
        t.iv.prec = 64
        r = t.iv.exp(t._exact(x, x))
        lo, hi = t.lo(r), t.hi(r)
    finally:
        t.iv.prec = old
    e = x.denominator.bit_length() - 1
    return {"x": f"2^-{e}", "precision (bits)": "64", "lower endpoint": "1 + x" if lo == 1 + x else str(lo),
            "upper endpoint": "1 + x" if hi == 1 + x else str(hi),
            "the true value exceeds the upper endpoint by more than x^2/2": f"2^-{2 * e + 1}"}


IV_FAULT_TEX = HERE / "iv_fault_figure.tex"


def _iv_fault_tex(t: dict | None = None) -> str:
    """A number line, not to scale: the whole interval the library returned for exp(2^-63) (one fat tick, since
    its two endpoints are equal), the true value to its right, and the bound on the distance between them."""
    t = t or iv_fault_point()
    assert t["lower endpoint"] == t["upper endpoint"] == "1 + x", "the returned interval is no longer the point 1 + x"
    x, gap = (v.replace("2^-", "2^{-") + "}" for v in (t["x"], t["the true value exceeds the upper endpoint by more than x^2/2"]))
    return "\n".join([
        "% generated by `paper_numbers.py --write-table` (iv_fault_point); do not edit",
        "\\begin{tikzpicture}[x=1cm,y=1cm,font=\\footnotesize,>={Stealth[length=4pt]}]",
        "\\draw[black!50,->] (0,0) -- (12,0);",
        "\\draw[line width=3pt] (3.6,-0.3) -- (3.6,0.3);",
        f"\\node[above,align=center] at (3.6,0.35) {{the whole interval returned for $e^x$, $x = {x}$:\\\\"
        f"lower end $=$ upper end $= 1 + {x}$}};",
        "\\fill (9.2,0) circle (2.2pt);",
        "\\node[above,align=center] at (9.2,0.35) {the true value\\\\$e^x > 1 + x + x^2/2$};",
        f"\\draw[<->] (3.68,-0.55) -- (9.2,-0.55) node[midway,below] {{more than ${gap}$}};",
        "\\end{tikzpicture}"]) + "\n"


ROUND2_ITEM = "zhang_shu_2010_maxprinciple:12"     # the item of fact (ii) in the paper's round-2 paragraph


def reading_policy_round2() -> dict:
    """Round 2 of the reading-policy agreement measurement, from benchmark/policy_dev/round2.json as the frozen
    scorer wrote it (prereg section 9). Three things are not in that record and are labelled: the smallest count
    that meets the bar and the count with one agreement fewer (arithmetic on the record, not a second score);
    what reader b2 says of ROUND2_ITEM in gaps_b2.md (its own description: a second claim in its first pass,
    dropped on a second look; the first version was never scored), beside the number of claims each committed
    readings file has there; and the delivery check, read from ROUND2_NOTES.md (computed outside the repository
    from the session records; not reproducible from it)."""
    d = ROOT / "benchmark" / "policy_dev"
    r = json.loads((d / "round2.json").read_text())
    bar = r["subsets"]["bar"]
    ff, sec = bar["full"]["full_form"], bar["secondary"]
    n, N = ff["n_agree"], ff["n"]
    thr = Fraction(str(r["thresholds"]["full_form"]))
    smallest = next(k for k in range(N + 1) if Fraction(k, N) >= thr)
    of = lambda a, b, what="": f"{a} of {b}{what} ({100 * a / b:.1f}%)"
    fields = {k: v["n"] - v["n_agree"] for k, v in bar["full"]["fields"].items()}
    named = ("hypotheses", "quantifier", "class_params", "alternative")
    rest = [v for k, v in fields.items() if k not in named]
    assert max(rest) < min(fields[k] for k in named)
    claims = [len(next(it for it in json.loads((d / f"readings_{b}.json").read_text())["items"]
                       if it["id"] == ROUND2_ITEM).get("claims", [])) for b in ("b1", "b2")]
    (line,) = [x for x in (d / "gaps_b2.md").read_text().splitlines() if x.startswith(f"- `{ROUND2_ITEM}`")]
    item = next(x for x in r["items"] if x["id"] == ROUND2_ITEM)
    notes = (d / "ROUND2_NOTES.md").read_text()
    assert "computed outside the repository from the two readers' session records; not\nreproducible from this repository" in notes
    whole = re.findall(r"^\| (b[12]) \| \d+ \| [\d,]+ \| (\d+) of (\d+) \| 0 \| 0 \|$", notes, re.M)
    assert [w[0] for w in whole] == ["b1", "b2"] and len({w[1:] for w in whole}) == 1
    return {"result": r["result"].upper(), "items": str(r["n_items"]), "bar subset items": str(N),
            "full-form agreement": of(n, N, " items"),
            "smallest count that meets the bar": str(smallest),
            "items for which a reader wrote a full reading (S)": str(r["n_S"]),
            "of these, the examples of round 1": str(r["n_S"] - r["subsets"]["S_minus_18_only"]["n"]),
            "of these, examples the revised policy newly prints": str(r["subsets"]["S_minus_18_only"]["n"] - N),
            "the measured count is the smallest that meets the bar": str(n == smallest),
            "kappa property": f"{bar['full']['kappa']['property']['kappa']:.3f}",
            "kappa class_family": f"{bar['full']['kappa']['class_family']['kappa']:.3f}",
            "disagreeing items": str(N - n),
            **{f"disagreeing items, slot {k}": str(v) for k, v in fields.items()},
            "disagreeing items, each other slot": f"{min(rest)} to {max(rest)}",
            "other slots": str(len(rest)),
            "secondary: same entry": of(sec["n_agree"], sec["n"], " claims"),
            "secondary: agree on a miss": str(sec["agree_miss"]), "secondary: agree on a kind": str(sec["agree_kind"]),
            f"{ROUND2_ITEM}: in the bar subset, agreed": str(ROUND2_ITEM in bar["ids"] and item["agree_full"]),
            f"{ROUND2_ITEM}: claims of b1, b2 as committed": ", ".join(map(str, claims)),
            f"{ROUND2_ITEM}: b2's gaps file says its first pass had a second claim, dropped on a second look":
                str("first pass a second claim" in line and "second look: dropped" in line),
            "with one agreement fewer (arithmetic, never scored)": f"{n - 1} of {N}",
            "with one agreement fewer the bar is": "met" if Fraction(n - 1, N) >= thr else "not met",
            "delivery check, (item, slot) pairs whole, each reader (from the notes; computed outside the repository)":
                f"{whole[0][1]} of {whole[0][2]}"}


# (until 2026-12-11 data_commit() gave numbers.tex the last commit that changed the data files the numbers read,
# DATA, and Appendix A printed it. A branch that changes those files has that commit rebased away by the merge
# gate, so the id moved with every such merge; Appendix A now names no data commit and says what is checked:
# test_numbers_tex_is_what_paper_numbers_gives_now recomputes the numbers from the files at the commit read.)


def gate() -> dict:
    """The merge gate's test count (runs the suite, a few minutes)."""
    p = subprocess.run([sys.executable, "-m", "pytest", "-q", "tests/", "--ignore=tests/test_lean.py"],
                       cwd=ROOT, capture_output=True, text=True)
    return {"summary": p.stdout.strip().splitlines()[-1]}


# ---------------------------------------------------------------- pass 5: the counting units on one sentence

UNITS_ITEM = "henrick_aslam_powers_2005_mapped:09"     # held-out half; two readings, one per field; the fields differ
# The item's sentence in TeX; `_detex` undoes the markup and a test compares the result with the item file.
UNITS_SENTENCE_TEX = (r"A correction is given which achieves the full $(2r - 1)$th order accuracy in the neighborhood "
                      r"of critical points where $f' = 0$, even for very small $\varepsilon$.")
UNITS_SENTENCE_FILE = HERE / "units_sentence.tex"
UNITS_TABLE_FILE = HERE / "units_table.tex"
_FIELD_WORD = {"alone": "alone", "with_hypotheses": "with the hypotheses"}


def _cover(reading: dict) -> list:
    f = reading["fields"] if "fields" in reading else reading["field"]
    return ["alone", "with_hypotheses"] if f == "both" else [f] if isinstance(f, str) else list(f)


def _readings_to_fields(entries: list) -> dict:
    """How the readings of one set map to fields: readings, sentences with a reading, readings that cover both
    fields or one, fields with at least one reading, fields with more than one, readings that leave a part
    unformalised, sentences with more than one reading."""
    from collections import Counter
    both = one = part = many = 0
    per_field: Counter = Counter()
    for e in entries:
        many += len(e["readings"]) > 1
        for r in e["readings"]:
            c = _cover(r)
            both, one = both + (len(c) == 2), one + (len(c) == 1)
            part += any("unformalized" in x for x in r["formalization"])
            per_field.update((e["id"], f) for f in c)
    return {"sentences": len(entries), "fields": 2 * len(entries),
            "readings": both + one, "sentences with a reading": sum(bool(e["readings"]) for e in entries),
            "sentences with more than one reading": many, "readings covering both fields": both,
            "readings covering one field": one, "fields with a reading": len(per_field),
            "fields with more than one reading": sum(n > 1 for n in per_field.values()),
            "readings that leave a part unformalised": part}


def units_example() -> dict:
    """One sentence of outside set 1 (held-out half) carried through every counting unit, from the frozen files:
    the item (items.jsonl), reader A1's two readings (heldout_readings.json), the stored verdicts
    (heldout_verdicts.json) and the scorer's own functions (run_heldout.evaluate through benchmark/tally.py, with
    the narrowing rule off, as frozen, and on, post hoc). Then how readings map to fields in each set, counted from
    the readings files, and the scorers' roll-up rule read from their code. Nothing is run by the checker."""
    T = _tally()
    H, R2, R3, RD = (T._mod(n) for n in ("run_heldout", "run_v2", "run_v3", "run_dev"))
    v = json.loads((T.V1 / "heldout_verdicts.json").read_text())
    a1, items = H.load(), H.heldout_items()
    item = items[UNITS_ITEM]
    (entry,) = [e for e in a1["items"] if e["id"] == UNITS_ITEM]
    V = T.heldout_verdicts(v, a1)
    (off,) = [r for r in H.evaluate(a1, items, V, False) if r["id"] == UNITS_ITEM]
    (on,) = [r for r in H.evaluate(a1, items, V, True) if r["id"] == UNITS_ITEM]
    (stored,) = [r for r in v["rows"] if r["id"] == UNITS_ITEM]
    assert stored["score"] == off["score"]
    out = {"id": item["id"], "source": item["source_id"], "location": item["location"],
           "source is contaminated": str(item["source_id"] in H.CONTAMINATED),
           "sentence in TeX equals the item file's sentence": str(_detex(UNITS_SENTENCE_TEX) == item["sentence"]),
           "hypotheses recorded": str(len(item["hypotheses"])),
           "fields": str(len(H.FIELDS)),
           "expected alone": item["expected_alone"], "expected with_hypotheses": item["expected_with_hypotheses"],
           "readings": str(len(entry["readings"])), "unformalized entries": str(len(entry["unformalized"])),
           "named claims": str(sum(len(r["formalization"]) for r in entry["readings"])),
           "claim kinds": ", ".join(sorted({c["claim"] for r in entry["readings"] for c in r["formalization"]})),
           "relations": ", ".join(sorted({c["relation"] for r in entry["readings"] for c in r["formalization"]})),
           "specs": ", ".join(sorted({c["spec"] for r in entry["readings"] for c in r["formalization"]})),
           "spec overrides": "; ".join(sorted({json.dumps(c.get("override"), sort_keys=True) for r in entry["readings"]
                                               for c in r["formalization"]})),
           "eps of the named claims": ", ".join(sorted({c["params"]["eps"] for r in entry["readings"] for c in r["formalization"]})),
           "keys of a named claim": ", ".join(sorted({k for r in entry["readings"] for c in r["formalization"] for k in c})),
           "readings that record a quantifier": str(sum(bool(r.get("narrowed")) for r in entry["readings"])),
           "narrowed decided readings of the half that record a quantifier":
               str(sum(bool(r.get("narrowed")) for e in a1["items"] for r in e["readings"])),
           "decided readings": str(sum(a["verdict"] in H.DECIDED for a in off["readings"])),
           "named verdicts VERIFIED": str(sum(c["named"] == "VERIFIED" for a in off["readings"] for c in a["components"])),
           "named verdicts REFUTED": str(sum(c["named"] == "REFUTED" for a in off["readings"] for c in a["components"]))}
    for k, (r, a, s) in enumerate(zip(entry["readings"], off["readings"], on["readings"]), 1):
        params = ["{regime}{n}".format(regime=c["params"]["regime"], n=f" n_cp={c['params']['n_cp']}" if "n_cp" in
                                       c["params"] else "") + f" p={c['params']['p']}" for c in r["formalization"]]
        out.update({f"reading {k}: field": ", ".join(a["fields"]), f"reading {k}: narrows r to 3":
                    str("r narrowed to 3" in r["narrowing"]), f"reading {k}: named claims": "; ".join(params),
                    f"reading {k}: named verdicts": ", ".join(c["named"] for c in a["components"]),
                    f"reading {k}: verdict": a["verdict"], f"reading {k}: verdict under the rule": s["verdict"]})
    for f in H.FIELDS:
        out.update({f"{f}: frozen score": off["score"][f], f"{f}: score under the rule": on["score"][f]})
    out["fields decided on a special case"] = str(sum(off["score"][f] in ("MATCH", "WRONG") for f in H.FIELDS))
    out["fields matched on a special case"] = str(sum(off["score"][f] == "MATCH" for f in H.FIELDS))
    out["fields decided as printed"] = str(sum(on["score"][f] in ("MATCH", "WRONG") for f in H.FIELDS))
    # how readings map to fields, per set (reader A1's files; the development half's readings are ours)
    sets = {"held-out": a1["items"], "set 2": R2.load("readings.json")["items"],
            "set 3": R3.load("readings.json")["items"], "development": RD.load()["items"]}
    for name, entries in sets.items():
        out.update({f"{name}: {k}": str(x) for k, x in _readings_to_fields(entries).items()})
    blind = ("held-out", "set 2", "set 3")
    out["blind sets: fields with more than one reading"] = str(sum(int(out[f"{s}: fields with more than one reading"]) for s in blind))
    out["blind sets: sentences with more than one reading"] = str(sum(int(out[f"{s}: sentences with more than one reading"]) for s in blind))
    out["blind sets: readings that leave a part unformalised"] = str(sum(int(out[f"{s}: readings that leave a part unformalised"]) for s in blind))
    # the roll-up rule, as the scorers have it: one order for all three, and no verdict for a whole sentence
    scorers = (RD, H, R2, R3)
    out["a field with a wrong and a matching reading scores"] = ", ".join(S.field_score(["GAP", "MATCH", "WRONG"]) for S in scorers)
    out["a field with a matching reading and a gap scores"] = ", ".join(S.field_score(["GAP", "MATCH"]) for S in scorers)
    out["a field whose readings are all gaps scores"] = ", ".join(S.field_score(["GAP", "GAP"]) for S in scorers)
    out["scorer rows hold a verdict for the sentence"] = str(any("verdict" in r for r in (off, on)))
    # the reading written under the reading policy for the same sentence (round 2, reader b1), slot by slot
    pol = {name: [e for e in json.loads((ROOT / "benchmark/policy_dev" / f"readings_{name}.json").read_text())["items"]
                  if e["id"] == UNITS_ITEM][0] for name in ("b1", "b2")}
    (c1,), (c2,) = pol["b1"]["claims"], pol["b2"]["claims"]
    out["policy reading: claims of b1, b2"] = f"{len(pol['b1']['claims'])}, {len(pol['b2']['claims'])}"
    out["policy reading: slots"] = str(len(c1))
    differ = [k for k in c1 if c1[k] != c2[k]]
    out["policy reading: slots on which b1 and b2 differ"] = ", ".join(differ) or "none"
    out["policy reading: the difference"] = "; ".join(
        f"{k}.{j}: {c1[k][j]} / {c2[k][j]}" for k in differ if isinstance(c1[k], dict) for j in c1[k] if c1[k][j] != c2[k][j])
    return out


def _units_sentence_tex() -> str:
    return ("% generated by `paper_numbers.py --write-table` (UNITS_SENTENCE_TEX; a test compares it with the item "
            "file); do not edit\n``" + UNITS_SENTENCE_TEX + "''%\n")


def _units_table_tex(t: dict | None = None) -> str:
    """The units table (units_table.tex, input by main.tex): one row per counting unit, with what it is for the one
    sentence and its count there. The counts, fields, expected values, verdicts and scores are read from
    `units_example`; the words around them are fixed here and a test checks each against the same record."""
    t = t or units_example()
    g = lambda k: t[k]
    VT = {k: v + "{}" for k, v in VERDICT_TEX.items()}          # a macro followed by a word keeps its space
    V = lambda k: VT[t[k]]
    vs = lambda k: ", ".join(VT[x] for x in t[k].split(", "))
    f1, f2 = (_FIELD_WORD[g(f"reading {k}: field")] for k in (1, 2))
    assert (f1, f2) == ("with the hypotheses", "alone") and g("reading 1: narrows r to 3") == g("reading 2: narrows r to 3") == "True"
    assert g("reading 1: named claims") == "generic p=5; critical n_cp=1 p=5" and g("reading 2: named claims") == "critical n_cp=1 p=5; critical n_cp=2 p=5"
    assert g("claim kinds") == "reconstruction_order_p" and g("relations") == "same" and g("source is contaminated") == "True"
    score = {"MATCH": "a match", "WRONG": "wrong", "GAP": "a gap", "UNSCORED": "not scored"}
    decided, printed = int(g("fields decided on a special case")), int(g("fields decided as printed"))
    # the default of the rule (UNKNOWN for both, so 0 fields) is not a measurement: no quantifier is on record
    assert printed == 0 and g("readings that record a quantifier") == "0" and g("reading 2: verdict") == "REFUTED"
    assert g("expected alone") == "FALSE" and g("reading 1: verdict under the rule") == g("reading 2: verdict under the rule") == "UNKNOWN"
    assert g("reading 1: field") != g("reading 2: field") and g("readings") == "2"
    # pass 7: the sentence in plain words, and what the file holds for a named claim, shown once
    assert g("specs") == "jiang-shu-weno5-js-fd.json" and g("eps of the named claims") == "0"
    assert g("spec overrides") == '{"reconstruction": {"weights": {"kind": "m"}}}'
    assert g("keys of a named claim") == "bridge, claim, override, params, relation, spec"
    rows = [
        ("the printed sentence", f"item \\code{{{_tex(g('id'))}}}, {_tex(g('location'))}; its source is one of the "
         "two contaminated ones. In plain words: a WENO (weighted essentially non-oscillatory) scheme rebuilds the "
         "value of a function $f$ at a cell wall as a weighted mean of polynomial candidates, with \\emph{weights} "
         "that are small where a candidate crosses a jump; $\\varepsilon$ is a small constant that keeps their "
         "denominators from vanishing. A family of schemes, one for each $r$, is built to have order "
         "$2r - 1$; the sentence says that with a correction (a remapping of its weights) the scheme keeps that order "
         "also near points where the first derivative vanishes (\\emph{critical points}; of \\emph{critical order} "
         "$n$ if the first $n$ derivatives vanish there)", "1"),
        ("its hypotheses", "conditions the source states elsewhere, as the collector recorded them: critical points "
         "of order $1 \\le n_{CP} < r - 1$ only; one or two applications of the correction; $\\varepsilon = 0$ in the "
         "analysis", g("hypotheses recorded")),
        ("its fields", f"\\emph{{alone}}, expected {g('expected alone')}; \\emph{{with the hypotheses}}, expected "
         f"{g('expected with_hypotheses')}, which is not scored", g("fields")),
        ("the readings (blind reader A1)", f"reading 1, for the field {f1}: order 5 away from critical points and at "
         f"critical points of order 1. Reading 2, for the field {f2}: order 5 at critical points of every order, which "
         "the reader took to be orders 1 and 2 for this scheme (its note: ``the critical orders below the "
         "stencil's reach''). Each "
         "fixes $r = 3$, which the sentence leaves free, so each states a special case", g("readings")),
        ("the named claims", f"two per reading. What the file holds for each: a spec (the scheme's formulas: "
         f"\\code{{{_tex(g('specs'))}}} with its weights switched to the corrected ones), the claim kind "
         f"\\code{{{_tex(g('claim kinds'))}}}, its parameters (order $p = 5$; away from critical points, or at a "
         f"critical point of order 1 or 2; $\\varepsilon = 0$) and the relation \\code{{{g('relations')}}}: the named "
         "claim is equivalent to the reading", g("named claims")),
        ("the verdicts on the named claims", f"reading 1: {vs('reading 1: named verdicts')}. Reading 2: "
         f"{VT[g('reading 2: named verdicts').split(', ')[0]]} at critical order 1, "
         f"{VT[g('reading 2: named verdicts').split(', ')[1]]} at critical order 2", g("named claims")),
        ("the verdict of each reading", f"the conjunction of its named claims: reading 1 {V('reading 1: verdict')}, "
         f"reading 2 {V('reading 2: verdict')}; each is a verdict on a special case", g("readings")),
        # amendment (e) of 2026-12-02: a verdict on a special case is not scored against the sentence's value; the
        # frozen score is kept as history
        ("the score of each field", f"alone: {V('reading 2: verdict')} on a special case, not scored against "
         f"{g('expected alone')} since amendment (e) (scored before it as {score[g('alone: frozen score')]}). With the "
         f"hypotheses: {score[g('with_hypotheses: frozen score')]}, whatever the verdict",
         f"{decided} {V('reading 2: verdict')}, unscored"),
        ("the sentence as printed", "not determined. Neither reading records whether the sentence says ``every "
         f"$r$''. If it does, the {V('reading 2: verdict')} of reading 2 refutes it alone, which would match "
         f"{g('expected alone')}; with no quantifier on record the narrowing rule returns "
         f"{V('reading 1: verdict under the rule')} by default, and we have not marked it", "not determined"),
        ("in Figure~\\ref{fig:funnel}", "the row of the held-out half with all sources counts it as 1 sentence, 1 "
         f"stated, {g('readings')} fields with a reading, {decided} field decided on a special case "
         f"({V('reading 2: verdict')}), and as printed not determined (n.d.); the clean "
         "row does not count it", ""),
    ]
    out = ["% generated from benchmark/outside/ by `paper_numbers.py --write-table`; do not edit"]
    out += [f"{a} & {b} & {c} \\\\" + ("" if i == len(rows) - 1 else " \\addlinespace") for i, (a, b, c) in enumerate(rows)]
    return "\n".join(out + ["\\bottomrule"]) + "\n"


POLICY_READING_FILE = HERE / "policy_reading_table.tex"


def _policy_reading_tex() -> str:
    """The reading that round-2 reader b1 wrote under the reading policy for the sentence of the units table, slot
    by slot (policy_reading_table.tex): each key of the claim is a slot; the slot on which reader b2 wrote something
    else is marked."""
    pol = {name: [e for e in json.loads((ROOT / "benchmark/policy_dev" / f"readings_{name}.json").read_text())["items"]
                  if e["id"] == UNITS_ITEM][0]["claims"][0] for name in ("b1", "b2")}
    show = lambda v: (", ".join(f"{k}: {x}" for k, x in v.items()) if isinstance(v, dict) else
                      "; ".join(json.dumps(x) if isinstance(x, dict) else str(x) for x in v) if isinstance(v, list) else
                      "none" if v is None else str(v))
    out = ["% generated from benchmark/policy_dev/ by `paper_numbers.py --write-table`; do not edit"]
    for slot, v in pol["b1"].items():
        other = "" if pol["b2"][slot] == v else " \\emph{(the other reader: " + _tex(show(pol["b2"][slot])) + ")}"
        out.append(f"\\code{{{_tex(slot)}}} & {_tex(show(v) or 'empty')}{other} \\\\")
    return "\n".join(out + ["\\bottomrule"]) + "\n"


# ---------------------------------------------------------------- pass 5: the verdict words, in one table

# word -> (what it means, the labels it can carry). Whether a word is decisive is not written here: it is read from
# the scorers (bench.DECIDES, run_v2.DECIDED). tests/test_paper_numbers.py checks each row against claims.judge_one.
VERDICT_WORDS = {
    "VERIFIED": ("an exact check that is sufficient for the claim, or equivalent to it, passed, and so did every "
                 "exact check its row requires", "exact; proven (Lean); proven (Lean, per cell; cover in exact Python); in "
                 "the reconstruction layer, coefficient identities Lean-checked (weaker than a Lean proof of the claim: "
                 "Lean checks identities among the coefficients, and the rest stays in exact Python; "
                 "Appendix~\\ref{app:recon})"),
    "REFUTED": ("an exact check that is necessary for the claim, or equivalent to it, failed: there is a "
                "counterexample in rational numbers", "exact; proven (Lean); in the reconstruction layer, coefficient "
                "identities Lean-checked"),
    "REFUTED_EMPIRICALLY": ("a numerical study that is necessary for the claim, or equivalent to it, failed in "
                            "floating point", "empirical"),
    "NOT_REFUTED": ("no row decides; a necessary check, or a numerical study, passed", "empirical, also when the "
                    "check that passed was exact"),
    "UNKNOWN": ("no row gives evidence: no check ran, a sufficient check failed, a required check is not \\V, or "
                "the input is outside what the checker handles", "none"),
    "INCONSISTENT": ("one row verifies and another refutes: a bug in a check, a spec or the table, never a result "
                     "about the scheme", "none"),
    "UNFORMALIZED": ("said of a part of a reading, not of a claim: no claim kind expresses it", "none"),
}
VERDICT_WORDS_FILE = HERE / "verdict_words_table.tex"


def verdict_words() -> dict:
    """The verdict words the paper prints, with what the scorers do with each: decisive (it can match or contradict
    an expected value) or a gap, read from physverify/schemes/bench.py and the outside scorers."""
    from physverify.schemes import bench, claims as C
    T = _tally()
    decides = set(bench.DECIDES)
    assert decides == set(T._mod("run_v2").DECIDED) == set(T._mod("run_v3").DECIDED) == set(T._mod("run_heldout").DECIDED)
    out = {"decisive words": ", ".join(w for w in VERDICT_WORDS if w in decides), "words": str(len(VERDICT_WORDS))}
    for w in VERDICT_WORDS:
        out[w] = ("decisive" if w in decides else "a bug, scored apart" if w == C.INCONSISTENT else "gap")
    return out


def _verdict_words_tex(t: dict | None = None) -> str:
    t = t or verdict_words()
    out = ["% generated by `paper_numbers.py --write-table` (VERDICT_WORDS; decisive or gap from the scorers); do not edit"]
    for w, (meaning, labels) in VERDICT_WORDS.items():
        out.append(f"{VERDICT_TEX[w]} & {meaning} & {t[w]} & {labels} \\\\")
    return "\n".join(out + ["\\bottomrule"]) + "\n"


# ---------------------------------------------------------------- pass 5: what the checker can be asked, and what not

# The claim kinds of the scheme checker and of its reconstruction layer (physverify/claimkinds.py, read only), by
# family. The grouping and the glosses are the paper's; a test checks that the families hold every such kind once.
CLAIM_FAMILIES = (
    ("the formula against the equation", ("consistent", "conservative", "hyperbolic", "stated_identity")),
    ("order of the truncation error", ("consistent_order_p", "truncation_order_smooth_data", "reconstruction_order_p")),
    ("an inequality for all states under a CFL bound", ("positive_under_cfl", "monotone_under_cfl", "tvd_under_cfl",
                                                         "local_max_principle_under_cfl", "positive_depth_under_cfl")),
    ("stability of a linear scheme", ("von_neumann_stable_under_cfl", "stable_for_small_cfl")),
    ("entropy", ("entropy_stable_tadmor", "selects_entropy_solution_semidiscrete", "selects_entropy_solution")),
    ("the limit of fine grids", ("converges_order_p", "converges_order_p_l1", "converges_order_p_linf",
                                 "correct_shock_speed", "limit_is_weak_solution", "converges_to_riemann_solution")),
    ("one Runge--Kutta method", ("ssp_preserves", "ssp_coefficient")),
    ("every scheme of a class", ("ssp_class_preserves", "tvd_monotone_class", "tvd_limiter_class")),
    # added on 2026-12-01 for the fourth outside set; no scored run has used them, and their Lean files have not
    # been built yet. Kept apart from the row above, which the Method describes (class theorems' hypotheses)
    ("a class of schemes, added for set 4", ("local_max_principle_monotone_class", "godunov_order_barrier",
                                             "conservation_class", "tvd_monotone_class_exists",
                                             "local_max_principle_monotone_class_exists", "tvd_limiter_class_exists",
                                             "ssp_class_preserves_exists")),
    ("reconstructions and limiters", ("cell_average_max_principle", "eno_sign_property", "eno_jump_ratio_at_most",
                                      "limiter_keeps_average", "limiter_bounds", "limiter_accuracy")),
    # added on 2026-12-02 from development data (sets 3 and 4; READING_POLICY_PREREG.md section 11): Harten's lemma
    # from incremental-form coefficients, and the all-n layer over four one-step kinds (physverify/all_n.py)
    ("added from development data", ("tvd_incremental_form", "max_principle_incremental_form",
                                     "positive_under_cfl_all_n", "local_max_principle_under_cfl_all_n",
                                     "tvd_under_cfl_all_n", "ssp_preserves_all_n")),
    # added on 2026-12-26 with its theorem (lean/PhysVerify/EulerPositivity.lean); no scored run has used it
    ("added with the 1D Euler equations", ("positive_density_pressure_under_cfl",)),
    # added on 2026-12-26 with its theorem (lean/PhysVerify/MaxwellEnergy.lean); no scored run has used it
    ("added with the 1D Maxwell equations", ("em_energy_nonincreasing_under_cfl",)),
)
CLAIM_FAMILIES_FILE = HERE / "claim_families_table.tex"
CHECKER_LAYERS = ("schemes", "reconstruction", "all_n")   # all_n: claims for every time step, over schemes kinds
# Three sentences of the blind sets, from clean sources, for which reader A1 wrote no reading: (set, item).
UNSTATABLE = (("outside_v3", "shu_am257_notes:04"), ("outside_v2", "chandrashekar_2013_kep_es:10"),
              ("outside", "zhang_shu_2010_euler_positivity:02"))
UNSTATABLE_FILE = HERE / "unstatable_table.tex"
_SET_WORD = {"outside": "set 1 (held-out half)", "outside_v2": "set 2", "outside_v3": "set 3"}


def claim_families() -> dict:
    from physverify.claimkinds import KINDS
    ours = [n for n, k in KINDS.items() if set(k["layers"]) & set(CHECKER_LAYERS)]
    listed = [n for _, names in CLAIM_FAMILIES for n in names]
    return {"kinds of the scheme checker and its reconstruction layer": str(len(ours)), "families": str(len(CLAIM_FAMILIES)),
            "kinds listed": str(len(listed)), "listed once each and no other": str(sorted(listed) == sorted(ours)),
            "kinds of the other parts of the verifier": str(len(KINDS) - len(ours))}


def _claim_families_tex() -> str:
    code = lambda s: "\\code{" + _tex(s).replace("\\_", "\\_\\allowbreak{}") + "}"
    out = ["% generated by `paper_numbers.py --write-table` (CLAIM_FAMILIES, checked against physverify/claimkinds.py); do not edit"]
    out += [f"{fam} & {', '.join(code(n) for n in names)} \\\\" for fam, names in CLAIM_FAMILIES]
    return "\n".join(out + ["\\bottomrule"]) + "\n"


def _unstatable_rows() -> list:
    """(set, item, reader A1's entry, primary reason) for each sentence of UNSTATABLE, from the frozen files."""
    T = _tally()
    H, R2, R3, RD = (T._mod(n) for n in ("run_heldout", "run_v2", "run_v3", "run_dev"))
    data = {"outside": (H.heldout_items(), H.load()["items"], RD.primary, set(H.CONTAMINATED)),
            "outside_v2": (R2.items(), R2.load("readings.json")["items"], R2.primary, set(R2.CONTAMINATED)),
            "outside_v3": (R3.items(), R3.load("readings.json")["items"], R3.primary, set())}
    rows = []
    for name, i in UNSTATABLE:
        items, entries, primary, dirty = data[name]
        (e,) = [x for x in entries if x["id"] == i]
        (u,) = e["unformalized"]
        assert not e["readings"] and items[i]["source_id"] not in dirty
        rows.append((name, items[i], e, primary(u["reasons"])))
    return rows


def unstatable_examples() -> dict:
    out = {"sentences": str(len(UNSTATABLE))}
    for name, item, e, reason in _unstatable_rows():
        out.update({f"{item['id']}: set": _SET_WORD[name], f"{item['id']}: location": item["location"],
                    f"{item['id']}: sentence": item["sentence"], f"{item['id']}: readings": str(len(e["readings"])),
                    f"{item['id']}: primary reason": reason, f"{item['id']}: source is clean": "True"})
    out["primary reasons differ"] = str(len({r for *_, r in _unstatable_rows()}) == len(UNSTATABLE))
    return out


def _unstatable_tex() -> str:
    out = ["% generated from the frozen item and readings files by `paper_numbers.py --write-table`; do not edit"]
    for name, item, _, reason in _unstatable_rows():
        assert item["sentence"].isascii(), item["id"]       # printed as it is in the file: no markup to undo
        out.append(f"``{_tex(item['sentence'])}'' & \\code{{{_tex(item['id']).replace(chr(92) + '_', chr(92) + '_' + chr(92) + 'allowbreak{}')}}}, {_SET_WORD[name]} & "
                   f"{GAP_REASONS[reason][0]} \\\\")
    return "\n".join(out + ["\\bottomrule"]) + "\n"


# ---------------------------------------------------------------- pass 5: printed statements with a counterexample

# Every statement of the three blind sets for which a frozen record holds an exact counterexample under a recorded
# reading: the audit of outside set 2 (exact scripts outside the verifier, errata_checks.py), the one REFUTED
# reading of a blind reader, and the stored diagnostic of the second reader of the held-out half. Per row: the item,
# the clause as TeX (its `_detex` is a substring of the item's sentence, by a test), and the status as the records
# have it. The counterexample is built from the record in `printed_statements`.
PRINTED = (
    ("outside_v2", "kurganov_tadmor_2000_central:08",
     "Then the resulting fully discrete central scheme satisfies the maximum principle",
     "literal reading only, not the scheme the source defines: the counterexample takes the "
     "local speed at the two end states, where $f' = 0$; for the scalar case the source specifies the maximum of "
     "$|f'|$ over the states between them (the item's record), and with it the same step keeps the maximum"),
    ("outside_v2", "kurganov_tadmor_2000_central:09", "satisfies the maximum principle (5.4)",
     "literal reading only, for the reason of the row above; the script ran these schemes with the end-state "
     "speeds only"),
    ("outside_v2", "cockburn_shu_2001_rkdg_review:06", r"Then we have $|\bar{u}^n_h|_{TV(0,1)} \le |u_0|_{TV(0,1)} + CMQ$",
     "as printed: our audit found no sign condition on the coefficients in the source; later editions not looked up"),
    ("outside_v2", "barsukow_uzh_notes:03", "is conservative iff for any sequence",
     "as printed: our audit found no continuity of $H$ in the source; later editions not looked up"),
    # last of the body's rows: its counterexample lies outside a bound the source states elsewhere (the caption)
    ("outside_v2", "kurganov_tadmor_2000_central:06", "the maximum principle in two-space dimensions",
     "outside the CFL bound that the source states in its Theorem 5.1 and the reading left out"),
    # the two rows on contaminated sources of the held-out half: the appendix's table (PRINTED_HELDOUT_FILE)
    ("outside", "henrick_aslam_powers_2005_mapped:09",
     r"achieves the full $(2r - 1)$th order accuracy in the neighborhood of critical points where $f' = 0$",
     "contaminated source; as printed, for $r = 3$; by the collector's note the source's own Table 10 reports this case"),
    ("outside", "tadmor_2003_acta:17",
     "is a second-order accurate entropy-stable approximation of (2.1)",
     "contaminated source; the second reader's reading only, expected UNSURE and never scored; against the scheme "
     "as the item prints it; with the factor that the source's formula (6.13) carries the checker verifies the "
     "inequality, so there is no counterexample to that reading; later editions not looked up"),
)
PRINTED_BODY = 5          # the rows of outside set 2 (the body's table); the others are the appendix's
# Pass 9: what each row of the body's table is, by the words its status starts with. "literal": the counterexample
# refutes a literal reading that the source's own definition excludes (the speed of the scalar case, which the item
# file records among the hypotheses), so it is not a counterexample for the scheme the source defines. "excluded":
# it lies outside a bound the source states. "asprinted": neither, by our audit of what the source prints. No status
# says whether a source "stands" (the restructure around the differential test): each row is a literal reading with
# a counterexample. The two rows of the appendix's table are in none of these counts.
PRINTED_CLASSES = {"literal": "literal reading only", "asprinted": "as printed: ", "excluded": "outside the CFL bound"}


def _printed_class(status: str) -> str:
    (c,) = [c for c, start in PRINTED_CLASSES.items() if status.startswith(start)]
    return c


PRINTED_FILE = HERE / "printed_statements_table.tex"
PRINTED_HELDOUT_FILE = HERE / "printed_statements_heldout_table.tex"


STATED_FILE = HERE / "outside_stated_table.tex"


def outside_stated() -> dict:
    """The pilot's one table: every reading of a stated sentence among the clean sentences of the three blind sets
    (the held-out half of outside set 1 without its contaminated sources, outside set 2 without its contaminated
    source, outside set 3), from the stored verdict files, no checker run. Per reading: the set, the item, the claim
    kinds it names (and whether a part is left unformalised), the verdict on what the reader wrote, its label as the
    file stores it (the held-out half stores none), whether the file stores a witness, and the verdict for the
    sentence as printed (the narrowing rule: outside set 3 as frozen, outside set 2 with our annotation made after
    its verdicts were seen, the held-out half as benchmark/tally.py scores it)."""
    T = _tally()
    H, R2, R3 = (T._mod(n) for n in ("run_heldout", "run_v2", "run_v3"))
    out_rows = []
    hi = H.heldout_items()
    v = json.loads((T.V1 / "heldout_verdicts.json").read_text())
    a1 = H.load()
    V = T.heldout_verdicts(v, a1)
    off, on = H.evaluate(a1, hi, V, False), H.evaluate(a1, hi, V, True)
    for e, r, p in zip(a1["items"], off, on, strict=True):
        if hi[e["id"]]["source_id"] in H.CONTAMINATED or not e["readings"]:
            continue
        for rd, x, y in zip(e["readings"], r["readings"], p["readings"], strict=True):
            out_rows.append({"set": "1 (held-out half)", "id": e["id"],
                             "kinds": [c["claim"] for c in rd["formalization"] if "claim" in c],
                             "unformalised": any("unformalized" in c for c in rd["formalization"]),
                             "verdict": x["verdict"], "label": "not stored", "witness": "no",
                             "as printed": y["verdict"]})
    for name, R, V, printed in (("2", R2, json.loads((T.V2 / "verdicts_new.json").read_text()), None),
                                ("3", R3, R3.verdict_files()["NEW"], "sentence_verdict")):
        its = R.items()
        if printed is None:
            exp, _ = R.expected_rows(its, {c["id"]: c["confirmed"] for c in R.errata_confirmed().values()})
            narrowed = _load_module(ROOT / "benchmark" / "outside_v2" / "posthoc.py", "pn_posthoc").NARROWED
            scored = R.evaluate(R.load("readings.json"), V["a1"], its, exp["P"], narrowing_rule=True, narrowed=narrowed)
            as_printed = {(r["id"], k): a["verdict"] for r in scored for k, a in enumerate(r["readings"])}
        for x in V["a1"]["readings"]:
            if name == "2" and its[x["id"]]["source_id"] in R2.CONTAMINATED:
                continue
            comps = [c for c in x["components"] if "claim" in c]
            groups = [V["a1"]["groups"][c["key"]][c["claim"]] for c in comps]
            labels = list(dict.fromkeys(
                (g["guarantee"].split(" (")[0] + "; Lean: " + g["lean"]) if g["guarantee"] else "spec error, not run"
                for g in groups))
            out_rows.append({"set": name, "id": x["id"], "kinds": [c["claim"] for c in comps],
                             "unformalised": len(comps) < len(x["components"]), "verdict": x["verdict"],
                             "label": ", ".join(labels),
                             "witness": "yes" if any(g.get("detail") and g["verdict"] in ("VERIFIED", "REFUTED")
                                                     for g in groups) else "no",
                             "as printed": x[printed] if printed else as_printed[(x["id"], x["index"])]})
    sentences = len({(r["set"], r["id"]) for r in out_rows})
    return {"rows": json.dumps(out_rows), "readings": str(len(out_rows)), "sentences": str(sentences),
            "verified": str(sum(r["verdict"] == "VERIFIED" for r in out_rows)),
            "witness stored": str(sum(r["witness"] == "yes" for r in out_rows)),
            "decided as printed": str(sum(r["as printed"] in ("VERIFIED", "REFUTED") for r in out_rows))}


def _outside_stated_tex(o: dict | None = None) -> str:
    """outside_stated_table.tex: the rows of `outside_stated`, one per reading."""
    o = o or outside_stated()
    word = {"VERIFIED": "\\V", "REFUTED": "\\R", "UNKNOWN": "\\U", "NOT_REFUTED": "\\NR", "SPEC_ERROR": "spec error"}
    out = ["% generated from the stored verdict files by `paper_numbers.py --write-table`; do not edit"]
    for r in json.loads(o["rows"]):
        ident = _tex(r["id"]).replace("\\_", "\\_\\allowbreak{}")
        kinds = ", ".join("\\code{" + _tex(k).replace("\\_", "\\_\\allowbreak{}") + "}" for k in dict.fromkeys(r["kinds"]))
        kinds += " + an unformalised part" if r["unformalised"] else ""
        out.append(f"{r['set']} & \\code{{{ident}}} & {kinds} & {word[r['verdict']]} & {_tex(r['label'])} & "
                   f"{r['witness']} & {word[r['as printed']]} \\\\")
    return "\n".join(out + ["\\bottomrule"]) + "\n"


def printed_statements() -> dict:
    """The rows of the table of printed statements, from the frozen records: the exact scripts of outside set 2
    (run_v2.errata_confirmed, i.e. errata_checks.py: no checker runs), the stored verdicts of the held-out half and
    its stored erratum candidate. Also the counts the caption needs: how many REFUTED readings the blind readers'
    files hold in all three sets, and how many the development half has."""
    T = _tally()
    H, R2, R3 = (T._mod(n) for n in ("run_heldout", "run_v2", "run_v3"))
    checks = {c["id"]: c for c in R2.errata_confirmed().values()}
    v = json.loads((T.V1 / "heldout_verdicts.json").read_text())
    items = {"outside": {json.loads(l)["id"]: json.loads(l) for l in (T.V1 / "items.jsonl").read_text().splitlines()},
             "outside_v2": R2.items()}
    out = {"rows": str(len(PRINTED)),
           "confirmed by exact scripts, outside set 2": str(sum(c["confirmed"] for c in checks.values())),
           "script rows in the table": str(sum(i in checks for _, i, *_ in PRINTED))}
    refuted = [(r["id"], a["fields"]) for r in v["rows"] for a in r["readings"] if a["verdict"] == "REFUTED"]
    v2 = json.loads((T.V2 / "verdicts_new.json").read_text())["a1"]["readings"]
    v3 = R3.verdict_files()["NEW"]["a1"]["readings"]
    out["REFUTED readings of A1, held-out half"] = ", ".join(f"{i} ({', '.join(f)})" for i, f in refuted)
    out["REFUTED readings of A1, outside sets 2 and 3"] = str(sum(r["verdict"] == "REFUTED" for r in v2 + v3))
    e = v["erratum_candidate"]
    out["erratum candidate"] = f"{e['id']}: {e['A2_reading_verdict']}; {e['as_printed']['detail']}"
    out["erratum candidate, with the factor"] = e["with_dv_factor"]["claim_verdict"]
    out["contaminated sources of the held-out half"] = ", ".join(sorted(H.CONTAMINATED))
    for c in PRINTED_CLASSES:
        out[f"rows of the body's table: {c}"] = str(sum(_printed_class(st) == c for *_, st in PRINTED[:PRINTED_BODY]))
    # the two literal rows: the item file itself records the speed of the scalar case among the hypotheses (:08), or
    # points to that row (:09)
    out["literal rows: the item file records the scalar speed"] = str(
        any("(4.10)" in h["hypothesis"] for h in items["outside_v2"]["kurganov_tadmor_2000_central:08"]["hypotheses"])
        and "Same caveat on local speeds as item 08" in items["outside_v2"]["kurganov_tadmor_2000_central:09"]["justification"])
    for name, i, clause, _ in PRINTED:
        item = items[name][i]
        out[f"{i}: clause is in the item's sentence"] = str(_detex(clause) in item["sentence"])
        out[f"{i}: expected as frozen"] = f"{item['expected_alone']} / {item['expected_with_hypotheses']}"
        out[f"{i}: by"] = "script" if i in checks else "checker"
        out[f"{i}: source contaminated"] = str(item["source_id"] in H.CONTAMINATED or item["source_id"] in R2.CONTAMINATED)
    k8, k9, cs, ba, k6 = (checks[i] for _, i, *_ in PRINTED[:PRINTED_BODY])
    run9 = k9["runs"]["second order (eta_1 = 1/2), theta = 1"]
    out.update({"kt:06 lambda, max before, max after": f"2, {k6['max_before']}, {k6['max_after']}",
                "kt:08 lambda, within the CFL bound, max after": f"{k8['lambda']}, {k8['cfl_ok']}, {k8['max_after_endpoint_speeds']}",
                "kt:08 max after with the interval speeds": str(k8["max_after_interval_speeds"]),
                "kt:09 every run above 1": str(all(r["above_1"] for r in k9["runs"].values())),
                "kt:09 max after, second order, to four digits": f"{run9['decimal']:.4f}",
                "cockburn:06 beta_21, tv before, tv after": f"{cs['beta_21']}, {cs['tv_before']}, {cs['tv_after']}",
                "barsukow:03 sum kept, flux jump": f"{ba['sum_kept']}, {ba['flux_jump_at_b_1']}"})
    return out


def _printed_statements_tex(t: dict | None = None, heldout: bool = False) -> str:
    """printed_statements_table.tex (the rows of outside set 2, in the body) or, with `heldout`,
    printed_statements_heldout_table.tex (the two rows on contaminated sources of the held-out half, in the
    appendix): source id, the clause, the counterexample in one line, by what, status."""
    t = t or printed_statements()
    lam6, b6, a6 = t["kt:06 lambda, max before, max after"].split(", ")
    lam8, ok8, a8 = t["kt:08 lambda, within the CFL bound, max after"].split(", ")
    beta, tv0, tv1 = t["cockburn:06 beta_21, tv before, tv after"].split(", ")
    assert ok8 == "True" and t["kt:09 every run above 1"] == "True" and t["barsukow:03 sum kept, flux jump"].startswith("True")
    q = re.search(r"Q = (-?\d+)/(\d+) < 0 at \{'uL': '(\d+)', 'uR': '(\d+)'\}", t["erratum candidate"])
    assert q and t["erratum candidate, with the factor"] == "VERIFIED"
    assert t["REFUTED readings of A1, held-out half"] == f"{UNITS_ITEM} (alone)"
    cx = {
        "kurganov_tadmor_2000_central:06": f"$f(u) = u$, one cell at 1, the others at 0, $\\Delta t/\\Delta x = "
                                           f"{lam6}$: one step takes the maximum from {b6} to {a6}",
        "kurganov_tadmor_2000_central:08": f"$f(u) = u^3 - 3u$, cells at $-1$ then at $1$, $\\Delta t/\\Delta x = "
                                           f"{lam8}$, inside the CFL bound: one step takes the maximum to {a8}",
        "kurganov_tadmor_2000_central:09": "the same data and step, the source's Runge--Kutta schemes: the maximum "
                                           f"is above 1 (second order: {t['kt:09 max after, second order, to four digits']})",
        "cockburn_shu_2001_rkdg_review:06": f"a two-stage method with one coefficient ${beta}$, within every printed "
                                            f"condition: one step takes the total variation from {tv0} to {tv1}",
        "barsukow_uzh_notes:03": "a discontinuous $H$ that keeps every sum: its only flux form has a flux with a "
                                 "jump, which the source's definition excludes",
        UNITS_ITEM: "for $r = 3$ the claim of order 5 is refuted at critical points of order 2 ($f' = f'' = 0$)",
        "tadmor_2003_acta:17": f"for Burgers' equation and the entropy $u^2/2$, the interface $u_L = {q.group(3)}$, "
                               f"$u_R = {q.group(4)}$ produces entropy: $Q = {q.group(1)}/{q.group(2)} < 0$",
    }
    out = ["% generated from the frozen records by `paper_numbers.py --write-table`; do not edit"]
    rows = PRINTED[PRINTED_BODY:] if heldout else PRINTED[:PRINTED_BODY]
    for k, (_, i, clause, status) in enumerate(rows):
        end = "" if k == len(rows) - 1 else " \\addlinespace"
        assert t[f"{i}: by"] == ("checker" if heldout else "script")        # the captions say by what
        out.append(f"\\code{{{_tex(i).replace(chr(92) + '_', chr(92) + '_' + chr(92) + 'allowbreak{}')}}} & ``{clause}'' & {cx[i]} & "
                   f"{status} \\\\{end}")
    return "\n".join(out + ["\\bottomrule"]) + "\n"


# ---------------------------------------------------------------- pass 6: the faults the paper counts

FAULTS_MD = ROOT / "docs" / "FAULTS.md"
# Every row of the table of docs/FAULTS.md, by its date and the words its second cell starts with, and what this
# paper does with it. The classes are ours, read from the row's own cells. "told": one of the numbered faults of
# the trust section. "other part": a wrong verdict or headline of another part of the verifier, which the paper
# does not tell. "told: empty set" (pass 8b): the three rows of 2026-11-30 on a claim over an empty set, which the
# paper tells as ONE fault (one cause: a universal statement over a set the spec leaves empty, and no member asked
# for): the row of the family and the two rows of inputs of it that were written first. So the faults the paper
# numbers (`told`) are fewer than their rows (`told rows`). "no verdict" (2026-12-01): a row of inputs on which the
# checker gives no verdict at all (no answer in a time limit, or an exception that is no refusal), and no wrong
# verdict; the paper does not number it and it is not among the rest (a label, a line, a study, a count, the text).
# A row added to the document is in no class, and `known_faults` then raises.
ONE_FAULT = ("told: empty set",)        # the classes whose rows are one fault together
FAULT_ROWS = (
    ("2026-11-26", "The Lean statement for `el_equations`", "other part"),
    ("2026-11-26", "Lean's total functions", "other part"),
    ("2026-11-26", "The shock-speed study measured over", "study or count"),
    ("2026-11-27", "A claim verdict's label dropped the caveats", "label or assumption line"),
    ("2026-11-28", "A `MALFORMED` finding did not make the report", "other part"),
    ("2026-11-28", "Verdicts that use DE440-derived data", "label or assumption line"),
    ("2026-11-29", "mpmath 1.4.1 `iv.exp` and `iv.log`", "told: another tool"),
    ("2026-11-29", "The label of an unreplayed exact verdict", "label or assumption line"),
    ("2026-11-29", "A spec that divides by an identically zero expression", "told: scheme checks"),
    ("2026-11-29", "A spec that divides by something that vanishes at some states", "told: scheme checks"),
    ("2026-11-29", "A PDE flux equal to the shallow-water flux only after cancelling", "study or count"),
    ("2026-11-29", "The TV-search candidate list yielded one state twice", "study or count"),
    ("2026-11-29", "This text said superbee's TVD theorem", "documentation"),
    ("2026-11-29", "This text called the ENO jump bound", "documentation"),
    ("2026-11-29", "Benchmark descriptions let", "documentation"),
    ("2026-11-30", "The claim-kinds table said a gloss", "documentation"),
    ("2026-11-30", "The front page said", "documentation"),
    ("2026-11-30", "The FTCS paragraph said", "documentation"),
    ("2026-11-30", "In a batch file (`lean_backend.check_batch`)", "told: Lean path"),
    ("2026-11-30", "The amplification form of `stated_identity`", "told: scheme checks"),
    ("2026-11-30", "The scheme checker does not refuse `claims.positive_cfl`", "told: empty set"),
    ("2026-11-30", "The cell-average checker took `reconstruction.hypotheses`", "told: empty set"),
    ("2026-11-30", "The empty-set family", "told: empty set"),
    ("2026-11-30", "`selects_entropy_solution_semidiscrete` takes", "label or assumption line"),
    ("2026-11-30", "Short inputs on which the checker gives no verdict", "no verdict"),
    ("2026-12-01", "An exception instead of a verdict on an input of the empty-set family", "no verdict"),
    ("2026-12-01", "A lost refutation: `checks.positivity`", "lost refutation"),
    ("2026-12-01", "A lost refutation, of the same cause as the row above", "lost refutation"),
    ("2026-12-01", "A lost refutation, of the same cause: `linear.negative_coefficient`", "lost refutation"),
    ("2026-12-01", "Our test harness, not the checker", "test harness"),
    ("2026-12-01", "A format document and the checker disagree", "documentation"),
    # a fault of our own benchmark code, like the row of the differential test above: the class "test harness" is
    # the class of rows on our code and not the checker's, and it is not among the told faults
    ("2026-12-01", "Our scorer, not the checker", "test harness"),
    # the same scorer checked a frozen pin against the layer-B table of main, not of its pin: our code again
    ("2026-12-02", "Our scorer, not the checker", "test harness"),
    # soundness end to end: the pipeline of the later readings (routing, spec relations, scorer), not one check
    ("2026-12-02", "Soundness end to end, not of one check", "test harness"),
    # a wrong verdict of the scheme checks (REFUTED on an '=' a JSON decimal states), latent (no recorded verdict
    # went through it): fault 7 of the trust section
    ("2026-12-02", "A checker fault, a binary float for a printed decimal", "told: scheme checks"),
    # our benchmark code again: the round 6 environment comparison checked packages, not interpreters (no verdict of
    # the checker involved; the probe rerun agreed on all 23 claims)
    ("2026-12-08", "Our environment comparison, not the checker", "test harness"),
    # a false VERIFIED-UNDER (and labels not true over their region) of the Julia source reader's A4, found by our own
    # toys, fixed by refusing (amendment 20261211T165642Z): fault 8 of the trust section, in the checking itself
    ("2026-12-11", "A fault of the Julia source reader under development", "told: Julia reader"),
    # a second false VERIFIED-UNDER of the same step: statements before the switch that read_helper could not read
    # were skipped and the rest certified (toys Z2, Z4-Z7), found by our own toys, fixed by refusing (the allowlist,
    # amendment 20261211T201116Z): fault 9 of the trust section
    ("2026-12-11", "A second fault of the Julia source reader under development", "told: Julia reader"),
    # a false VERIFIED of the same reader's A2: an Integer index parameter rebound in the body was read as index 1
    # (toys B1-B6, B9-B11, B13-B15), found by our own toys, fixed by refusing (A2 condition (viii), amendment
    # 20261211T212426Z), a denylist inside A2; the same hole outside A2 (toys R1-R17 of the ix entry, 15 wrong
    # verdicts, one a false REFUTED) fixed by the reader-wide allowlist IX (amendment 20261212T012511Z): fault 10
    # of the trust section
    ("2026-12-11", "A third fault of the Julia source reader under development", "told: Julia reader"),
    # a false VERIFIED of the same reader's method resolution: a function's only method was read where Julia has no
    # method for the claim's types (toys K1, S1, S2), found by our own toys, fixed by refusing (A6 single_method,
    # amendment 20261211T223154Z): fault 11 of the trust section
    ("2026-12-11", "A fourth fault of the Julia source reader under development", "told: Julia reader"),
    # false VERIFIED / VERIFIED-UNDER of the same reader where Julia dispatches, types or loads code differently from
    # what it read (dispatch types at helper / constructor / key resolution, skipped type annotations, package code
    # never read), found by our fifth-fault sweep (17 of 53 toys in each stack) and by A7's STEP 2 on three a4v
    # toys, fixed by refusing by default (amendment A7, entry 20261212T035122Z): fault 12 of the trust section
    ("2026-12-12", "A fifth fault of the Julia source reader under development", "told: Julia reader"),
    # our benchmark code again: the false-verdict rule of the reader's toy sweeps (run_toys_f5 / run_toys_ix) left a
    # toy whose Julia driver died or timed out unscored; no record held such a label, no count moved (correction
    # 20261212T083000Z)
    ("2026-12-12", "Our scorer, not the checker", "test harness"),
    # our record again: round 2's generated cases (r2A-r2C) were never stored, so J0 could not run any of its 963 cases
    # with a yes (all 'not materialisable'), the scorer hole's family; fixed by round 2, stored (out/r2_stored/)
    ("2026-12-12", "Our record, not the reader", "test harness"),
    # our harness again: J0 run 1's Julia depot lacked MuladdMacro, so 34 yes verdicts were refused for the
    # environment alone; all 34 pass after the fix (correction 20261212T101500Z), and no J0 count includes them
    ("2026-12-12", "Our harness, not the reader", "test harness"),
    # our harness again: J0's driver calls the flux with orientation 1, so the 33 normal-direction Burgers cases of
    # round 2, stored have no matching method: untested by J0, not failed; fixed for round 2, stored by J0b, which
    # calls the normal-direction form and keeps all 33 (RECORD 20261212T172939Z)
    ("2026-12-12", "Our J0 driver, not the reader", "test harness"),
    # our report code: J0's own_ec labelled a run "not EC" on a NaN at the equal pairs a VERIFIED-UNDER excludes, so
    # two kept yeses (blind1 B32, c3 lm_bad_21) were listed as not EC; a report label only, no J0 verdict moved
    # (amendment 20261213T102727Z, RECORD 20261213T103818Z)
    ("2026-12-13", "Our J0 report, not the reader", "test harness"),
)


def _json_dicts(value):
    if isinstance(value, dict):
        yield value
        for x in value.values():
            yield from _json_dicts(x)
    elif isinstance(value, list):
        for x in value:
            yield from _json_dicts(x)


def _expr_kinds(e):
    yield e.kind
    for a in e.args:
        yield from _expr_kinds(a)


def amendments() -> dict:
    """The development rerun and the amendments of 2026-12-02 (READING_POLICY_PREREG.md, section 11), read from the
    generated pages: RESULTS_dev.md (the rerun as printed), RESULTS_dev_amended.md (under (a)-(d)), d-rule-cost.md
    (what rule (d) would have removed from earlier runs), RESULTS_special_unscored.md (the special-case column under
    (e), with its generated labels), the set-4 verdict files with the items' expected values (set 4's special-case
    column by verdict), and the outside rounds' companion page through benchmark/outside_special_unscored.py.
    Development, not a result, for everything at the development pin. Nothing here runs a checker."""
    from collections import Counter
    out = {}
    dev = (LATER / "RESULTS_dev.md").read_text()
    rows = re.findall(r"^\| set (\d) \| (r\d)[^|]* \| (\d+) / (\d+) \| [^|]+ \| [^|]+ \| (\d+) / (\d+) \| (\d+) \| (\d+) \|",
                      dev, re.M)
    assert len(rows) == 4, rows
    fields = {s: int(n) for s, _, _, n, *_ in rows}
    out["set 3 fields"], out["set 4 fields"] = str(fields["3"]), str(fields["4"])
    out["fields"] = str(fields["3"] + fields["4"])
    out["readings"] = str(2 * (fields["3"] + fields["4"]))           # one reading per pipeline per field
    decided = sum(int(d) for _, _, d, *_ in rows)
    endpoint = sum(int(r[4]) for r in rows)
    out["decided"], out["wrong"] = str(decided), str(sum(int(r[7]) for r in rows))
    out["match"] = str(sum(int(r[6]) for r in rows))
    out["decided, expected UNSURE"] = str(decided - endpoint)
    assert (out["decided"], out["wrong"], out["match"], out["decided, expected UNSURE"]) == ("6", "5", "0", "1")
    amended = (LATER / "RESULTS_dev_amended.md").read_text()
    rows = re.findall(r"^\| set (\d) \| (\d+) / (\d+) \| [^|]+ \| [^|]+ \| [^|]+ \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|$",
                      amended, re.M)
    assert len(rows) == 2 and {s: int(n) for s, _, n, *_ in rows} == fields, rows
    out["amended: decided"] = str(sum(int(r[1]) for r in rows))
    out["amended: r1 alone"] = str(sum(int(r[5]) for r in rows))
    out["amended: r2 alone"] = str(sum(int(r[6]) for r in rows))
    out["amended: readings decided"] = str(int(out["amended: r1 alone"]) + int(out["amended: r2 alone"]))
    six = re.findall(r"^\| set \d \| r\d \| `[^`]+` \| (alone|with_hypotheses) \| (TRUE|FALSE|UNSURE) \| (VERIFIED|REFUTED) \|",
                     amended, re.M)
    assert len(six) == int(out["decided"]), six
    out["six: VERIFIED on FALSE"] = str(sum(e == "FALSE" and v == "VERIFIED" for _, e, v in six))
    out["(d) did not bind"] = str("none: after (a)-(c) no pipeline decides a field on its own" in amended)
    # rule (d), STRICT, on the earlier runs where both pipelines existed (d-rule-cost.md's table)
    cost = (LATER / "d-rule-cost.md").read_text()
    both = ("set 4, on a special case", "dev set 3, on a special case", "dev set 4, on a special case",
            "outside v1 held-out, A2 subset", "outside v2, A2 subset", "outside v3, A2 subset")
    table = {r[0]: (int(r[1]), int(r[2])) for r in re.findall(
        r"^\| ([^|]+?) \| STRICT \| [^|]+ \| [^|]+ \| [^|]+ \| (\d+) \| (\d+) \| \d+ \| [^|]+ \| \d+ \|$", cost, re.M)}
    assert set(both) <= set(table), table
    wrong = sum(table[r][0] for r in both)
    right = sum(table[r][1] for r in both)
    out["(d) removes: right"], out["(d) removes: wrong"] = str(right), str(wrong)
    plain = [r for r in both if "special case" not in r]
    out["(d) removes, no special rows: right"] = str(sum(table[r][1] for r in plain))
    out["(d) removes, no special rows: wrong"] = str(sum(table[r][0] for r in plain))
    out["(d) removes, no special rows: runs"] = str(sum(table[r] != (0, 0) for r in plain))
    assert (right, wrong, out["(d) removes, no special rows: right"], out["(d) removes, no special rows: wrong"]) == (
        6, 4, "4", "2") and table["outside v2, A2 subset"] == (2, 4)
    # (e): the generated labels of RESULTS_special_unscored.md
    su = (LATER / "RESULTS_special_unscored.md").read_text()
    lab = {(run, r, i, f): l for run, r, i, f, l in re.findall(
        r"^\| (set 4|dev set 3|dev set 4) \| (r\d) \| `([^`]+)` \| (alone|with_hypotheses) \| ([^|]+) \|$", su, re.M)}
    out["label: dev shu_am257_notes:08"] = lab["dev set 3", "r2", "shu_am257_notes:08", "alone"]
    assert all(lab["dev set 3", r, "shu_am257_notes:08", f] == out["label: dev shu_am257_notes:08"]
               for r in ("r1", "r2") for f in FIELDS_)
    out["label: set 4 r2 spiteri_ruuth_2002_ssp:05"] = lab["set 4", "r2", "spiteri_ruuth_2002_ssp:05", "alone"]
    out["label: set 4 r1 chandrashekar_2019_dg_notes:03"] = lab["set 4", "r1", "chandrashekar_2019_dg_notes:03",
                                                                "with_hypotheses"]
    # set 4's special-case column by verdict, over the fields with an expected value TRUE or FALSE (the fields the
    # recorded page scored), and over every field
    items = {json.loads(l)["id"]: json.loads(l) for l in (ROOT / "benchmark/outside_v4/items.jsonl").read_text().splitlines() if l.strip()}
    for r in ("r1", "r2"):
        v = json.loads((LATER / f"verdicts_v4_{r}.json").read_text())
        sp = [(f, items[f["id"]][f"expected_{f['field']}"]) for f in v["fields"] if f["special"] in ("VERIFIED", "REFUTED")]
        scored = Counter(f["special"] for f, e in sp if e in ("TRUE", "FALSE"))
        out[f"set 4 {r}: special VERIFIED"], out[f"set 4 {r}: special REFUTED"] = str(scored["VERIFIED"]), str(scored["REFUTED"])
        alls = Counter(f["special"] for f, _ in sp)
        out[f"set 4 {r}: special, all fields"] = ", ".join(f"{k} {alls[k]}" for k in ("VERIFIED", "REFUTED") if alls[k])
    # the outside rounds (the funnel's rows, by verdict) and the followed sentence of outside set 2
    held_clean, held_all, v2, v3, devrow = _funnel_rows()
    for name, row in (("held-out all", held_all), ("held-out clean", held_clean), ("set 2", v2), ("set 3", v3),
                      ("development half", devrow)):
        out[f"{name}: special VERIFIED"] = str(row[8]["VERIFIED fields"])
        out[f"{name}: special REFUTED"] = str(row[8]["REFUTED fields"])
    S = _special_unscored_outside()
    v2key = next(k for k in S if k[:2] == ("v2", "heldout") and k[2] == _v2().NEW and k[3:] == ("P", "all"))
    ex = S[v2key]["labels"]
    assert ex["barsukow_uzh_notes:13", "alone"] == ex["barsukow_uzh_notes:13", "with_hypotheses"]
    out["label: set 2 barsukow_uzh_notes:13"] = ex["barsukow_uzh_notes:13", "alone"][0]
    return out


DEVRERUN_SIX_FILE = HERE / "devrerun_six_table.tex"
_CAUSE = {"SPEC": "spec", "SPEC + ROUTING": "spec, routing", "SPEC + LABELLING GAP": "spec, labelling gap"}


def _devrerun_six() -> list:
    """The six fields the development rerun decided as printed, one row each: set, item, field, pipeline, verdict as
    printed, expected value (RESULTS_dev_amended.md, its table of the six), the cause class one automated session
    gave it (docs/dev-rerun-wrong-fields.md, a judgement) and the amendment that removes it (the mechanism lines of
    RESULTS_dev_amended.md: the first of (a)-(c) named; (d) removes each as well). Development, not a result."""
    amended = (LATER / "RESULTS_dev_amended.md").read_text()
    six = re.findall(r"^\| set (\d) \| (r\d) \| `([^`]+)` \| (alone|with_hypotheses) \| (TRUE|FALSE|UNSURE) \| "
                     r"(VERIFIED|REFUTED) \|", amended, re.M)
    mech = {(s, r, i, f): (a, "(d) as well" in rest) for s, r, i, f, a, rest in re.findall(
        r"^- set (\d) (r\d) `([^`]+)` (alone|with_hypotheses) \(expected [A-Z]+\): removed by \(([abc])\)(.*)$",
        amended, re.M)}
    doc = (ROOT / "docs" / "dev-rerun-wrong-fields.md").read_text()
    cls = {(i, f, s): c for i, f, s, c in re.findall(
        r"^\| \d \| `([^`]+)` (alone|with_hypotheses) \(set (\d), r\d\) \| [A-Z]+ / [A-Z]+ \| ([A-Z +]+?) \|", doc, re.M)}
    assert len(six) == 6 and len(mech) == 6 and len(cls) == 6, (six, mech, cls)
    rows = []
    for s, r, i, f, e, v in six:
        a, also = mech[s, r, i, f]
        assert also, (s, r, i, f)                 # (d) removes each of the six as well
        rows.append({"set": s, "pipeline": r, "item": i, "field": f, "expected": e, "verdict": v,
                     "cause": cls[i, f, s], "removed by": a})
    return rows


def _devrerun_six_tex(rows: list | None = None) -> str:
    rows = _devrerun_six() if rows is None else rows
    VT = {"VERIFIED": "\\V", "REFUTED": "\\R"}
    FT = {"alone": "alone", "with_hypotheses": "with hyp."}
    out = ["% generated from benchmark/later_readings/RESULTS_dev_amended.md and docs/dev-rerun-wrong-fields.md by "
           "`paper_numbers.py --write-table`; do not edit",
           "\\setlength{\\tabcolsep}{4pt}",
           "\\begin{tabular}{@{}llllll>{\\raggedright\\arraybackslash}p{1.7cm}>{\\raggedright\\arraybackslash}p{1.3cm}@{}}",
           "\\toprule",
           "Set & Sentence & Field & Pipeline & Verdict & Expected & Cause & Removed by \\\\", "\\midrule"]
    out += [f"{x['set']} & \\code{{{_tex(x['item'])}}} & {FT[x['field']]} & {x['pipeline']} & {VT[x['verdict']]}{{}} & "
            f"{x['expected']} & {_CAUSE[x['cause']]} & ({x['removed by']}) \\\\" for x in rows]
    return "\n".join(out + ["\\bottomrule", "\\end{tabular}"]) + "\n"


CROSSCHECK = ROOT / "benchmark" / "crosscheck_rk"
TYPO_ITEM = "so/ssprk33_d12w_typo/p3"     # the required typo case: SSPRK33 with integers written '1.0' / '0.0'


def crosscheck_rk() -> dict:
    """The cross-check of the box order kernel against a second method (DEVELOPMENT, NOT A RESULT), read from its
    generated page benchmark/crosscheck_rk/RESULTS.md and checked against the numbers.json the page is generated
    from. Nothing here runs a checker."""
    page = (CROSSCHECK / "RESULTS.md").read_text()
    nj = json.loads((CROSSCHECK / "numbers.json").read_text())
    one = lambda pat: re.search(pat, page, re.M).groups()
    out = {}
    out["items"], = one(r"Items: `items\.jsonl` \((\d+) items")
    out["disagreements"], = one(r"Disagreements where both checkers decide: \*\*(\d+)\*\*")
    out["key misses"], = one(r"Key misses \([^)]*\): (\d+)\.")
    out["keyed items"], = one(r"^Items with a key: (\d+)")
    out["ours UNKNOWN on keyed"], out["second UNKNOWN on keyed"] = one(
        r"UNKNOWN on a keyed item \(not a miss, but reach\): ours (\d+), second (\d+)")
    out["ours only: VERIFIED"], out["ours only: REFUTED"] = one(r"^\| ours decides, second UNKNOWN \| (\d+) \| (\d+) \|$")
    out["second only: VERIFIED"], out["second only: REFUTED"] = one(r"^\| second decides, ours UNKNOWN \| (\d+) \| (\d+) \|$")
    out["ours UNKNOWN"], = one(r"^\| UNKNOWN \| (\d+) \|$")            # the labels table
    sens = {s: (ch, o, sc, d) for s, _, ch, o, sc, d in re.findall(
        r"^\| (4|10) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|$", page, re.M)}
    for s in ("4", "10"):
        (out[f"S={s}: typed input changed"], out[f"S={s}: ours flips"], out[f"S={s}: second flips"],
         out[f"S={s}: disagreements"]) = sens[s]
    typo = re.search(rf"^\| `{re.escape(TYPO_ITEM)}` \| (\w+) \| [\d.]+ \| (\w+) \|", page, re.M).groups()
    out["typo: ours"], out["typo: second"] = typo
    out["typo note on the page"] = str(f"The required item `{TYPO_ITEM}`" in page and "is REFUTED by both checkers on "
                                       "the typed input" in page)
    # the run before the exact-witness step (previous_run.json, also on the page): its 'second decides, ours UNKNOWN'
    # items all moved ours UNKNOWN -> VERIFIED by an exact witness, and no other verdict of either checker moved
    prev = json.loads((CROSSCHECK / "previous_run.json").read_text())
    assert prev == nj["previous_run"], "previous_run.json is not the one numbers.json was generated with"
    first_only = sorted(prev["previous_second_decides_ours_unknown"])
    moved, = one(r"ours UNKNOWN->VERIFIED: (\d+)\. VERIFIED <-> REFUTED moves: 0\.$")
    page_moves = re.findall(r"^\| `([^`]+)` \| UNKNOWN \| VERIFIED \|$", page, re.M)
    assert int(moved) == len(first_only) == len(page_moves) and sorted(page_moves) == first_only, (moved, page_moves)
    assert prev["kinds"] == {"ours UNKNOWN->VERIFIED": len(first_only)} and not prev["decided_flips"], prev["kinds"]
    assert sorted(c["id"] for c in prev["changes"]) == first_only, "a verdict moved outside the first run's one-sided items"
    rows = {r["id"]: r for r in map(json.loads, (CROSSCHECK / "results_S6.jsonl").read_text().splitlines()) if r}
    assert all(rows[i]["ours"]["verdict"] == "VERIFIED" and rows[i]["ours"]["method"] == "exact witness"
               for i in first_only), "a first-run one-sided item is not VERIFIED by an exact witness"
    out["first run: second only: VERIFIED"] = str(len(first_only))
    # the step on the page: witness / Krawczyk VERIFIEDs on boxes, the bound and how often it was hit
    w = nj["witness"]
    out["witness: verified"], out["Krawczyk: verified"] = one(
        r"^Our box VERIFIEDs by certificate kind: Krawczyk: (\d+), exact witness: (\d+)\.")[::-1]
    out["witness: bound hit"], = one(r"^\| the bound of \d+ points reached without a witness \| (\d+) \|$")
    out["witness: bound"], = one(r"at most MAX_WITNESS_POINTS = (\d+);")
    from physverify import rk_box
    assert (int(out["witness: verified"]), int(out["Krawczyk: verified"]), int(out["witness: bound hit"]),
            int(out["witness: bound"])) == (w["box_verified_by"]["exact witness"], w["box_verified_by"]["Krawczyk"],
                                            w["bound_hit"], w["bound"]) and w["bound"] == rk_box.MAX_WITNESS_POINTS, w
    # ours UNKNOWN: every one is a bound hit; Gill (structural entries exact: no square system for Krawczyk) and the
    # two printings of SSPRK(5,4) at order 4 (Krawczyk's linearization needs a shift outside the box)
    unk = sorted(i for i, r in rows.items() if r["ours"]["verdict"] == "UNKNOWN")
    assert len(unk) == int(out["ours UNKNOWN"]) and unk == sorted(w["bound_hit_then_unknown"]), unk
    gill = [i for i in unk if i.startswith("gill/")]
    ssp54 = [i for i in unk if i.startswith("so/ssprk54_")]
    assert sorted(gill + ssp54) == unk and all(i.endswith("/ii/p4") for i in gill), unk
    assert sorted(ssp54) == ["so/ssprk54_printed/p4", "so/ssprk54_stored/p4"], ssp54
    bound_txt = f"no exact witness among {w['bound']} candidate points (bound MAX_WITNESS_POINTS = {w['bound']} reached)"
    assert all(bound_txt in rows[i]["ours"]["reason"] and rows[i]["ours"]["witness_search"]["bound_hit"] for i in unk)
    gill_why = {"gill/r6/ii/p4": "than conditions that involve them (8): no square system to certify",
                "gill/r10/ii/p4": "Krawczyk failed for all tried free sets",
                "gill/r15/ii/p4": "the conditions linearized at the printed values need max |u| = 12.288 > 1"}
    assert sorted(gill) == sorted(gill_why) and all(gill_why[i] in rows[i]["ours"]["reason"] for i in gill), gill
    assert all("the conditions linearized at the printed values need max |u| = 1.351 > 1" in rows[i]["ours"]["reason"]
               for i in ssp54), ssp54
    out["ours UNKNOWN: Gill"] = str(len(gill))
    # the second checker on the printed SSPRK(5,4) at order 4: its wall time against run.py's limit
    out["second: timeout"], = re.search(r"^SECOND_TIMEOUT = (\d+)\b", (CROSSCHECK / "run.py").read_text(), re.M).groups()
    sp = rows["so/ssprk54_printed/p4"]["second"]
    assert sp["verdict"] == "UNKNOWN" and sp["seconds"] < int(out["second: timeout"]), sp
    assert rows["so/ssprk54_stored/p4"]["second"]["verdict"] == "TIMEOUT"
    out["second: printed SSPRK(5,4) p4 seconds"] = f"{sp['seconds']:.1f}"
    assert f"| `so/ssprk54_printed/p4` | UNKNOWN | 5.977 | UNKNOWN | {sp['seconds']} |" in page
    # the paper says the second checker now decides no item that ours leaves UNKNOWN (no key: the count is 0)
    assert out["second only: VERIFIED"] == out["second only: REFUTED"] == "0", out
    out["ours only: items"] = ", ".join(nj["ours_decides_second_unknown"]["VERIFIED"] + nj["ours_decides_second_unknown"]["REFUTED"])
    # the page and the numbers it was generated from agree
    k = nj["keyed"]
    assert (int(out["items"]), int(out["disagreements"]), int(out["keyed items"])) == (
        nj["n_items"], len(nj["disagreements"]), k["items"]), out
    assert int(out["key misses"]) == k["items"] - k["ours"].get("match", 0) - k["ours"].get("UNKNOWN", 0) == \
        k["items"] - k["second"].get("match", 0) - k["second"].get("UNKNOWN", 0), out
    assert (int(out["ours UNKNOWN on keyed"]), int(out["second UNKNOWN on keyed"])) == (
        k["ours"].get("UNKNOWN", 0), k["second"].get("UNKNOWN", 0))
    for side, key in (("ours only", "ours_decides_second_unknown"), ("second only", "second_decides_ours_unknown")):
        assert all(int(out[f"{side}: {v}"]) == len(nj[key][v]) for v in ("VERIFIED", "REFUTED")), side
    for s in ("4", "10"):
        n = nj["sensitivity"][s]
        assert (int(out[f"S={s}: typed input changed"]), int(out[f"S={s}: ours flips"]), int(out[f"S={s}: second flips"]),
                int(out[f"S={s}: disagreements"])) == (n["typed_input_changed"], n["ours_flips"], n["second_flips"],
                                                        len(n["disagreements"])), s
    assert int(out["ours UNKNOWN"]) == nj["labels"]["UNKNOWN"]
    # the labels the cross-check prints that the agreed list does not have (from our verdict on the typed input)
    out["label: refuted exact"] = "REFUTED (exact as written)"
    out["label: refuted box"] = ("REFUTED for every method in the box (box per entry: width classes, per item)")
    assert all(out[f"label: {x}"] in nj["labels"] for x in ("refuted exact", "refuted box"))
    out.update(_crosscheck_counts(page, rows, first_only, out))
    out.update(_crosscheck_example(rows, first_only))
    return out


XC_EXAMPLE = "rk4/r6/ii/p4"     # the witness example: classical RK4, 6 places, the entries of A written exactly


def _crosscheck_counts(page: str, rows: dict, first_only: list, out: dict) -> dict:
    """The denominators of the cross-check paragraph, counted from results_S6.jsonl and checked against the page:
    items exact as written / with a box entry; of the box items, the order claims (VERIFIED by witness or Krawczyk,
    REFUTED, UNKNOWN) and the SSP-coefficient claims our kernel does not decide on a box (KERNEL-REACH); where the
    items of the exact-witness step ended; the first run's one-sided items against the Krawczyk VERIFIEDs; the keyed
    UNKNOWNs of both checkers; what a timeout of the second checker is recorded as."""
    from collections import Counter
    one = lambda pat: re.search(pat, page, re.M).groups()
    kind = lambda r: (r["ours"]["verdict"], r["ours"].get("method"))
    box = {i: r for i, r in rows.items() if r["max_half_width"] != "0"}
    exact = {i: r for i, r in rows.items() if r["max_half_width"] == "0"}
    reach = [i for i, r in box.items() if r["ours"]["verdict"] == "KERNEL-REACH"]
    assert all(r["ours"]["verdict"] != "KERNEL-REACH" for r in exact.values())
    order_box = {i: r for i, r in box.items() if i not in reach}
    c = Counter(kind(r) for r in order_box.values())
    assert set(c) == {("VERIFIED", "exact witness"), ("VERIFIED", "Krawczyk"), ("REFUTED", None), ("UNKNOWN", None)}, c
    assert (c["VERIFIED", "exact witness"], c["VERIFIED", "Krawczyk"], c["UNKNOWN", None]) == (
        int(out["witness: verified"]), int(out["Krawczyk: verified"]), int(out["ours UNKNOWN"])), c
    lab = lambda name: int(one(rf"^\| {re.escape(name)} \| (\d+) \|$")[0])
    assert len(exact) == lab("VERIFIED (exact as written)") + lab("REFUTED (exact as written)")
    assert len(reach) == lab("KERNEL-REACH") and c["REFUTED", None] == lab(out["label: refuted box"])
    # the step: ran on a box with no condition excluded; found a witness, ran out of candidates below the bound, or
    # reached the bound; each item that did not find a witness then went to Krawczyk (VERIFIED) or stayed UNKNOWN
    ran = {i: r for i, r in rows.items() if r["ours"].get("witness_search")}
    ws = lambda i: ran[i]["ours"]["witness_search"]
    found = [i for i in ran if ws(i)["found"]]
    hit = [i for i in ran if ws(i)["bound_hit"]]
    exhausted = [i for i in ran if not ws(i)["found"] and not ws(i)["bound_hit"]]
    assert set(ran) <= set(order_box) and len(found) + len(hit) + len(exhausted) == len(ran)
    assert all(kind(ran[i]) == ("VERIFIED", "exact witness") for i in found)
    assert all(kind(ran[i]) == ("VERIFIED", "Krawczyk") for i in exhausted)
    hit_k = [i for i in hit if kind(ran[i]) == ("VERIFIED", "Krawczyk")]
    hit_u = [i for i in hit if kind(ran[i]) == ("UNKNOWN", None)]
    assert len(hit_k) + len(hit_u) == len(hit) and len(hit_k) + len(exhausted) == int(out["Krawczyk: verified"])
    assert (len(ran), len(found), len(hit), len(hit_k), len(hit_u)) == tuple(int(one(rf"^\| {re.escape(t)} \| (\d+) \|$")[0])
        for t in ("the step ran (a box, no condition excluded)", "a witness found",
                  f"the bound of {out['witness: bound']} points reached without a witness",
                  "... of which Krawczyk then VERIFIED", "... of which UNKNOWN"))
    # the two counts of 13: the first run's one-sided items (all VERIFIED by a witness now) and the Krawczyk VERIFIEDs
    krawczyk = [i for i, r in rows.items() if kind(r) == ("VERIFIED", "Krawczyk")]
    overlap = set(first_only) & set(krawczyk)
    # the keyed UNKNOWNs: ours and the second checker's, and whether they are the same items
    keyed = {i: r for i, r in rows.items() if r.get("key")}
    ku_ours = sorted(i for i, r in keyed.items() if r["ours"]["verdict"] == "UNKNOWN")
    ku_second = sorted(i for i, r in keyed.items() if r["second"]["verdict"] == "UNKNOWN")
    assert (len(ku_ours), len(ku_second)) == (int(out["ours UNKNOWN on keyed"]), int(out["second UNKNOWN on keyed"]))
    # Gill at 6 places has no key: one entry has fewer than S = 6 significant digits, so it is exact (typed_entry),
    # and Gill's exact value is not that decimal
    from physverify.typed_entry import typed_entry
    assert rows["gill/r6/ii/p4"]["key"] is None
    raw = next(it for it in map(json.loads, (CROSSCHECK / "items.jsonl").read_text().splitlines())
               if it["id"] == "gill/r6/ii/p4")["raw"]
    short = [s for s in [x for row in raw["A"] for x in row] + raw["b"] if "." in s and typed_entry(s, 6)[0] == "exact"]
    assert len(short) == 1, short
    short_txt, = short
    # a timeout of the second checker: run.py records TIMEOUT, its own row on the page (never folded into UNKNOWN);
    # SSPRK(5,4) has no key, so a timeout there moves no disagreement and no key count
    run_py = (CROSSCHECK / "run.py").read_text()
    assert '"verdict": "TIMEOUT"' in run_py and "| UNKNOWN / TIMEOUT | 1 |" in page
    assert "Rows outside the 3x3 (never folded into UNKNOWN)" in page
    assert all(rows[i]["key"] is None for i in rows if i.startswith("so/ssprk54_"))
    return {"exact items": str(len(exact)), "box items": str(len(box)), "box: order claims": str(len(order_box)),
            "box: SSP claims (KERNEL-REACH)": str(len(reach)),
            "box: VERIFIED": str(c["VERIFIED", "exact witness"] + c["VERIFIED", "Krawczyk"]),
            "box: REFUTED": str(c["REFUTED", None]),
            "step: ran": str(len(ran)), "step: candidates exhausted": str(len(exhausted)),
            "step: bound hit, then Krawczyk": str(len(hit_k)), "step: bound hit, then UNKNOWN": str(len(hit_u)),
            "first run one-sided and Krawczyk: overlap": str(len(overlap)),
            "keyed UNKNOWN: same items": str(ku_ours == ku_second), "keyed UNKNOWN: items": ", ".join(ku_ours),
            "Gill at 6 places: the exact short entry": short_txt}


def _crosscheck_example(rows: dict, first_only: list) -> dict:
    """The witness example of the paragraph, from XC_EXAMPLE's record: the printed b (each a half-ulp box under
    S = 6), the witness the step found (its first candidate point), the box of one entry and the rational in it;
    the witness's order conditions are re-evaluated exactly here (rk_box.order on the exact witness tableau)."""
    from physverify import rk_box
    from physverify.typed_entry import typed_entry
    r = rows[XC_EXAMPLE]
    p = r["ours"]["reason"]
    order_p = int(re.search(r"has order (\d+)", p)[1])
    assert XC_EXAMPLE in first_only and r["key"] == "VERIFIED" and r["ours"]["method"] == "exact witness"
    assert r["ours"]["witness_search"]["points_tried"] == 1 and r["second"]["verdict"] == "VERIFIED"
    wit = {k: Fraction(v) for k, v in re.findall(r"(b\[\d+\]) = (\d+/\d+)", p)}
    b = r["typed"]["b"]
    assert len(wit) == len(b) and all(rk_box.entry(x)[1] == 0 for row in r["typed"]["A"] for x in row)
    places = set()
    for k, s in enumerate(b, 1):
        v, h = rk_box.entry(s)
        w = wit[f"b[{k}]"]
        assert h > 0 and v - h <= w <= v + h, (s, w)
        assert typed_entry(s, 6) == ("box", v - h, v + h), s       # >= S = 6 significant digits: a box, not exact
        places.add(len(s.split(".")[1]))
    point = {"A": r["typed"]["A"], "b": [str(wit[f"b[{k}]"]) for k in range(1, len(b) + 1)]}
    v = rk_box.order({"butcher": point}, order_p)
    assert v["verdict"] == "VERIFIED" and v["exact"], v
    k = max(range(len(b)), key=lambda i: wit[f"b[{i + 1}]"])     # the largest entry: 0.333333 -> 1/3
    lo, hi = (rk_box.entry(b[k])[0] - rk_box.entry(b[k])[1], rk_box.entry(b[k])[0] + rk_box.entry(b[k])[1])
    dec = lambda x: f"{x.numerator / x.denominator:.{len(b[k].split('.')[1]) + 1}f}"
    assert Fraction(dec(lo)) == lo and Fraction(dec(hi)) == hi
    places, = places
    return {"example: item": XC_EXAMPLE, "example: places": str(places), "example: order": str(order_p),
            "example: b": ", ".join(b), "example: witness": ", ".join(point["b"]),
            "example: entry": b[k], "example: entry lo": dec(lo), "example: entry hi": dec(hi),
            "example: entry witness": point["b"][k], "example: conditions": str(len(rk_box.trees(order_p)))}


XC_UNKNOWN_FILE = HERE / "xc_unknown_table.tex"
# why no Krawczyk certificate closed an item, read from the last clause of our kernel's reason (after the witness
# search reached its bound); every UNKNOWN must match exactly one of these
_XC_WHY = (
    (r"fewer decimal entries \((\d+)\) than conditions that involve them \((\d+)\): no square system to certify",
     lambda m: f"{m[1]} box entries for {m[2]} conditions: no square system to certify"),
    (r"Krawczyk failed for all tried free sets \(set 1 [^:]*: the Krawczyk image is not strictly inside the sub-box",
     lambda m: "Krawczyk failed on every free set tried (the first: image not inside the sub-box)"),
    (r"the conditions linearized at the printed values need max \|u\| = ([\d.]+) > 1",
     lambda m: f"the linearized conditions need a shift of {float(m[1]):.2f} half-widths ($> 1$)"),
)


def _xc_unknown() -> list:
    """Ours UNKNOWN in the cross-check (results_S6.jsonl), one row each: item, decimal places of its box entries,
    key, why no Krawczyk certificate (from our reason; every one also reached the witness bound), and the second
    checker's verdict with its wall time. Development, not a result."""
    from physverify import rk_box
    rows = [json.loads(l) for l in (CROSSCHECK / "results_S6.jsonl").read_text().splitlines() if l.strip()]
    out = []
    for r in (r for r in rows if r["ours"]["verdict"] == "UNKNOWN"):
        h = Fraction(r["max_half_width"])
        places = next(d for d in range(1, 40) if h == Fraction(1, 2 * 10 ** d))
        reason = r["ours"]["reason"]
        assert f"(bound MAX_WITNESS_POINTS = {rk_box.MAX_WITNESS_POINTS} reached)" in reason, reason
        why = [f(m) for pat, f in _XC_WHY for m in [re.search(pat, reason)] if m]
        assert len(why) == 1, reason
        out.append({"item": r["id"], "places": places, "key": r["key"], "why": why[0],
                    "second": r["second"]["verdict"], "seconds": r["second"]["seconds"]})
    return sorted(out, key=lambda x: (x["item"].split("/")[0], x["places"], x["item"]))


def _xc_unknown_tex(rows: list | None = None) -> str:
    rows = _xc_unknown() if rows is None else rows
    VT = {"VERIFIED": "\\V{}", "REFUTED": "\\R{}", "UNKNOWN": "\\U{}", None: "none", "TIMEOUT": "TIMEOUT"}
    out = ["% generated from benchmark/crosscheck_rk/results_S6.jsonl by `paper_numbers.py --write-table`; do not edit",
           "\\setlength{\\tabcolsep}{4pt}",
           "\\begin{tabular}{@{}lllp{5.8cm}l@{}}",
           "\\toprule",
           "Item & Places & Key & Why our kernel has no certificate & Second checker \\\\", "\\midrule"]
    out += [f"\\code{{{_tex(x['item'])}}} & {x['places']} & {VT[x['key']]} & {x['why']} & "
            f"{VT[x['second']]} ({x['seconds']:.1f}\\,s) \\\\" for x in rows]
    return "\n".join(out + ["\\bottomrule", "\\end{tabular}"]) + "\n"


def ssp54_source() -> dict:
    """The largest distance, in half-units of the 15th place, between an entry of the printed SSPRK(5,4) table and the
    optimal method, read from the table of benchmark/ssp54_source_check.md (column 'printed - S4 (half-ulps)')."""
    page = (ROOT / "benchmark" / "ssp54_source_check.md").read_text()
    rows = re.findall(r"^\| (alpha|beta)\[\d\]\[\d\] \| [\d.]+ \| [\d.]+ \| [\d.]+ \| [\d.]+ \| ([+-][\d.]+) \| ([+-][\d.]+) \|$",
                      page, re.M)
    assert len(rows) == 15, rows
    m = max(abs(Fraction(p)) for *_, p in rows)
    shift, = re.search(r"^\| \*\*\(b\) printed\*\* \| rk_box \| 4 \| \*\*UNKNOWN\*\* \| \*\*([\d.]+)\*\* \|", page, re.M).groups()
    return {"entries": str(len(rows)), "printed: max half-ulps": f"{float(m):.1f}",
            "printed: max half-ulps, rounded": str(round(m)), "printed: shift, half-widths": f"{float(shift):.2f}"}


FIELDS_ = ("alone", "with_hypotheses")


def known_faults() -> dict:
    """The faults the trust section numbers, counted from the table of docs/FAULTS.md: every row of that table is
    matched, in order, to its entry of FAULT_ROWS (a row added, removed or reworded at its start raises here), and
    the rows of each class are counted. Then what the row of the amplification form says of the committed specs:
    every JSON and JSON-lines file under schemes/ and benchmark/ is read and searched, at any depth, for a stated
    identity of the form `amplification`; the parser writes abs, min, max and minmod through a `sqrt` node, so a
    stated g without one writes none of them."""
    from physverify.expr import parse
    table = [l for l in FAULTS_MD.read_text().split("\n## ")[0].splitlines() if re.match(r"\| 2026-\d\d-\d\d \|", l)]
    rows = [[c.strip() for c in l.split("|")[1:3]] for l in table]
    if len(rows) != len(FAULT_ROWS) or any(d != date or not text.startswith(start)
                                           for (d, text), (date, start, _) in zip(rows, FAULT_ROWS)):
        raise ValueError("the table of docs/FAULTS.md is not the one FAULT_ROWS classifies: classify the new row")
    classes = [c for *_, c in FAULT_ROWS]
    told = [c for c in classes if c.startswith("told")]
    out = {"rows": str(len(rows)), "told rows": str(len(told)),
           "told": str(sum(c not in ONE_FAULT for c in told) + sum(c in told for c in ONE_FAULT)),
           **{c: str(classes.count(c)) for c in dict.fromkeys(classes)}}
    out["not told and not a verdict"] = str(sum(c in ("label or assumption line", "study or count", "documentation") for c in classes))
    found, files = [], 0
    for top in ("schemes", "benchmark"):
        for path in sorted((ROOT / top).rglob("*.json*")):
            if path.suffix not in (".json", ".jsonl"):
                continue
            text = path.read_text()
            docs = [json.loads(l) for l in text.splitlines() if l.strip()] if path.suffix == ".jsonl" else [json.loads(text)]
            files += 1
            found += [(str(path.relative_to(ROOT)), d["g"]) for doc in docs for d in _json_dicts(doc)
                      if d.get("form") == "amplification"]
    out.update({"files searched": str(files), "specs with the amplification form": str(len(found)),
                "their files": ", ".join(p for p, _ in found),
                "of these, a stated g with a square-root node": str(sum("sqrt" in set(_expr_kinds(parse(g))) for _, g in found)),
                "of these, under benchmark/": str(sum(p.startswith("benchmark/") for p, _ in found))})
    # the latent fault of 2026-12-02 (a JSON number with a fraction part read as a binary float): the pinned spec
    # bundles of the later readings, every spec of each, and how many hold such a number (tests/test_exact_decimals.py)
    L = _load_module(ROOT / "benchmark" / "run_later.py", "pn_run_later_faults")
    later = ROOT / "benchmark" / "later_readings"
    pins = [L.load_pin(later / "REREAD_PIN.md"), L.load_pin(later / "V4_PIN.md"),
            L.load_pin(later / "DEV_PIN.md", "v3"), L.load_pin(later / "DEV_PIN.md", "v4")]
    seen = with_float = 0
    for pin in pins:
        for r in pin["specs"]:
            for rel in [pin["specs"][r]] + ([pin["specs_repaired"][r]] if "specs_repaired" in pin else []):
                if (ROOT / rel).is_file():
                    for spec in json.loads((ROOT / rel).read_text()).get("specs", {}).values():
                        seen += 1
                        with_float += any(isinstance(d, float) for d in _json_values(spec))
    out["pinned specs read"], out["pinned specs with a JSON float"] = str(seen), str(with_float)
    return out


def _json_values(value):
    if isinstance(value, dict):
        for x in value.values():
            yield from _json_values(x)
    elif isinstance(value, list):
        for x in value:
            yield from _json_values(x)
    else:
        yield value


# ---------------------------------------------------------------- pass 8b: the fault of a claim over an empty set

EMPTY_SET_SWEEP = ROOT / "benchmark" / "later_readings" / "empty_set_sweep.json"
# The spellings of the fault: a key with the value that empties its set, the claim kinds whose check reads the
# key, and the carriers on which that check does not read it (there a VERIFIED is the carrier's own and is not
# wrong). The table of the sweep has no column for "wrong": this classification is ours, read from the row of the
# family in docs/FAULTS.md, and a test compares every count below with that row. The last entry says how the
# spelling was found.
EMPTY_SET_SPELLINGS = (
    ("positive", "claims.positive_cfl", "reversed, inside", ("positive_under_cfl",), (), "by reading"),
    ("tvd", "claims.tvd_cfl", "reversed, inside", ("tvd_under_cfl", "local_max_principle_under_cfl"), (), "by reading"),
    ("monotone", "claims.monotone_cfl", "negative", ("monotone_under_cfl", "selects_entropy_solution"), (), "by reading"),
    ("entropy", "claims.entropy_stability.cfl", "negative",
     ("entropy_stable_tadmor", "selects_entropy_solution_semidiscrete"), ("Burgers, Engquist-Osher flux",), "by the sweep"),
    ("hypotheses", "reconstruction.hypotheses", "empty list", ("cell_average_max_principle",), (), "by reading"),
)
# The list keys at which an empty list is a value with a meaning (no condition, no named family: the default or a
# larger class), so that a refusal would be wrong. Ours, as tests/test_empty_set_sweep.py has them.
EMPTY_LIST_HAS_A_MEANING = ("claims.stated_identity.domain", "claims.ssp_class.families", "claims.ssp_class.conditions",
                            "claims.tvd_monotone_class.conditions", "claims.tvd_limiter_class.pieces")


def empty_set_fault() -> dict:
    """The fault of 2026-11-30 (a claim over a set the spec leaves empty read VERIFIED), counted from the committed
    table of the sweep: the inputs and the (kind, key) pairs swept; the inputs that read VERIFIED at the pin of
    the later readings and on the tree the table was written from; of these, the wrong ones, by EMPTY_SET_SPELLINGS;
    what the validation of the later-readings runner refuses. The scan of the committed specs is not run here:
    its three counts are read from the row of the family in docs/FAULTS.md (the counts of the day the row was
    written; tests/test_empty_set_sweep.py runs the scan)."""
    t = json.loads(EMPTY_SET_SWEEP.read_text())
    inputs = t["inputs"]
    spelling = {}
    for i in inputs:
        for name, key, label, kinds, not_read_on, _ in EMPTY_SET_SPELLINGS:
            if (i["key"], i["input"]) == (key, label) and i["kind"] in kinds and i["carrier"] not in not_read_on:
                spelling[id(i)] = name
    wrong = {col: [i for i in inputs if id(i) in spelling and i[col] == "VERIFIED"] for col in ("at_pin", "on_main")}
    names = {col: {spelling[id(i)] for i in wrong[col]} for col in wrong}
    free = [i for i in inputs if not i["refused_by_validation"]]
    free_keys = list(dict.fromkeys(i["key"] for i in free))
    row = next(r for r in FAULTS_MD.read_text().splitlines() if r.startswith("| 2026-11-30 | The empty-set family"))
    scan = re.search(r"0 of the (\d+) values of the (\d+) swept keys in the (\d+) committed JSON and JSON-lines files "
                     r"outside `benchmark/outside_v3/` and `benchmark/outside_v4/`", row)
    if not scan:
        raise ValueError("the row of the empty-set family no longer states its scan as empty_set_fault reads it")
    out = {"pin": t["pin"], "inputs": str(len(inputs)), "pairs": str(len(t["pairs"])),
           "VERIFIED at the pin": str(sum(i["at_pin"] == "VERIFIED" for i in inputs)),
           "VERIFIED on main": str(sum(i["on_main"] == "VERIFIED" for i in inputs)),
           "wrong at the pin": str(len(wrong["at_pin"])), "wrong on main": str(len(wrong["on_main"])),
           "VERIFIED at the pin and not wrong": str(sum(i["at_pin"] == "VERIFIED" for i in inputs) - len(wrong["at_pin"])),
           "spellings": str(len(names["at_pin"])), "spellings open on main": str(len(names["on_main"])),
           "spellings fixed on main": ", ".join(sorted(names["at_pin"] - names["on_main"])),
           "spellings found by the sweep": str(sum(how == "by the sweep" for n, *_, how in EMPTY_SET_SPELLINGS
                                                   if n in names["at_pin"])),
           "wrong inputs the runner refuses": str(sum(i["refused_by_validation"] for i in wrong["at_pin"])),
           "inputs the runner refuses": str(len(inputs) - len(free)),
           "inputs the runner does not refuse": str(len(free)),
           "of these, not an empty list": str(sum(i["type"] != "list" or i["value"] != [] for i in free)),
           "their keys": str(len(free_keys)),
           "their keys where an empty list has a meaning": str(sum(k in EMPTY_LIST_HAS_A_MEANING for k in free_keys)),
           "their keys where a refusal is missing": str(sum(k not in EMPTY_LIST_HAS_A_MEANING for k in free_keys)),
           "scan: values": scan.group(1), "scan: keys": scan.group(2), "scan: files": scan.group(3)}
    for name, *_ in EMPTY_SET_SPELLINGS:
        out[f"wrong at the pin: {name}"] = str(sum(spelling[id(i)] == name for i in wrong["at_pin"]))
        out[f"wrong on main: {name}"] = str(sum(spelling[id(i)] == name for i in wrong["on_main"]))
    return out


# ---------------------------------------------------------------- pass 5: the size of the judge

JUDGE_FILE = "physverify/schemes/claims.py"


def _code_lines(path: Path) -> dict:
    """Lines of a Python file by the counting rule docs/TRUST.md states: not blank, not a comment, not part of a
    docstring; each attributed to the top-level function or class it sits in, the rest to "(module level)"."""
    import ast
    import io
    import tokenize
    src = path.read_text()
    tree = ast.parse(src)
    doc: set = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            b = node.body
            if b and isinstance(b[0], ast.Expr) and isinstance(b[0].value, ast.Constant) and isinstance(b[0].value.value, str):
                doc.update(range(b[0].lineno, b[0].end_lineno + 1))
    skip = (tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT, tokenize.ENDMARKER)
    lines = {l for tok in tokenize.generate_tokens(io.StringIO(src).readline) if tok.type not in skip
             for l in range(tok.start[0], tok.end[0] + 1)} - doc
    owner = {l: node.name for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
             for l in range(node.lineno, node.end_lineno + 1)}
    out: dict = {}
    for l in lines:
        out[owner.get(l, "(module level)")] = out.get(owner.get(l, "(module level)"), 0) + 1
    return out


def judge_size() -> dict:
    """The size of the judge of scheme claims: the functions that docs/TRUST.md's table lists as "the judge" in
    physverify/schemes/claims.py, counted here by the rule that document states (it prints no count per function,
    so the count is ours; the function names are read from its row). The relation table is the same file's
    module-level code and is counted apart."""
    row = next(l for l in TRUST_MD.read_text().splitlines() if l.startswith("| `schemes/claims.py` |") and "the judge:" in l)
    names = re.findall(r"`(\w+)`", row.split("|")[2])
    n = _code_lines(ROOT / JUDGE_FILE)
    return {"functions": str(len(names)), "names": ", ".join(names), "lines": str(sum(n[k] for k in names)),
            "relation table and constants, lines": str(n["(module level)"]),
            "TRUST.md marks the row": row.split("|")[4].strip(),
            **_judge_mutants(names)}


def replay_module() -> dict:
    """The module that re-evaluates the witness of a scheme refutation (physverify/schemes/replay.py): its size by
    the counting rule of docs/TRUST.md, the size that document states, and whether it imports the package."""
    path = ROOT / "physverify" / "schemes" / "replay.py"
    stated = re.search(r"`schemes/replay\.py` \((\d+) code lines", TRUST_MD.read_text()).group(1)
    src = path.read_text()
    return {"lines": str(sum(_code_lines(path).values())), "lines the document states": stated,
            "imports of the package": str(len(re.findall(r"^\s*(?:from \.|from physverify|import physverify)", src, re.M)))}


def _judge_mutants(names: list) -> dict:
    """The mutants of the mutation run that fell in the judge's file, split by where the mutated line sits at the
    commit of the run: inside one of the judge's functions, or in the module-level tables (the relation table, the
    strength of each check, the two small maps the judge reads)."""
    import ast
    d = ROOT / "benchmark" / "mutation"
    last = {r["id"]: r for r in map(json.loads, (d / "results.jsonl").read_text().splitlines()[1:])}
    commit = re.search(r"checkout of commit\s+`([0-9a-f]{40})`", (d / "MUTATION_RESULTS.md").read_text()).group(1)
    tree = ast.parse(_git_out("show", f"{commit}:{JUDGE_FILE}"))
    inside = {l for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names
              for l in range(n.lineno, n.end_lineno + 1)}
    mine = [(int(i.split(":")[1]) in inside, r["outcome"]) for i, r in last.items() if i.startswith(JUDGE_FILE + ":")]
    return {"mutants in the file": str(len(mine)), "mutants in the judge's functions": str(sum(a for a, _ in mine)),
            "of them caught": str(sum(a and o == "KILLED" for a, o in mine)),
            "mutants in the tables": str(sum(not a for a, _ in mine)),
            "of them caught, tables": str(sum(not a and o == "KILLED" for a, o in mine))}


# ---------------------------------------------------------------- the numbers in main.tex's text

def _m(v: str) -> str:
    return f"${v}$"


def _tfrac(v: str) -> str:
    a, b = v.split("/")
    return f"$\\tfrac{{{a}}}{{{b}}}$"


def _thousands(v: str) -> str:
    """100000 -> 100\\,000 (a thin space between the groups)."""
    return f"{int(v):,}".replace(",", "\\,")


def _sci(v: str) -> str:
    """2.2e-4 -> $2.2\\cdot10^{-4}$."""
    a, b = v.split("e")
    return f"${a}\\cdot10^{{{int(b)}}}$"


def _first(prefix: str):
    """The value of the one output key that starts with prefix (keys that carry a count in their name)."""
    return lambda o: next(v for k, v in o.items() if k.startswith(prefix))


_CLEAN, _NO_HENRICK = "without both contaminated sources", "without henrick_aslam_powers_2005_mapped"
# \rn{KEY} in main.tex prints NUMBERS[KEY]: (function, what to read from its output, how to print it). What to read
# is a key of the function's output or a function of the whole output; how to print it is a format pattern or a
# function of the value. numbers.tex holds the printed values (`--write-table`); the marker names the function.
NUMBERS = {
    # the held-out half of the first outside benchmark (frozen at b2cafbe)
    "heldout.pin": ("outside_heldout", "pin"),
    "heldout.contaminated": ("outside_heldout", "contaminated items"),
    "heldout.subset": ("outside_heldout", "agreement: subset items"),
    **{f"heldout.{row}.{k}": ("outside_heldout", f"{name}: {field}")
       for row, name in (("all", "all"), ("nohenrick", _NO_HENRICK), ("clean", _CLEAN))
       for k, field in (("items", "items"), ("stated", "stated"), ("decided", "decided_fields"),
                        ("match", "match"), ("wrong", "wrong"))},
    "heldout.gaps": ("outside_heldout", "clean gap entries"),
    **{f"heldout.gaps.{k}": ("outside_heldout", f"clean gap primary {r}")
       for k, r in (("class", "scheme-class"), ("notcheckable", "not-checkable"), ("timestepping", "time-stepping"),
                    ("system", "system"), ("multid", "multi-d"))},
    "heldout.agree.statable": ("outside_heldout", "agreement: same statable items"),
    "heldout.agree.reason": ("outside_heldout", "agreement: same primary reason"),
    "heldout.agree.kinds": ("outside_heldout", "agreement: same kinds, both formalized"),
    # the second blind benchmark (frozen first score) and the post-hoc rule
    "v2.frozen": ("outside_v2", "frozen"),
    "v2.old": ("outside_v2", "OLD"),
    "v2.new": ("outside_v2", "NEW"),
    "v2.all.items": ("outside_v2", "all: items"),
    "v2.contaminated.items": ("outside_v2", "contaminated: items"),
    **{f"v2.clean.{k}": ("outside_v2", f"clean: {field}")
       for k, field in (("items", "items"), ("stated", "stated"), ("decided", "decided_fields"), ("match", "match"),
                        ("wrong", "wrong"), ("wrongchecker", "wrong_checker"), ("wrongreading", "wrong_reading"),
                        ("specerror", "spec_error"))},
    "v2.compared": ("outside_v2", "OLD -> NEW verdicts compared"),
    "v2.changed": ("outside_v2", "OLD -> NEW verdicts changed"),
    "v2.ssp": ("outside_v2", "SSP-relevant items"),
    "v2.ssp.class": ("outside_v2", "SSP statable: too narrow"),
    "v2.ssp.other": ("outside_v2", "SSP statable: other"),
    "v2.ssp.instance": ("outside_v2", "SSP statable: instance"),
    "v2.agree.statable": ("outside_v2", "agreement: same statable items"),
    "v2.agree.reason": ("outside_v2", "agreement: same primary reason"),
    "v2.agree.kinds.same": ("outside_v2", lambda o: o["agreement: same kinds, both formalized"].split("/")[0]),
    "v2.agree.kinds.both": ("outside_v2", lambda o: o["agreement: same kinds, both formalized"].split("/")[1]),
    "v2.errata": ("outside_v2", "errata confirmed exactly"),
    "posthoc.decided": ("outside_v2_posthoc", "annotated: decided_fields"),
    "posthoc.match2gap": ("outside_v2_posthoc", "moved MATCH -> GAP"),
    "posthoc.wrong2gap": ("outside_v2_posthoc", "moved WRONG -> GAP"),
    "posthoc.ssp.statable": ("outside_v2_posthoc", "too narrow, now statable"),
    # the one sentence of outside set 2 that Section sec:v2 follows (the reading error)
    "example.id": ("outside_example", "id", lambda v: _tex(v)),
    "example.location": ("outside_example", "location"),
    "example.hypotheses": ("outside_example", "hypotheses recorded"),
    "example.claims": ("outside_example", lambda o: str(len(o["named claims"].split(", ")))),
    "example.wrong": ("outside_example", "wrong fields of the first score on this item"),
    # the third blind benchmark (frozen before the Harten class kinds, scored once under the narrowing rule)
    "v3.items": ("outside_v3", "items"),
    "v3.sources": ("outside_v3", "sources"),
    "v3.freeze": ("outside_v3", "frozen"),
    "v3.old": ("outside_v3", "OLD"),
    "v3.new": ("outside_v3", "NEW"),
    "v3.rule": ("outside_v3", "rule commit"),
    "v3.kinds.commit": ("outside_v3", "class kinds commit"),
    "v3.translation": ("outside_v3", "translation commit"),
    "v3.translation.recorded": ("outside_v3", "translation commit recorded in the verdict files"),
    "v3.firstrun": ("outside_v3", "first run commit"),
    "v3.timeouts": ("outside_v3", "timeout fields"),
    # the rows of V3_RESULTS.md as counts (the results file keeps each row as one machine-readable line; the
    # paper prints a table): sentences, stated, fields decided, matched, wrong
    **{f"v3.row.{name}.{k}": ("outside_v3", f"{row}: {field}")
       for name, row in (("new", "NEW all"), ("old", "OLD all"), ("nooc", "NEW without O-C"),
                         ("noyee", "NEW without Yee"), ("nontrivial", "NEW nontrivial"))
       for k, field in (("items", "items"), ("stated", "stated"), ("decided", "decided_fields"), ("match", "match"),
                        ("wrong", "wrong"))},
    "v3.new.stated": ("outside_v3", "NEW all: stated"),
    "v3.new.decided": ("outside_v3", "NEW all: decided_fields"),
    "v3.new.wrong": ("outside_v3", "NEW all: wrong"),
    "v3.old.stated": ("outside_v3", "OLD all: stated"),
    "v3.old.notstatable": ("outside_v3", "OLD all: not_statable"),
    "v3.oc.items": ("outside_v3", "O-C items"),
    "v3.yee.items": ("outside_v3", "Yee items"),
    "v3.nontrivial.items": ("outside_v3", "nontrivial items re-read"),
    "v3.instance.decidedreadings": ("outside_v3", "NEW instance: decided_readings"),
    "v3.instance.match": ("outside_v3", "NEW instance: match"),
    "v3.instance.wrong": ("outside_v3", "NEW instance: wrong"),
    "v3.instance.nooc.stated": ("outside_v3", "NEW instance without O-C: stated"),
    "v3.instance.nooc.items": ("outside_v3", "NEW instance without O-C: items"),
    "v3.instance.nooc.match": ("outside_v3", "NEW instance without O-C: match"),
    "v3.stated.sentence": ("outside_v3", "stated readings that state the sentence",
                           lambda v: {"0": "Neither", "1": "One", "2": "Both"}[v]),
    "v3.compared": ("outside_v3", "named verdicts compared OLD -> NEW"),
    "v3.lean.kernel": ("outside_v3", "kernel-checked verdicts on main"),
    "v3.lean.kernel.pin": ("outside_v3", "kernel-checked verdicts at NEW"),
    "v3.a1.stated": ("outside_v3", "A1 stated"),
    "v3.a1.unformalised": ("outside_v3", "A1 unformalised"),
    **{f"v3.a1.gap.{k}": ("outside_v3", f"A1 gap primary {r}")
       for k, r in (("class", "scheme-class"), ("notcheckable", "not-checkable"), ("illegible", "illegible"),
                    ("reconstruction", "reconstruction"), ("system", "system"))},
    "v3.a2.stated": ("outside_v3", "A2 stated"),
    "v3.a2.items": ("outside_v3", "A2 items"),
    "v3.agree.statable": ("outside_v3", "agreement: same statable items"),
    "v3.agree.reason": ("outside_v3", "agreement: same primary reason"),
    "v3.agree.both": ("outside_v3", "agreement: fields both formalized"),
    "v3.agree.disagreements": ("outside_v3", "agreement: disagreements"),
    "v3.agree.policy": ("outside_v3", "agreement: disagreements from the policy ambiguity"),
    # the outside benchmark as collected, and its development half (tuned on)
    "outside.items": ("outside_dev", "items, all"),
    "outside.sources": ("outside_dev", "sources, all"),
    "outside.heldout.items": ("outside_dev", "items, heldout"),
    "dev.items": ("outside_dev", "items, dev"),
    "dev.sources": ("outside_dev", "sources, dev"),
    "dev.stated": ("outside_dev", "stated"),
    "dev.stated.alone": ("outside_dev", "stated alone"),
    "dev.stated.hyp": ("outside_dev", "stated with hypotheses"),
    "dev.readings": ("outside_dev", "readings"),
    "dev.decided": ("outside_dev", "decided"),
    "dev.undecided": ("outside_dev", lambda o: str(int(o["readings"]) - int(o["decided"]))),
    "dev.verified": ("outside_dev", "verdict VERIFIED"),
    "dev.refuted": ("outside_dev", "verdict REFUTED"),
    "dev.wrong": ("outside_dev", "wrong"),
    "dev.tuned": ("outside_dev", "tuned readings"),
    "dev.fields.alone": ("outside_dev", "TRUE/FALSE fields alone"),
    "dev.fields.hyp": ("outside_dev", "TRUE/FALSE fields with_hypotheses"),
    "dev.match.alone": ("outside_dev", "score alone MATCH"),
    "dev.match.hyp": ("outside_dev", "score with_hypotheses MATCH"),
    "dev.match.narrowed": ("outside_dev", "narrowed matches"),
    "dev.match.tuned": ("outside_dev", "tuned matches"),
    "dev.untuned.alone": ("outside_dev", "matches not only on tuned readings alone"),
    "dev.untuned.hyp": ("outside_dev", "matches not only on tuned readings with_hypotheses"),
    "dev.differ": ("outside_dev", "fields differ"),
    "dev.differ.ft": ("outside_dev", "differ FALSE alone, TRUE with hypotheses"),
    "dev.differ.stated": ("outside_dev", "fields differ, stated"),
    "dev.fromjustification": ("outside_dev", "instance from justification, readings"),
    "dev.gaps.reconstruction": ("outside_dev", "items listing reconstruction"),
    "dev.first.stated": ("outside_dev_first_run", "stated"),
    "dev.first.items": ("outside_dev_first_run", "items"),
    "dev.first.readings": ("outside_dev_first_run", "readings"),
    "dev.first.decided": ("outside_dev_first_run", "decided"),
    "dev.first.match.alone": ("outside_dev_first_run", "MATCH alone"),
    "dev.first.match.hyp": ("outside_dev_first_run", "MATCH with_hypotheses"),
    "naive.tecno.scheme": ("outside_naive_readings", "tecno:04 dE/dt of the scheme"),
    "naive.tecno.printed": ("outside_naive_readings", "tecno:04 dE/dt the identity requires, printed (+)", _m),
    "naive.tecno.corrected": ("outside_naive_readings", "tecno:04 dE/dt the identity requires, corrected (-)"),
    "naive.tecno.residual": ("outside_naive_readings", "tecno:04 stated_identity residual at (0, 0, 1)", _m),
    "naive.mfa.before": ("outside_naive_readings", "mfa:02 energy before"),
    "naive.mfa.after": ("outside_naive_readings", "mfa:02 energy after"),
    # the fourth outside set: frozen, not read, not scored
    "v4.items": ("outside_v4", "items"),
    "v4.sources": ("outside_v4", "sources"),
    # our own benchmark
    "bench.sentences": ("bench_counts", "sentences"),
    "bench.readings": ("bench_counts", "readings"),
    "bench.scored": ("bench_counts", "scored"),
    "bench.match": ("bench_counts", "match"),
    "bench.wrong": ("bench_counts", "WRONG"),
    "bench.gap": ("bench_counts", "gap"),
    "bench.match.refuted": ("bench_counts", "match REFUTED"),
    "bench.match.re": ("bench_counts", "match REFUTED_EMPIRICALLY"),
    "bench.gap.uf": ("bench_counts", "gap UNFORMALIZED"),
    "bench.gap.u": ("bench_counts", "gap UNKNOWN"),
    "bench.gap.nr": ("bench_counts", "gap NOT_REFUTED"),
    "benchlean.decisive": ("bench_lean_labels", "decisive verdicts"),
    "benchlean.label": ("bench_lean_labels", "decisive with a Lean label"),
    "benchlean.percell": ("bench_lean_labels", "of which per cell"),
    "benchlean.verified": ("bench_lean_labels", "decisive VERIFIED with a Lean label"),
    "benchlean.refuted": ("bench_lean_labels", "decisive REFUTED with a Lean label"),
    "benchlean.unlabelled": ("bench_lean_labels",
                             lambda o: str(int(o["decisive verdicts"]) - int(o["decisive with a Lean label"]))),
    # the theorems of our benchmark's specs that the pinned run measured; the judge on main states more (NOT_IN_PAPER_RUN)
    "benchlean.stated": ("bench_lean_labels", "theorems stated"),
    "benchlean.stated.main": ("bench_lean_labels", "projected: theorems stated"),
    "benchlean.accepted": ("bench_lean_labels", "theorems accepted"),
    "benchlean.projected": ("bench_lean_labels", "projected (every stated theorem accepted): decisive with a Lean label"),
    "benchlean.projected.percell": ("bench_lean_labels", "projected: of which per cell"),
    "benchlean.meaning": ("bench_lean_labels", "decisive whose claims all have a meaning theorem"),
    "outsidelean.decided": ("outside_lean_labels", "decided readings"),
    "outsidelean.label": ("outside_lean_labels", "decided with a Lean label"),
    "outsidelean.percell": ("outside_lean_labels", "of which per cell"),
    "outsidelean.pythononly": ("outside_lean_labels", "decided resting on claims with no Lean statement"),
    # the measured Lean runs: PAPER_STORE (the pin) and MAIN_STORE (re-measured on main)
    "lean.pin.commit": ("lean_current", "b2cafbe: commit"),
    "lean.pin.keycommit": ("lean_current", "b2cafbe: file commit"),
    "lean.pin.date": ("lean_current", "b2cafbe: measured"),
    "lean.pin.specs": ("lean_current", "b2cafbe: specs"),
    "lean.pin.theorems": ("lean_current", "b2cafbe: theorems"),
    "lean.pin.accepted": ("lean_current", "b2cafbe: accepted"),
    "lean.pin.tactic": ("lean_current", "b2cafbe: tactic failure"),
    "lean.pin.heartbeat": ("lean_current", "b2cafbe: heartbeat cap"),
    "lean.pin.false": ("lean_current", "b2cafbe: found false"),
    "lean.pin.timeout": ("lean_current", "b2cafbe: timeout status"),
    "lean.main.measured.commit": ("lean_current", "main: measured commit"),
    "lean.main.carried.from": ("lean_current", "main: carried from"),
    "lean.main.machine": ("lean_current", "main: machine", "a {}"),
    "lean.main.specs": ("lean_current", "main: specs"),
    "lean.main.theorems": ("lean_current", "main: theorems"),
    "lean.main.accepted": ("lean_current", "main: accepted"),
    "lean.main.registry": ("lean_current", "main: registry meanings accepted"),
    "lean.main.recon.specs": ("lean_current", "main: reconstruction specs"),
    "lean.main.recon.theorems": ("lean_current", "main: reconstruction theorems"),
    "lean.main.recon.accepted": ("lean_current", "main: reconstruction accepted"),
    "lean.main.recon.decided": ("lean_current", "main: reconstruction order claims decided"),
    "lean.main.recon.labelled": ("lean_current", "main: reconstruction order claims labelled"),
    "lean.main.entropy.lipschitz": ("lean_current", "main: entropy verdicts kept exact by flux_lipschitz"),
    # the run the fourth set's pin rests on (V4_PIN.md: a carried copy of the store measured at 41167ab)
    "lean.v4pin.commit": ("lean_current", "v4pin: measured commit"),
    "lean.v4pin.date": ("lean_current", "v4pin: measured"),
    "lean.v4pin.specs": ("lean_current", "v4pin: specs"),
    "lean.v4pin.theorems": ("lean_current", "v4pin: theorems"),
    "lean.v4pin.accepted": ("lean_current", "v4pin: accepted"),
    "lean.v4pin.registry": ("lean_current", "v4pin: registry meanings accepted"),
    "lean.v4pin.checker": ("lean_current", "v4pin: checker commit"),
    "lean.v4pin.answered": ("lean_current", "v4pin: answered from the store",
                            lambda v: " and ".join(v.split("/")) if len(set(v.split("/"))) > 1 else v.split("/")[0]),
    "lean.fixed.commit": ("lean_current", "fixed: file commit"),
    "lean.fixed.measured": ("lean_current", "fixed: measured"),
    "lean.main.date": ("lean_current", "main: measured"),
    "lean.fixed.theorems": ("lean_current", "fixed: theorems"),
    "lean.fixed.accepted": ("lean_current", "fixed: accepted"),
    "lean.fixed.specs": ("lean_current", "fixed: specs"),
    "lean.fixed.pin.theorems": ("lean_current", "fixed: theorems over the pin's specs"),
    "lean.fixed.pin.accepted": ("lean_current", "fixed: accepted over the pin's specs"),
    "lean.fixed.more.specs": ("lean_current", "fixed: specs the pin does not have"),
    "lean.fixed.more.theorems": ("lean_current", "fixed: theorems of no spec of the pin"),
    "lean.examples.specs": ("lean_replay", "specs"),
    "lean.examples.theorems": ("lean_replay", "theorems stated"),
    "lean.examples.accepted": ("lean_replay", "accepted"),
    "lean.run.measured": ("lean_replay", "measured"),
    "lean.run.versions": ("lean_replay", lambda o: f"Lean {o['Lean version']} and Mathlib {o['Mathlib rev']}"),
    "lean.run.host": ("lean_replay", lambda o: f"a {o['host machine']} machine ({o['host cpus']} vCPU, "
                                               f"{o['host ram_gb']}\\,GB)"),
    "lean.run.median": ("lean_replay", "Lean seconds per theorem, median", "{}\\,s"),
    "lean.run.peak": ("lean_replay", "peak memory per theorem, max (GB)", "{}\\,GB"),
    "lean.all.theorems": ("lean_replay_all", "theorems"),
    "lean.all.accepted": ("lean_replay_all", "accepted"),
    "lean.all.seconds": ("lean_replay_all", "Lean seconds, sum over theorems", "{}\\,s"),
    "lean.all.limit": ("lean_replay_all", lambda o: f"{int(o['limit per theorem (s)']) // 60}\\,min"),
    "lean.all.retrylimit": ("lean_replay_all", lambda o: f"{int(o['retry limit (s)']) // 60}\\,min"),
    "lean.all.wall": ("lean_replay_all", _first("run results: wall seconds"), "{}\\,s"),
    "lean.all.retry": ("lean_replay_all", _first("run results_retry: wall seconds"), "{}\\,s"),
    "lean.all.timedout": ("lean_replay_all", "timeouts at the limit (first attempt)"),
    "entropy.semi.verified": ("entropy_semidiscrete", "VERIFIED: specs"),
    # the worked example and the certificates
    "rusanov.c1.state": ("rusanov_bounds", "c=1 state", _m),
    "rusanov.c1.before": ("rusanov_bounds", "c=1 H before", _m),
    "rusanov.c1.after": ("rusanov_bounds", "c=1 H after", _m),
    "rusanov.c1.raised": ("rusanov_c1_mechanism", "raised u_i", _m),
    "rusanov.c1.partial": ("rusanov_c1_mechanism", "dH/du_i at the state", _m),
    "rusanov.c1.drop": ("rusanov_c1_mechanism", "H after - H before", _m),
    "rusanov.c1.top.u": ("rusanov_c1_mechanism", "top u_i", _m),
    "rusanov.c1.top.H": ("rusanov_c1_mechanism", "H at the top", _m),
    "rusanov.c1.end.left.H": ("rusanov_c1_mechanism", "H at the left end u_i = u_{i+1}", _m),
    "rusanov.c1.end.right.H": ("rusanov_c1_mechanism", "H at the right end u_i = u_{i-1}", _m),
    "rusanov.third.cells": ("rusanov_bounds", "c=1/3 cells"),
    "rusanov.third.partials": ("rusanov_bounds", "c=1/3 partials certified"),
    "rusanov.hand.before": ("rusanov_hand_pair", "H(1, 1, -9/10)", _tfrac),
    "rusanov.hand.after": ("rusanov_hand_pair", "H(1, 101/100, -9/10)", _tfrac),
    "rusanov.hand.cfl": ("rusanov_hand_pair", "lam*max|u|", _m),
    "rusanov.hand.left.before": ("rusanov_hand_pair", "left flux, before", _tfrac),
    "rusanov.hand.right.before": ("rusanov_hand_pair", "right flux, before", _tfrac),
    "rusanov.hand.left.after": ("rusanov_hand_pair", "left flux, after", _tfrac),
    "rusanov.hand.right.after": ("rusanov_hand_pair", "right flux, after", _tfrac),
    "rusanov.pair334.partial": ("rusanov_sharp_family", "dH/du_i at the checker pair", _m),
    "rusanov.family.third": ("rusanov_sharp_family", "dH/du_i at c=1/3"),
    "rusanov.family.334": ("rusanov_sharp_family", "dH/du_i at c=334/1000", _m),
    "sharp.facts": ("rusanov_monotone_sharp", "facts decided exactly"),
    "sharp.theorems": ("rusanov_monotone_sharp", "theorems accepted"),
    "sharp.tested": ("rusanov_monotone_sharp", "rational c tested"),
    "table.claims": ("table_size", "named claims"),
    "table.rows": ("table_size", "rows"),
    "cert.lxf.coefficient": ("certificate_examples", "LxF wide offending value", _m),
    "cert.ftcs.g2": ("certificate_examples", "FTCS |g|^2"),
    "cert.minmod.cells": ("certificate_examples", "advection-minmod TVD sign cells"),
    "cert.superbee.cells": ("certificate_examples", "advection-superbee TVD sign cells"),
    "cert.lw.tvbefore": ("certificate_examples", "LW TV before"),
    "cert.lw.tvafter": ("certificate_examples", "LW TV after", _m),
    "cert.jump.speed": ("certificate_examples", "frozen jump RH speed", _m),
    "cert.minmod.hu": ("certificate_examples", "minmod monotone H(u)", _m),
    "cert.minmod.hv": ("certificate_examples", "minmod monotone H(v)", _m),
    "cert.roe.q": ("certificate_examples", "Roe Tadmor Q", _m),
    "cert.halvedlw.g2": ("certificate_examples", "halved LW |g|^2", _m),
    # the claim-kind registry
    "kinds": ("claim_kinds", "kinds"),
    "kinds.meaning": ("claim_kinds", "with a meaning theorem"),
    "kinds.schemes": ("claim_kinds", "scheme kinds"),
    "kinds.schemes.meaning": ("claim_kinds", "scheme kinds with a meaning theorem"),
    # the three blind sets together (abstract, conclusion)
    "blind.sentences": ("blind_totals", "sentences"),
    "blind.stated": ("blind_totals", "stated"),
    "blind.special": ("blind_totals", "quantifier on record: fields decided on a special case"),
    "blind.special.printed": ("blind_totals", "quantifier on record: of these decided as printed"),
    "blind.special.readings": ("blind_totals", "quantifier on record: readings decided on a special case"),
    "blind.special.vtwo": ("blind_totals", "outside set 2: fields decided on a special case"),
    "blind.special.vthree": ("blind_totals", "outside set 3: fields decided on a special case"),
    "nd.fields": ("blind_totals", "not determined: fields"),
    "nd.readings": ("blind_totals", "not determined: readings decided on a special case"),
    "nd.heldout": ("blind_totals", "not determined: fields, held-out half (contaminated sources)"),
    "nd.dev": ("blind_totals", "not determined: fields, development half"),
    "nd.heldout.readings": ("blind_totals", "held-out half, all sources: readings decided on a special case"),
    "nd.heldout.refuted": ("blind_totals", "held-out half, all sources: of these REFUTED"),
    "funnel.vtwo.fields": ("blind_totals", "fields with a reading: outside set 2 (clean sources)"),
    "funnel.vtwo.undecided": ("blind_totals", "outside set 2: fields with a reading that are neither decided nor a spec error"),
    "policy.S": ("reading_policy", "items for which a reader wrote a full reading (S)"),
    "policy.examples": ("reading_policy", "of these, items the policy prints as examples"),
    "policy2.bar.items": ("reading_policy_round2", "bar subset items"),
    "policy2.S": ("reading_policy_round2", "items for which a reader wrote a full reading (S)"),
    "policy2.examples": ("reading_policy_round2", "of these, the examples of round 1"),
    "policy2.newexamples": ("reading_policy_round2", "of these, examples the revised policy newly prints"),
    "lean.pin.notaccepted": ("lean_current", lambda o: str(int(o["b2cafbe: theorems"]) - int(o["b2cafbe: accepted"]))),
    # the trust section: the mutation run, the zero-denominator table, the interval-rounding tests
    "mutation.commit": ("mutation", "commit"),
    "mutation.sites": ("mutation", "sites"),
    "mutation.modules": ("mutation", "modules"),
    "mutation.run": ("mutation", "mutants run"),
    "mutation.killed": ("mutation", "KILLED"),
    "mutation.killed.pinnedonly": ("mutation", "KILLED only by pinned-result tests"),
    "mutation.survived": ("mutation", "SURVIVED"),
    "mutation.timeout": ("mutation", "TIMEOUT"),
    "mutation.notexecuted": ("mutation", "survivors in a statement no test executes"),
    "mutation.equivalent": ("mutation", "read as equivalent"),
    "mutation.dead": ("mutation", "read as dead code"),
    "mutation.holes": ("mutation", "read as a hole"),
    "mutation.holes.input": ("mutation", "holes shown by an input"),
    "mutation.holes.reading": ("mutation", "holes by reading only (no input found)"),
    "mutation.holes.wrong": ("mutation", "holes read as a wrong verdict, shown by an input"),
    "mutation.holes.closed": ("mutation", "holes with a test that fails on the mutant"),
    "mutation.holes.open": ("mutation", "holes without one"),
    "mutation.external.run": ("mutation", "external edits run"),
    "mutation.external.killed": ("mutation", "external edits KILLED"),
    "zero.spellings": ("zero_denominator_table", "spellings"),
    "zero.cases": ("zero_denominator_table", "cases"),
    "fault.specs": ("fault_exposure", "spec files"),
    "fault.undefined": ("fault_exposure", "spec files that divide by an identically zero expression"),
    "zero.entries": ("zero_denominator_table", "entries"),
    "zero.twice": ("zero_denominator_table", "entries asked twice"),
    "partial.example.claims": ("partial_denominator", "with the factor uL/uL: named claims"),
    "partial.line.commit": ("quantifier_rule", "assumption line commit"),
    "partial.rule.all": ("quantifier_rule", "specs"),
    "partial.rule.rows": ("quantifier_rule", "rows with the line"),
    "partial.rule.claims": ("quantifier_rule", "claims with the line"),
    "partial.rule.specs": ("quantifier_rule", "specs with the line"),
    "partial.rule.changed": ("quantifier_rule", "rows with the line that changed"),
    "partial.probe.cells": ("quantifier_rule", "probe: cells"),
    "partial.probe.before": ("quantifier_rule", "probe before: VERIFIED under a state denominator"),
    "partial.probe.after": ("quantifier_rule", "probe after: VERIFIED under a state denominator"),
    "trust.size.percent": ("trust_size", "trusted percent"),
    "trust.size.trusted": ("trust_size", "lines trusted", lambda v: _thousands(v)),
    "trust.size.lines": ("trust_size", "lines", lambda v: _thousands(v)),
    "iv.assumed": ("iv_rounding", "assumption line", lambda v: _tex(v)),
    "iv.tested": ("iv_rounding", "padded evaluations checked"),
    "iv.search.n": ("iv_rounding", "search: arguments per function", lambda v: _thousands(v)),
    "iv.search.exp": ("iv_rounding", "search: wrong upper endpoints, exp"),
    "iv.search.log": ("iv_rounding", "search: wrong upper endpoints, log"),
    "iv.shortfall": ("iv_rounding", "largest shortfall found (ulp)", lambda v: _sci(v)),
    "iv.mercury.steps": ("iv_rounding", "Mercury replay: steps"),
    "iv.mercury.suite": ("iv_rounding", "Mercury replay: steps repeated in the suite"),
    "iv.mercury.endpoints": ("iv_rounding", "Mercury one-off replay: endpoints", lambda v: _thousands(v)),
    # the reading policy, round 1 (benchmark/policy_dev/agreement.json)
    "policy.items": ("reading_policy", "items"),
    "policy.bar.items": ("reading_policy", "bar subset items"),
    "policy.bar.agreement": ("reading_policy", "bar: full-form agreement at least (%)", "{}\\%"),
    "policy.bar.kappa": ("reading_policy", "bar: kappa at least"),
    "policy.agree": ("reading_policy", "full-form agreement: items"),
    "policy.rate": ("reading_policy", "full-form agreement (%)", "{}\\%"),
    "policy.kappa.property": ("reading_policy", "kappa property"),
    "policy.kappa.family": ("reading_policy", "kappa class_family"),
    "policy.result": ("reading_policy", "result"),
    "policy.notwhole": ("reading_policy", "items with a slot not delivered whole, each reader"),
    # the reading policy, round 2 (benchmark/policy_dev/round2.json). The agreement is one key, count over
    # denominator with the percentage after it: no key prints the percentage alone.
    "policy2.result": ("reading_policy_round2", "result"),
    "policy2.agreement": ("reading_policy_round2", "full-form agreement", lambda v: v.replace("%", "\\%")),
    "policy2.smallest": ("reading_policy_round2", "smallest count that meets the bar"),
    "policy2.kappa.property": ("reading_policy_round2", "kappa property"),
    "policy2.kappa.family": ("reading_policy_round2", "kappa class_family"),
    "policy2.fewer": ("reading_policy_round2", "with one agreement fewer (arithmetic, never scored)"),
    "policy2.disagree": ("reading_policy_round2", "disagreeing items"),
    "policy2.dis.hypotheses": ("reading_policy_round2", "disagreeing items, slot hypotheses"),
    "policy2.dis.quantifier": ("reading_policy_round2", "disagreeing items, slot quantifier"),
    "policy2.dis.classparams": ("reading_policy_round2", "disagreeing items, slot class_params"),
    "policy2.dis.alternative": ("reading_policy_round2", "disagreeing items, slot alternative"),
    "policy2.dis.rest": ("reading_policy_round2", "disagreeing items, each other slot"),
    "policy2.secondary": ("reading_policy_round2", "secondary: same entry", lambda v: v.replace("%", "\\%")),
    "policy2.secondary.miss": ("reading_policy_round2", "secondary: agree on a miss"),
    "policy2.delivery": ("reading_policy_round2",
                         "delivery check, (item, slot) pairs whole, each reader (from the notes; computed outside the repository)"),
    # pass 5: the units on one sentence, the roll-up of readings to fields, the judge, what can be asked
    "units.id": ("units_example", "id", lambda v: _tex(v).replace("\\_", "\\_\\allowbreak{}")),
    "units.held.readings": ("units_example", "held-out: readings"),
    "units.held.stated": ("units_example", "held-out: sentences with a reading"),
    "units.held.both": ("units_example", "held-out: readings covering both fields"),
    "units.held.one": ("units_example", "held-out: readings covering one field"),
    "units.held.fields": ("units_example", "held-out: fields with a reading"),
    "units.held.allfields": ("units_example", "held-out: fields"),
    "units.blind.partial": ("units_example", "blind sets: readings that leave a part unformalised"),
    "units.blind.multi": ("units_example", "blind sets: fields with more than one reading"),
    "units.dev.multi": ("units_example", "development: fields with more than one reading"),
    "replay.lines": ("replay_module", "lines"),
    "printed.rows": ("printed_statements", "rows"),
    "printed.body.literal": ("printed_statements", "rows of the body's table: literal"),
    "printed.body.asprinted": ("printed_statements", "rows of the body's table: asprinted"),
    "faults.rows": ("known_faults", "rows"),
    "faults.told": ("known_faults", "told"),
    "faults.told.rows": ("known_faults", "told rows"),
    "faults.told.scheme": ("known_faults", "told: scheme checks"),
    "faults.told.emptyset": ("known_faults", "told: empty set"),
    "faults.otherpart": ("known_faults", "other part"),
    "faults.rest": ("known_faults", "not told and not a verdict"),
    "faults.noverdict": ("known_faults", "no verdict"),
    "faults.harness": ("known_faults", "test harness"),
    "faults.lost": ("known_faults", "lost refutation"),
    "faults.amp.specs": ("known_faults", "specs with the amplification form"),
    "faults.amp.sqrt": ("known_faults", "of these, a stated g with a square-root node"),
    "faults.amp.bench": ("known_faults", "of these, under benchmark/"),
    "faults.float.specs": ("known_faults", "pinned specs read"),
    # the development rerun and the amendments (a)-(e) of 2026-12-02: development, not a result
    "devrerun.fields": ("amendments", "fields"),
    "devrerun.fields.three": ("amendments", "set 3 fields"),
    "devrerun.fields.four": ("amendments", "set 4 fields"),
    "devrerun.readings": ("amendments", "readings"),
    "devrerun.decided": ("amendments", "decided"),
    "devrerun.wrong": ("amendments", "wrong"),
    "devrerun.unsure": ("amendments", "decided, expected UNSURE"),
    "devrerun.vonfalse": ("amendments", "six: VERIFIED on FALSE"),
    "devrerun.match": ("amendments", "match"),
    "devrerun.amended.decided": ("amendments", "amended: decided"),
    "devrerun.amended.readings": ("amendments", "amended: readings decided"),
    "drule.right": ("amendments", "(d) removes: right"),
    "drule.wrong": ("amendments", "(d) removes: wrong"),
    "drule.plain.right": ("amendments", "(d) removes, no special rows: right"),
    "drule.plain.wrong": ("amendments", "(d) removes, no special rows: wrong"),
    "label.shu": ("amendments", "label: dev shu_am257_notes:08", lambda v: _tex(v)),
    "label.vfour.spiteri": ("amendments", "label: set 4 r2 spiteri_ruuth_2002_ssp:05", lambda v: _tex(v)),
    "label.vfour.chandra": ("amendments", "label: set 4 r1 chandrashekar_2019_dg_notes:03", lambda v: _tex(v)),
    "label.example": ("amendments", "label: set 2 barsukow_uzh_notes:13", lambda v: _tex(v)),
    "v4.r1.special.verified": ("amendments", "set 4 r1: special VERIFIED"),
    "v4.r1.special.refuted": ("amendments", "set 4 r1: special REFUTED"),
    "v4.r2.special.verified": ("amendments", "set 4 r2: special VERIFIED"),
    "v4.r2.special.refuted": ("amendments", "set 4 r2: special REFUTED"),
    "su.held.verified": ("amendments", "held-out all: special VERIFIED"),
    "su.held.refuted": ("amendments", "held-out all: special REFUTED"),
    "su.vtwo.verified": ("amendments", "set 2: special VERIFIED"),
    "su.vthree.verified": ("amendments", "set 3: special VERIFIED"),
    "su.dev.verified": ("amendments", "development half: special VERIFIED"),
    "su.dev.refuted": ("amendments", "development half: special REFUTED"),
    "emptyset.pin": ("empty_set_fault", "pin"),
    "emptyset.inputs": ("empty_set_fault", "inputs"),
    "emptyset.pairs": ("empty_set_fault", "pairs"),
    "emptyset.verified.pin": ("empty_set_fault", "VERIFIED at the pin"),
    "emptyset.wrong.pin": ("empty_set_fault", "wrong at the pin"),
    "emptyset.wrong.main": ("empty_set_fault", "wrong on main"),
    "emptyset.notwrong.pin": ("empty_set_fault", "VERIFIED at the pin and not wrong"),
    "emptyset.spellings": ("empty_set_fault", "spellings"),
    "emptyset.spellings.open": ("empty_set_fault", "spellings open on main"),
    "emptyset.spellings.sweep": ("empty_set_fault", "spellings found by the sweep"),
    "emptyset.n.positive": ("empty_set_fault", "wrong at the pin: positive"),
    "emptyset.n.tvd": ("empty_set_fault", "wrong at the pin: tvd"),
    "emptyset.n.monotone": ("empty_set_fault", "wrong at the pin: monotone"),
    "emptyset.n.entropy": ("empty_set_fault", "wrong at the pin: entropy"),
    "emptyset.n.hypotheses": ("empty_set_fault", "wrong at the pin: hypotheses"),
    "emptyset.refused.wrong": ("empty_set_fault", "wrong inputs the runner refuses"),
    "emptyset.refused": ("empty_set_fault", "inputs the runner refuses"),
    "emptyset.unrefused": ("empty_set_fault", "inputs the runner does not refuse"),
    "emptyset.unrefused.keys": ("empty_set_fault", "their keys"),
    "emptyset.unrefused.meaning": ("empty_set_fault", "their keys where an empty list has a meaning"),
    "emptyset.unrefused.missing": ("empty_set_fault", "their keys where a refusal is missing"),
    "emptyset.scan.values": ("empty_set_fault", "scan: values"),
    "emptyset.scan.keys": ("empty_set_fault", "scan: keys"),
    "emptyset.scan.files": ("empty_set_fault", "scan: files"),
    "judge.lines": ("judge_size", "lines"),
    "judge.functions": ("judge_size", "functions"),
    "judge.mutants": ("judge_size", "mutants in the judge's functions"),
    "judge.mutants.caught": ("judge_size", "of them caught"),
    "judge.mutants.table": ("judge_size", "mutants in the tables"),
    "judge.mutants.table.caught": ("judge_size", "of them caught, tables"),
    "families.kinds": ("claim_families", "kinds of the scheme checker and its reconstruction layer"),
    "families.other": ("claim_families", "kinds of the other parts of the verifier"),
    "blind.unstated": ("blind_totals", "unstated"),
    # pass 7: the funnel's arithmetic from column to column, and the counts of the most frequent primary reason
    "funnel.dev.both": ("funnel_steps", "development: readings covering both fields"),
    "funnel.dev.one": ("funnel_steps", "development: readings covering one field"),
    "funnel.dev.fields": ("funnel_steps", "development: fields with a reading"),
    "funnel.dev.unscored": ("funnel_steps", "development: of these not scored"),
    "funnel.held.unscored": ("funnel_steps", "held-out, all sources: of these not scored"),
    "funnel.held.undecided": ("funnel_steps", "held-out, all sources: of these undecided"),
    "funnel.held.undecided.clean": ("funnel_steps", "held-out, clean sources: of these undecided"),
    "funnel.held.undecided.dirty": ("funnel_steps", "held-out, contaminated sources: of these undecided"),
    "v2.gaps": ("outside_v3", "primary gap, v2 clean: entries"),
    "v2.gaps.class": ("outside_v3", "primary gap, v2 clean: scheme-class"),
    "v3.gaps": ("outside_v3", "primary gap, v3: entries"),
    "dev.fields.match": ("outside_dev", lambda o: str(int(o.get("score alone MATCH", 0)) + int(o.get("score with_hypotheses MATCH", 0)))),
    "printed.checker.blind": ("printed_statements", lambda o: str(len(o["REFUTED readings of A1, held-out half"].split("; ")) +
                                                                   int(o["REFUTED readings of A1, outside sets 2 and 3"]))),
    "printed.checker": ("printed_statements", lambda o: str(sum(v == "checker" for k, v in o.items() if k.endswith(": by")))),
    # pass 8: the commits of the timeline that no other key holds
    "tl.v2.kind": ("timeline", "kind for SSP time stepping"),
    "tl.v2.firstrun": ("timeline", "set 2 first run"),
    "tl.v2.classkinds": ("timeline", "SSP class kinds"),
    # the differential test: the checker against two SMT solvers on generated cases (benchmark/differential)
    **{f"diff.{k}": ("differential", v) for k, v in (
        ("cases", "cases"), ("generated", "cases generated"), ("kinds", "kinds run"), ("schemekinds", "scheme kinds"),
        ("agree", "agreement"), ("agree.both", "agreement, both solvers decided"),
        ("agree.one", "agreement, one solver decided"), ("weaker", "consistent (weaker sentence)"), ("disagree", "disagreement"),
        ("notcompared", "not compared"), ("nc.sufficient", "not compared: sufficient"),
        ("nc.unknown", "not compared: checker_undecided"), ("nc.timeout", "not compared: both_timeout"),
        ("timeout.any", "timeout, at least one solver"), ("timeout.other", "timeout, decided by the other"),
        ("timeout.both", "timeout, undecided by both"), ("empty", "emptying spellings"),
        ("empty.agree", "emptying: agreement with a wrong VERIFIED"),
        ("empty.flagged", "emptying: flagged by well-formedness"), ("empty.domain", "emptying: empty domain"),
        ("empty.domain.agree", "emptying: empty domain, agreement with a wrong VERIFIED"),
        ("empty.domain.flagged", "emptying: empty domain, flagged"), ("undefined", "emptying: undefined term"),
        ("undefined.flagged", "emptying: undefined term, flagged"),
        ("undefined.verified", "emptying: undefined term, VERIFIED"), ("power.instances", "power: instances"),
        ("power.wrong", "power: wrong answers"), ("power.inputs", "power: inputs"), ("power.rows", "power: FAULTS rows"),
        ("power.wfonly", "power: well-formedness only"), ("power.solvers", "power: solvers too"),
        ("power.missed", "power: missed"), ("limit", "solver limit, s"), ("stop", "stopped at case"),
        ("retry.changed", "retry: case outcomes changed"), ("nc.unknown.coverage", "unknown: coverage loss"),
        ("nc.unknown.procedure", "unknown: missing procedure"),
        ("nc.unknown.witness", "unknown: witness where a denominator vanishes"),
        ("nc.unknown.pair", "unknown: invalid entropy pair"), ("nc.unknown.notpair", "unknown: not an entropy pair"),
        ("nc.unknown.convexity", "unknown: eta'' >= 0 false"), ("irrational.answers", "irrational: answers"),
        ("irrational.cases", "irrational: cases"), ("fails.checked", "irrational: a model checked"),
        ("fails.unchecked", "irrational: no model checked"))},
    # the judged run of the key-path fix (benchmark/differential/fix1): the out-of-sample judgment
    **{f"fix1.{k}": ("differential_fix1", v) for k, v in (
        ("oos", "out of sample"), ("oos.unknown.before", "unknown, solvers decide, before"),
        ("oos.unknown.after", "unknown, solvers decide, after"), ("disagree", "disagreements after"),
        ("partial", "partial domain, in sample"), ("irrational.cases", "irrational: cases"),
        ("fails.unchecked", "irrational: no model checked"))},
    # set 3, the re-read: layer B gives no claim a kind (READING_POLICY_PREREG.md, section 11, 2026-12-01)
    **{f"v3b.{k}": ("set3_layer_b", v) for k, v in (
        ("claims", "claims"), ("kinded", "with a kind"), ("r1", "r1: claims"), ("r2", "r2: claims"),
        ("r1.nofamily", "r1: family in no row"), ("r2.nofamily", "r2: family in no row"))},
    # outside set 4, read and scored (READING_POLICY_PREREG.md, section 11): RESULTS_v4.md, COVERAGE_V4.md and
    # PRINTED_ROUNDING_v4.md, recounted from the verdict and bin files where they hold the count
    "v4.fields": ("outside_v4_result", "r1: fields"),
    "v4.unscored": ("outside_v4_result", "r1: unscored"),
    **{f"v4.{r}.{k}": ("outside_v4_result", f"{r}: {v}") for r in ("r1", "r2") for k, v in (
        ("printed", "printed"), ("sensitivity", "sensitivity"), ("claims", "claims"), ("kinded", "with a kind"),
        ("untyped", "without a kind"), ("run", "run"), ("stated", "stated"), ("special", "special"),
        ("special.match", "special match"), ("special.wrong", "special wrong"), ("miss.direction", "miss direction"),
        ("miss.existential", "miss existential"), ("miss.norow", "miss no row"), ("K", "K range"),
        ("X", "X range"), ("F", "F range"), ("L", "L range"), ("K.n", "K count range"),
        ("K.direction", "K direction range"), ("K.norow", "K no_row range"))},
    "v4.r1.bound": ("outside_v4_result", "r1: rule of three, %", "{}\\%"),
    **{f"v4.{r}.{b}.{k}": ("outside_v4_result", f"{r} {b}: {v}") for r in ("r1", "r2") for b in ("b1", "b2")
       for k, v in (("K", "K"), ("X", "X"), ("F", "F"), ("Fq", "F?"), ("L", "L without F?"))},
    **{f"v4.bins.{k}": ("outside_v4_result", f"bins: {v}") for k, v in (
        ("claims", "claims"), ("raw", "raw four"), ("kappa", "kappa four"), ("raw5", "raw five"),
        ("kappa5", "kappa five"), ("disagree", "disagree"), ("disagree.fl", "disagree F/L"),
        ("disagree.kl", "disagree K/L"), ("disagree.other", "disagree other"))},
    "v4.posthoc": ("outside_v4_result", "post hoc: CFL text match"),
    "v4.posthoc.item": ("outside_v4_result", "post hoc: item",           # a break after each _ (the repro table)
                        lambda v: v.replace("_", "\\_\\allowbreak{}")),
    "v4.round.C": ("outside_v4_result", "rounding: C"),
    "v4.round.width": ("outside_v4_result", "rounding: width", _sci),
    "v4.round.diff": ("outside_v4_result", "rounding: difference", _sci),
    "v4.round.bound": ("outside_v4_result", "rounding: bound", _sci),
    "v4.round.rows": ("outside_v4_result", "rounding: = rows"),
    "v4.round.printed": ("outside_v4_result", "rounding: printed"),
    "v4.bins.disagree.fq": ("outside_v4_result", "bins: disagree with F?"),
    "v4.kinded": ("outside_v4_result", "kinded"),
    "v4.K.n": ("outside_v4_result", "K count range, both readers"),
    "v4.round.labelled": ("outside_v4_result", "rounding: labelled"),
    # the pilot's table of stated sentences (outside_stated_table.tex)
    "stated.readings": ("outside_stated", "readings"),
    "stated.verified": ("outside_stated", "verified"),
    "stated.witness": ("outside_stated", "witness stored"),
    "stated.printed": ("outside_stated", "decided as printed"),
    # the cross-check of the box order kernel against a second method (benchmark/crosscheck_rk/RESULTS.md):
    # development, not a result
    **{f"xc.{k}": ("crosscheck_rk", v) for k, v in (
        ("items", "items"), ("disagree", "disagreements"), ("keymiss", "key misses"), ("keyed", "keyed items"),
        ("unknown", "ours UNKNOWN"), ("unknown.keyed", "ours UNKNOWN on keyed"),
        ("second.unknown.keyed", "second UNKNOWN on keyed"), ("oursonly.verified", "ours only: VERIFIED"),
        ("sfour.ours", "S=4: ours flips"),
        ("sfour.second", "S=4: second flips"), ("sten.changed", "S=10: typed input changed"),
        ("sten.ours", "S=10: ours flips"), ("sten.second", "S=10: second flips"),
        ("sten.disagree", "S=10: disagreements"), ("firstrun.secondonly", "first run: second only: VERIFIED"),
        ("witness.verified", "witness: verified"), ("krawczyk.verified", "Krawczyk: verified"),
        ("witness.bound", "witness: bound"), ("witness.boundhit", "witness: bound hit"),
        ("unknown.gill", "ours UNKNOWN: Gill"), ("second.ssp54.seconds", "second: printed SSPRK(5,4) p4 seconds"),
        ("second.timeout", "second: timeout"),
        # follow-up B: denominators, where the step's items ended, the two 13s, the keyed UNKNOWNs, the example
        ("exact", "exact items"), ("box", "box items"), ("box.order", "box: order claims"),
        ("box.reach", "box: SSP claims (KERNEL-REACH)"), ("box.verified", "box: VERIFIED"),
        ("box.refuted", "box: REFUTED"), ("step.ran", "step: ran"), ("step.exhausted", "step: candidates exhausted"),
        ("boundhit.krawczyk", "step: bound hit, then Krawczyk"), ("boundhit.unknown", "step: bound hit, then UNKNOWN"),
        ("overlap", "first run one-sided and Krawczyk: overlap"),
        ("gill.short", "Gill at 6 places: the exact short entry"),
        ("ex.places", "example: places"), ("ex.order", "example: order"), ("ex.b", "example: b"),
        ("ex.witness", "example: witness"), ("ex.entry", "example: entry"), ("ex.lo", "example: entry lo"),
        ("ex.hi", "example: entry hi"), ("ex.entry.witness", "example: entry witness"),
        ("ex.conditions", "example: conditions"))},
    "ssp54.halfulps": ("ssp54_source", "printed: max half-ulps"),
    "ssp54.halfulps.about": ("ssp54_source", "printed: max half-ulps, rounded"),
    "ssp54.shift": ("ssp54_source", "printed: shift, half-widths"),
    # the rule-based (non-model) baseline of the workshop paper: its R6 floor and the "conservative" sentence
    "p2base.stated": ("p2_baseline", "rate A: stated"),
    "p2base.of": ("p2_baseline", "rate A: of"),
    "p2base.floor": ("p2_baseline", "floor", "{}\\%"),
    "p2base.trap.id": ("p2_baseline", "trap id", lambda v: _tex(v).replace("\\_", "\\_\\allowbreak{}")),
    # the Julia source reader's method choice against Julia's which() (benchmark/ec_s4/v4/out/a6/which.json)
    "ecdispatch.n": ("ec_dispatch_which", "N"),
    "ecdispatch.k": ("ec_dispatch_which", "K"),
    "ecdispatch.nc": ("ec_dispatch_which", "not checkable"),
    # the reader's A4 (VERIFIED-UNDER) and its amendment of 2026-12-11 (benchmark/ec_s4/v4/out/STEP2_A4.md)
    "eca4.loss.a": ("ec_a4_record", "loss A"),
    "eca4.loss.b": ("ec_a4_record", "loss B"),
    "eca4.loss.c": ("ec_a4_record", "loss C"),
    "eca4.loss": ("ec_a4_record", "loss"),
    "eca4.sliver": ("ec_a4_record", lambda o: f"${o['sliver mantissa']}\\times 10^{{-{o['sliver exponent']}}}$"),
    "eca4.merged.wrong": ("ec_a4_record", "merged wrong"),
    # J0, the Julia gate on every recorded reader yes (Julia 1.10.14; a precondition, not a proof)
    # in CASES (a set and a key id; benchmark/ec_s4/v4/j0_cases.py); "... rows" (a case in one stack) for brackets
    "ecj0.yes": ("ec_j0", "yes", lambda v: _thousands(v)),
    "ecj0.yes.rows": ("ec_j0", "yes rows", lambda v: _thousands(v)),
    "ecj0.ids": ("ec_j0", "ids with a yes", lambda v: _thousands(v)),
    **{f"ecj0.{k}": ("ec_j0", v) for k, v in (
        ("ids.kept", "ids kept"), ("ids.multi", "ids in several sets"),
        ("rtwo", "r2"), ("rest", "rest"), ("rest.rows", "rest rows"), ("kept", "rest kept"),
        ("kept.rows", "rest kept rows"), ("kept.v", "kept verified only"), ("kept.vu", "kept under only"),
        ("kept.both", "kept both"), ("rest.refused", "rest refused"), ("threw", "reason threw"),
        ("differential", "reason differential"), ("toofew", "reason too few points"),
        ("nopoints", "reason no points"), ("moved", "moved"), ("samesets", "same sets"),
        ("false", "false"), ("false.rows", "false rows"), ("false.f5", "false f5"), ("false.a7", "false a7"),
        ("false.blind", "false blind1"), ("false.after", "false after"), ("after.f5", "kept f5"),
        ("after.a7", "kept a7"), ("after.blind", "kept blind1"), ("cited", "cited"), ("cited.rows", "cited rows"),
        ("cited.refused", "cited refused"), ("cited.kept", "cited kept"), ("cited.ecrefused", "cited ec refused"),
        ("over", "over refusals"), ("noload", "no load"), ("noload.rows", "no load rows"), ("depot", "depot"),
        ("keptnotec", "kept not ec"), ("keptnotec.rows", "kept not ec rows"),
        ("over.rows", "over refusals rows"), ("over.noexact", "over no exact"), ("over.retro", "over retro"),
        ("over.rtwos", "over r2s"), ("untested", "untested"), ("untested.rows", "untested rows"),
        ("keptnotec.bignotec", "kept not ec bigfloat not ec"), ("keptnotec.f64", "kept not ec float64"),
        # the truth of the kept yeses outside round 2 from committed records (j0_cases.kept_truth)
        ("truth.right", "truth julia right"), ("truth.wrong", "truth julia wrong"),
        ("truth.unscored", "truth julia unscored"), ("truth.none", "truth no julia record"),
        ("truth.cthree", "truth c3"), ("truth.cthree.correct", "truth c3 correct"),
        ("truth.cthree.bad", "truth c3 not correct"), ("truth.cthree.bad.under", "truth c3 not correct under"),
        ("truth.cthree.bad.ext", "truth c3 not correct ext"),
        # round 2, stored (benchmark/ec_s4/v4/out/r2_stored/): J0 on every yes of the regenerated, stored cases
        ("rtwos.yes", "r2s yes"), ("rtwos.kept", "r2s kept"), ("rtwos.untested", "r2s untested"),
        ("rtwos.nopoints", "r2s no points"), ("rtwos.normal", "r2s normal direction"),
        ("rtwos.false", "r2s false checked"), ("rtwos.series.checked", "r2s series checked"))},
    "ecj0.rtwo.rows": ("ec_j0", "r2 rows", lambda v: _thousands(v)),
    "ecj0.keptnotec.big": ("ec_j0", "kept not ec bigfloat exp", lambda v: f"$10^{{{v}}}$"),
    "ecj0.ectol": ("ec_j0", "ec tolerance exp", lambda v: f"$10^{{{v}}}$"),
    "ecj0.keptnotec.ratio": ("ec_j0", "kept not ec ratio", lambda v: _sci(v)),
    # J0b, J0 extended to more systems and the normal-direction call (a precondition, not a proof); in CASES as ecj0.*,
    # from out/j0b/j0b_results.json and out/r2_stored/j0b/j0b_r2.json. The ecj0.* keys stay J0 alone.
    **{f"ecj0b.{k}": ("ec_j0b", v) for k, v in (
        ("kept", "kept"), ("kept.rows", "kept rows"), ("changed", "changed"), ("changed.rows", "changed rows"),
        ("false.kept", "false kept"), ("moved.counts", "moved counts"),
        ("record.kept.rows", "record kept rows"), ("record.jzero.kept.rows", "record j0 kept rows"),
        ("record.cited.rows", "record cited rows"),
        ("rtwos.refused", "r2s refused"), ("rtwos.untested", "r2s untested"), ("rtwos.ec", "r2s ec"),
        ("rtwos.fixed", "r2s fixed"), ("rtwos.fixed.rows", "r2s fixed rows"),
        ("rtwos.normalform", "r2s normal form"))},
    "ecj0b.untested": ("ec_j0b", "untested", lambda v: _thousands(v)),
    "ecj0b.untested.rows": ("ec_j0b", "untested rows", lambda v: _thousands(v)),
    "ecj0b.rtwos.yes": ("ec_j0b", "r2s yes", lambda v: _thousands(v)),
    "ecj0b.rtwos.kept": ("ec_j0b", "r2s kept", lambda v: _thousands(v)),
    "ecj0b.rtwos.kept.rows": ("ec_j0b", "r2s kept rows", lambda v: _thousands(v)),
    # the cross-family reader of the second paper (benchmark/crossfamily/out/REPORT_STEP5.md, c2/)
    **{f"xfam.{k}.{f}": ("crossfamily_p2", f"{k} {g}") for k in ("s4r1", "s4r2", "s3r1", "s3r2")
       for f, g in (("same", "same"), ("n", "n"), ("none", "none"), ("b", "b n"))},
    "xfam.sets": ("crossfamily_p2", "sets"),
    "xfam.sets.nd": ("crossfamily_p2", "sets not distinguishable"),
    "xfam.c2.agree": ("crossfamily_p2", "agree"),
    "xfam.c2.of": ("crossfamily_p2", "of"),
    "xfam.c2.c": ("crossfamily_p2", "c"),
    "xfam.c2.c.agree": ("crossfamily_p2", "c agree"),
    "xfam.c2.cp": ("crossfamily_p2", "c' n"),
    "xfam.c2.cp.agree": ("crossfamily_p2", "c' agree"),
    "xfam.c2.c.correct": ("crossfamily_p2", "final c correct"),
    "xfam.c2.c.wrong": ("crossfamily_p2", "final c wrong"),
    "xfam.c2.cp.correct": ("crossfamily_p2", "final c' correct"),
    "xfam.c2.cp.wrong": ("crossfamily_p2", "final c' wrong"),
}


# ---------------------------------------------------------------- P1: the rerun of the differential sets on head
# benchmark/differential/p1.py reran the workshop paper's three preregistered differential sets on head
# (benchmark/prereg/20261212T170451Z-p1-rerun-on-head.md); its rerun.json holds per-kind verdicts beside the stored
# original ones, and the seconds. The keys below print the full run's per-kind table (p1_eval_table.tex in the
# workshop paper's directory, written by p1_tables.py with the same kind ids; a test compares the two maps).
P1_RERUN = DIFFERENTIAL / "rerun_20261212T170849Z"
P1_KIND_IDS = {"consistent": "cons", "positive_under_cfl": "pos", "local_max_principle_under_cfl": "lmp",
               "tvd_under_cfl (harten_upwind)": "tvdh", "tvd_under_cfl (grid)": "tvdg",
               "von_neumann_stable_under_cfl": "vn", "consistent_order_p": "ord", "monotone_under_cfl": "mono",
               "entropy_stable_tadmor": "ent", "emptying spellings (well-formedness only)": "empty"}
P1_SETS = ("feasibility", "full", "fix1")


def _p1_seconds(s) -> str:
    """A median or max in seconds as printed: two significant digits below 10 s, whole seconds above; -- if none."""
    if s is None:
        return "--"
    return f"{s:.0f}" if s >= 10 else f"{s:.2g}"


def p1_eval() -> dict:
    """The P1 rerun (benchmark/differential/rerun_*/rerun.json, written by p1.py render from its row files; a test
    recomputes it from them): the machine, the solvers, per set the cases, changed verdicts (and how many have no
    cause found) and disagreements, and per kind of the full run the claims, V / R / U / other in the stored original
    run and on head, the median and max seconds of check() and of each solver on the queries it decided. No checker
    or solver runs here."""
    res = json.loads((P1_RERUN / "rerun.json").read_text())
    m = res["meta"]
    out = {"tree": m["physverify_tree"], "cpu": m["machine"]["cpu"], "cpus": str(m["machine"]["cpus"]),
           "z3": m["versions"]["z3"], "cvc5": m["versions"]["cvc5"], "limit": str(m["limits"]["seconds"]),
           "minutes": str(round(sum(x["wall_seconds"] for xs in m["phases"].values() for x in xs) / 60)),
           "full orig tree": res["sets"]["full"]["orig_tree"]}
    for name in P1_SETS:
        s = res["sets"][name]
        out[f"{name} cases"] = str(s["cases"])
        out[f"{name} changed"] = str(len(s["verdict_changed"]))
        out[f"{name} unexplained"] = str(sum(c["cause"] == "unexplained" for c in s["verdict_changed"]))
        out[f"{name} disagreements"] = str(len(s["disagreements_head"]))
    kinds = res["sets"]["full"]["per_kind"]
    assert [k["kind"] for k in kinds] == list(P1_KIND_IDS), [k["kind"] for k in kinds]
    for k in kinds:
        i = P1_KIND_IDS[k["kind"]]
        out[f"{i} claims"] = str(k["claims"])
        for col, src in (("orig", "original"), ("head", "head")):
            for b in ("V", "R", "U"):
                out[f"{i} {col} {b}"] = str(k[src][b])
            out[f"{i} {col} O"] = str(k[src]["other"])
        out[f"{i} ck med"], out[f"{i} ck max"] = (_p1_seconds(k["checker_seconds"][x]) for x in ("median", "max"))
        for n in ("z3", "cvc5"):
            out[f"{i} {n} med"], out[f"{i} {n} max"] = (_p1_seconds(k[n]["solve_seconds"][x]) for x in ("median", "max"))
            out[f"{i} {n} decided"], out[f"{i} {n} asked"] = str(k[n]["decided"]), str(k[n]["asked"])
    # the Lean column: the whole-domain theorems of the store's verdicts of the kind (p1_tables.lean_cover, joined
    # from benchmark/sign_cover/lean_results.json by tools/sign_cover.py), timed on the Lean host, not this VM;
    # median / max over the accepted ones, n of them, and how many are not accepted (never counted as a time)
    T = _p1_tables()
    lean = T.lean_cover()
    out["lean host"], out["lean cpus"] = lean["host"]["name"], str(lean["host"]["cpus"])
    for k in kinds:
        i, st = P1_KIND_IDS[k["kind"]], T.lean_stats(lean["kinds"].get(k["kind"], []))
        out[f"{i} lean med"], out[f"{i} lean max"] = _p1_seconds(st["median"]), _p1_seconds(st["max"])
        out[f"{i} lean n"], out[f"{i} lean notacc"] = str(st["n"]), str(len(st["not accepted"]))
    # the assurance level of every verdict of the pinned run (PAPER_STORE, the store of every Lean number the workshop
    # paper prints), by tools/sign_cover.py's own `level` (benchmark/sign_cover/ASSURANCE_PIN.md; MAIN_STORE's
    # levels are ASSURANCE.md's and are not printed here)
    # and three levels split by what their Lean theorems prove (sign_cover.split_rows: same levels, plus a sub-row)
    S = T.sign_cover()
    _, store, rows = S.split_rows(PAPER_STORE)
    per = {lv: 0 for lv in P1_LEVELS}
    for r in rows:
        per[r[4]] += 1
    for lv, i in P1_LEVELS.items():
        out[f"assure {i}"] = str(per[lv])
    split = S.split_counts(rows)
    for lv, (i, subs) in P1_SUBLEVELS.items():
        for s in subs:
            out[f"assure {i} {s}"] = str(split[lv][s])
    out["assure wholestatement lamonly"] = str(split["lam"])
    out["assure total"], out["assure units"] = str(len(rows)), str(len(store["specs"]))
    return out


# tools/sign_cover.py's LEVELS -> the short id of its key p1.assure.<id> ("other" must stay 0: a test checks it)
P1_LEVELS = {"Lean, whole domain (new)": "wholedomain", "Lean, whole statement": "wholestatement",
             "Lean, per cell + cover in Python": "percell", "exact Python only": "python",
             "exact rational counterexample, Lean replays it": "cexlean",
             "exact rational counterexample, not replayed in Lean": "cexpython",
             "coefficient identities Lean-checked": "coefficients", "empirical": "empirical", "UNKNOWN": "unknown",
             "other": "other"}
# the levels sign_cover.split_rows splits -> (their id, the sub-rows with a key p1.assure.<id>.<sub>); a level's
# sub-rows sum to it (tests/test_sign_cover.py), its "other" sub-row stays 0 and has no key. Plus
# p1.assure.wholestatement.lamonly: of the census-matched ones, those matched only if lam = dt/dx > 0.
P1_SUBLEVELS = {"Lean, whole domain (new)": ("wholedomain", ("monotone", "conditional", "claim")),
                "Lean, whole statement": ("wholestatement", ("restricted", "match", "unchecked")),
                "exact rational counterexample, Lean replays it": ("cexlean", ("direct", "necessary"))}


def _p1_tables():
    import importlib.util
    spec = importlib.util.spec_from_file_location("p1_tables_pn", DIFFERENTIAL / "p1_tables.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _p1_keys() -> dict:
    keys = {"p1.rerun.tree": ("p1_eval", "tree"), "p1.cpu": ("p1_eval", "cpu"), "p1.cpus": ("p1_eval", "cpus"),
            "p1.z3.version": ("p1_eval", "z3"), "p1.cvc5.version": ("p1_eval", "cvc5"),
            "p1.solver.limit": ("p1_eval", "limit"), "p1.rerun.minutes": ("p1_eval", "minutes"),
            "p1.full.orig.tree": ("p1_eval", "full orig tree")}
    for name in P1_SETS:
        for f in ("cases", "changed", "unexplained", "disagreements"):
            keys[f"p1.{name}.{f}"] = ("p1_eval", f"{name} {f}")
    for i in P1_KIND_IDS.values():
        fields = ["claims"] + [f"{c}.{b}" for c in ("orig", "head") for b in ("V", "R", "U", "O")] + ["ck.med", "ck.max"]
        fields += [f"{n}.{x}" for n in ("z3", "cvc5") for x in ("med", "max", "decided", "asked")]
        for f in fields:
            keys[f"p1.full.{i}.{f}"] = ("p1_eval", f"{i} {f.replace('.', ' ')}")
    keys["p1.lean.host"], keys["p1.lean.cpus"] = ("p1_eval", "lean host"), ("p1_eval", "lean cpus")
    for i in P1_KIND_IDS.values():
        for f in ("med", "max", "n", "notacc"):
            keys[f"p1.lean.{i}.{f}"] = ("p1_eval", f"{i} lean {f}")
    for i in (*P1_LEVELS.values(), "total", "units"):
        keys[f"p1.assure.{i}"] = ("p1_eval", f"assure {i}")
    for i, subs in P1_SUBLEVELS.values():
        for s in (*subs, *(("lamonly",) if i == "wholestatement" else ())):
            keys[f"p1.assure.{i}.{s}"] = ("p1_eval", f"assure {i} {s}")
    return keys


NUMBERS.update(_p1_keys())
NUMBERS_TEX = HERE / "numbers.tex"


# Keys generated for a sentence the paper does not have yet: defined in numbers.tex, used by no \rn. The test that
# every key is printed excepts exactly these, so the list has to shrink when the sentence is written. Now: the keys of
# the P1 evaluation table (p1_eval), which the workshop paper's p1_eval_table.tex prints through \rv and which no
# main.tex inputs yet (the workshop paper is being restructured; the long paper does not print them).
NOT_YET_PRINTED = tuple(_p1_keys())


def _value(key: str, output: dict) -> str:
    fn, read, *fmt = NUMBERS[key]
    v = read(output) if callable(read) else output[read]
    f = fmt[0] if fmt else "{}"
    return f(v) if callable(f) else f.format(v)


def _numbers(outputs: dict | None = None) -> dict:
    """KEY -> (printed value, function) for every entry of NUMBERS; each function runs once (several minutes in
    all: the benchmark's checks and the Lean labels). `outputs` may hold function outputs already computed."""
    outputs = dict(outputs or {})
    for fn in dict.fromkeys(fn for fn, *_ in NUMBERS.values()):
        if fn not in outputs:
            outputs[fn] = ALL[fn]()
    return {key: (_value(key, outputs[fn]), fn) for key, (fn, *_) in NUMBERS.items()}


# How numbers.tex is checked (tests/test_paper_numbers.py, `_numbers_differing`): every function runs again and its
# values must equal the recorded ones exactly, so numbers.tex records values only and a change to a file no function
# reads (a new preregistration entry in benchmark/prereg/, say) needs no change to it. The one exception is a function
# too slow to run on every test run that no other test runs either: lean_replay (about 140 s on our 2-CPU VM; the
# next slowest, bench_lean_labels at about 90 s, is run by other tests of the session anyway). It is checked through a
# sha256 of exactly the files it reads, listed here, recorded in numbers.tex with a sha256 of its values; it runs
# again only when one of those files changed.
HASHED = {"lean_replay": (
    "physverify",                   # the checker and the judge's Lean statements (lean_cert, lean_planner)
    "schemes",                      # the example specs it checks
    "lean",                         # the Lean project the statements are written for
    "pyproject.toml", "uv.lock",    # the locked environment
    "papers/scheme-claims/paper_numbers.py", "papers/scheme-claims/measure_lean.py",
    "papers/scheme-claims/lean_measured_b2cafbe.json")}     # PAPER_STORE, the measured run it replays
_SKIP = {"__pycache__", ".lake", ".pytest_cache", ".git", "build_certs"}     # caches and Lean scratch (.gitignore)


def _inputs_sha256(fn: str) -> str:
    """sha256 over the path and bytes of every file in HASHED[fn] (untracked files too)."""
    h = hashlib.sha256()
    for rel in HASHED[fn]:
        p = ROOT / rel
        files = [p] if p.is_file() else []
        for d, dirs, names in os.walk(p):
            dirs[:] = sorted(x for x in dirs if x not in _SKIP)
            files += [Path(d) / n for n in sorted(names) if not n.endswith(".pyc")]
        for f in files:
            h.update(str(f.relative_to(ROOT)).encode() + b"\0" + hashlib.sha256(f.read_bytes()).digest())
    return h.hexdigest()


_PNSET = re.compile(r"^\\pnset\{([^}]+)\}\{(.*)\}\{paper_numbers\.py::(\w+)\}$", re.M)
_INPUTS = re.compile(r"^% inputs (\w+) ([0-9a-f]{64}) values ([0-9a-f]{64})$", re.M)


def _pnset(key: str, v: str, fn: str) -> str:
    return f"\\pnset{{{key}}}{{{v}}}{{paper_numbers.py::{fn}}}"


def _values_sha256(fn: str, numbers: dict) -> str:
    """sha256 over the \\pnset lines of function fn (a hand edit of one of its values changes it)."""
    return hashlib.sha256("\n".join(_pnset(k, v, f) for k, (v, f) in numbers.items() if f == fn).encode()).hexdigest()


def _numbers_tex(outputs: dict | None = None, numbers: dict | None = None, inputs: dict | None = None) -> str:
    """numbers.tex: one \\pnset{KEY}{value}{paper_numbers.py::function} per entry of NUMBERS, after one line per
    function of HASHED: the sha256 of its inputs when it ran and of its values. main.tex inputs it and prints a value
    only through \\rn{KEY}; tests/test_paper_numbers.py fails if the file drifts from this (`_numbers_differing`)."""
    fns = dict.fromkeys(fn for fn, *_ in NUMBERS.values())
    if inputs is None:
        inputs = {fn: _inputs_sha256(fn) for fn in fns if fn in HASHED}    # before the functions run
    if numbers is None:
        numbers = _numbers(outputs)
    body = [f"% inputs {fn} {inputs[fn]} values {_values_sha256(fn, numbers)}" for fn in fns if fn in HASHED]
    body += [_pnset(key, v, fn) for key, (v, fn) in numbers.items()]
    return "\n".join(["% generated from the functions of paper_numbers.py by `paper_numbers.py --write-table`; "
                      "do not edit", *body]) + "\n"


def _numbers_differing(text: str, compute=None) -> tuple[dict, list]:
    """Compare numbers.tex (`text`) with what paper_numbers.py gives now: every function runs again, except a
    function of HASHED whose inputs hash as recorded (it gave its recorded values from these very files, and the
    values sha256 on its line catches a hand edit of them). Returns ({KEY: (recorded, now)} for every key that
    differs, the functions that ran). `compute(fn)` runs a function (default: ALL[fn]()). Raises ValueError if the
    file is not one `_numbers_tex` writes."""
    compute = compute or (lambda fn: ALL[fn]())
    recorded = {k: (v, fn) for k, v, fn in _PNSET.findall(text)}
    inputs = {fn: h for fn, h, _ in _INPUTS.findall(text)}
    fns = dict.fromkeys(fn for fn, *_ in NUMBERS.values())
    if (list(recorded) != list(NUMBERS) or any(fn != NUMBERS[k][0] for k, (_, fn) in recorded.items())
            or set(inputs) != set(fns) & set(HASHED) or text != _numbers_tex(numbers=recorded, inputs=inputs)):
        raise ValueError("numbers.tex is not what paper_numbers.py writes for NUMBERS (edited by hand?)")
    ran = [fn for fn in fns if fn not in HASHED or inputs[fn] != _inputs_sha256(fn)]
    outputs = {fn: compute(fn) for fn in ran}
    now = {k: _value(k, outputs[fn]) for k, (fn, *_) in NUMBERS.items() if fn in outputs}
    return {k: (recorded[k][0], v) for k, v in now.items() if v != recorded[k][0]}, ran


# The id lines of a landed Lean run: the measured commit, the store it was carried from and its date come with the
# Lean store on main, and are listed so that one command brings every id line of a new run up to date. No key
# printed is read from the git history at the head of a branch any more (until 2026-12-11 lean.main.twin and
# data.commit were, and the merge gate's rebase gave them new ids; measured_twin is now a check only).
# `paper_numbers.py --refresh-ids` rewrites only these lines, and the inputs hash of lean_replay if it moved (seconds,
# or ~2.5 min with lean_replay, not the ~20 min of --write-table); it refuses if a value would change.
ID_KEYS = ("lean.main.measured.commit", "lean.main.carried.from", "lean.main.date")


def _refresh_ids(text: str, compute=None, hash_inputs=None) -> tuple[str, dict]:
    """numbers.tex (`text`) with the lines of ID_KEYS computed again as --write-table computes them, every other
    value line as recorded. Runs only the functions that give ID_KEYS, and a function of HASHED whose inputs no
    longer hash as recorded (lean_replay, ~2.5 min: any edit under physverify/ or of this file moves its hash; its
    inputs line then gets the new hash, the values sha256 stays). Raises RefreshRefused, naming the keys, if any
    other key of the functions it ran would print another value. `compute(fn)` runs a function (default
    ALL[fn]()), `hash_inputs(fn)` hashes its inputs (default `_inputs_sha256`). Returns (the new text,
    {KEY: (recorded, now)} for the id keys that moved, plus "inputs FN" for a hash refreshed). Raises ValueError
    if `text` is not a file `_numbers_tex` writes."""
    compute = compute or (lambda fn: ALL[fn]())
    hash_inputs = hash_inputs or _inputs_sha256
    recorded = {k: (v, fn) for k, v, fn in _PNSET.findall(text)}
    inputs = {fn: h for fn, h, _ in _INPUTS.findall(text)}
    if list(recorded) != list(NUMBERS) or text != _numbers_tex(numbers=recorded, inputs=inputs):
        raise ValueError("numbers.tex is not what paper_numbers.py writes for NUMBERS (edited by hand, or a key "
                         "added?): run --write-table")
    now_inputs = {fn: hash_inputs(fn) for fn in inputs}     # before the functions run, as _numbers_tex hashes
    fns = dict.fromkeys([NUMBERS[k][0] for k in ID_KEYS] + [fn for fn in inputs if now_inputs[fn] != inputs[fn]])
    outputs = {fn: compute(fn) for fn in fns}
    now = {k: _value(k, outputs[fn]) for k, (fn, *_) in NUMBERS.items() if fn in outputs}
    moved = {k: (recorded[k][0], v) for k, v in now.items() if v != recorded[k][0]}
    values = {k: d for k, d in moved.items() if k not in ID_KEYS}
    if values:
        raise RefreshRefused("value lines would change, so this is no id refresh (run --write-table): "
                             + "; ".join(f"{k}: {a!r} -> {b!r}" for k, (a, b) in values.items()))
    new = {k: ((moved[k][1], fn) if k in moved else (v, fn)) for k, (v, fn) in recorded.items()}
    moved.update({f"inputs {fn}": (inputs[fn], now_inputs[fn]) for fn in inputs if now_inputs[fn] != inputs[fn]})
    return _numbers_tex(numbers=new, inputs=now_inputs), moved


ALL = {k: f for k, f in list(globals().items())
       if callable(f) and not k.startswith("_") and getattr(f, "__module__", "") == __name__}


class RefreshRefused(ValueError):
    """A value line of numbers.tex would change: --write-table is needed, not an id refresh. (Defined after ALL,
    which would otherwise take the class for a number function.)"""


if __name__ == "__main__":
    if sys.argv[1:] == ["--refresh-ids"]:
        try:
            text, moved = _refresh_ids(NUMBERS_TEX.read_text())
        except RefreshRefused as e:
            sys.exit(f"refused: {e}")
        NUMBERS_TEX.write_text(text)
        for k, (a, b) in moved.items():
            print(f"{k}: {a} -> {b}")
        print(f"numbers.tex: {len(moved)} line(s) refreshed, no value moved")
        sys.exit(0)
    if sys.argv[1:] == ["--write-table"]:
        CLAIM_KINDS_TEX.write_text(_claim_kinds_tex())
        outside = outside_dev()
        OUTSIDE_GAPS_TEX.write_text(_outside_gaps_tex(outside))
        OUTSIDE_PROPERTY_TEX.write_text(_outside_property_tex(outside))
        rows = _bench_rows()
        BENCH_TEX.write_text(_bench_tex(rows))
        BENCH_COUNTS_TEX.write_text(_bench_counts_tex(rows))
        LEAN_TEX.write_text(_lean_measured_tex())
        V2_TOPIC_TEX.write_text(_v2_topic_tex())
        EXAMPLE_SENTENCE_FILE.write_text(_outside_example_sentence_tex())
        EXAMPLE_TABLE_FILE.write_text(_outside_example_table_tex())
        UNITS_SENTENCE_FILE.write_text(_units_sentence_tex())
        UNITS_TABLE_FILE.write_text(_units_table_tex())
        POLICY_READING_FILE.write_text(_policy_reading_tex())
        VERDICT_WORDS_FILE.write_text(_verdict_words_tex())
        CLAIM_FAMILIES_FILE.write_text(_claim_families_tex())
        UNSTATABLE_FILE.write_text(_unstatable_tex())
        PRINTED_FILE.write_text(_printed_statements_tex())
        PRINTED_HELDOUT_FILE.write_text(_printed_statements_tex(heldout=True))
        STATED_FILE.write_text(_outside_stated_tex())
        FUNNEL_TEX.write_text(_funnel_tex())
        V3_EXAMPLE_FILE.write_text(_v3_example_tex())
        TIMELINE_FILE.write_text(_timeline_tex())
        EXCERPT_FILE.write_text(_rusanov_excerpt_tex())
        FARKAS_FILE.write_text(_farkas_identity_tex())
        LW_TV_TEX.write_text(_lw_tv_tex())
        RUSANOV_C1_TEX.write_text(_rusanov_c1_tex())
        RUSANOV_SHARP_TEX.write_text(_rusanov_sharp_tex())
        RUSANOV_LINE_TEX.write_text(_rusanov_line_tex())
        DIFFERENTIAL_BAR_TEX.write_text(_differential_bar_tex())
        PRINTED_INTERVAL_TEX.write_text(_printed_interval_tex())
        IV_FAULT_TEX.write_text(_iv_fault_tex())
        DEVRERUN_SIX_FILE.write_text(_devrerun_six_tex())
        XC_UNKNOWN_FILE.write_text(_xc_unknown_tex())
        NUMBERS_TEX.write_text(_numbers_tex({"outside_dev": outside}))
        sys.exit(0)
    for name in sys.argv[1:] or ALL:
        for k, v in ALL[name]().items():
            print(f"{name}.{k}: {v}")
