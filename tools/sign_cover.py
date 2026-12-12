"""Usage: uv run python tools/sign_cover.py emit DIR | ingest RESULTS | table [--check] [--store STORE]

The cover of the sign cells, kernel-checked, and the assurance level of every verdict of the scheme-claims paper.

`checks.sign_cells` removes every |x| = sqrt(x^(2k)) from an expression by splitting into sign cases: on the closed
cell {a >= 0 for a in atoms} the expression equals the cell's polynomial. The per-cell facts of `monotonicity`
(every scaled partial of H >= 0 on the cell and the CFL region) are Lean theorems (`lean_cert.cell_obligations`);
that the cells cover the domain, and that H equals the cell polynomial on its cell, was argued in Python only.

Here:
- `split_tree(cells)` rebuilds the binary split tree the cells are the leaves of (a node splits on x into
  {x >= 0} and {-x >= 0}, a leaf is a cell's index) from the cells alone, and refuses a list that is not the leaf
  set of such a tree (a missing or extra cell, a split with one side only). `sign_cells` is not changed.
- `GENERIC` is the Lean part stated once: the split-tree type, `cover` (every point lies on the closed cell of some
  leaf, by induction with le_total) and `whole` (a property shown on every leaf's cell holds everywhere, through
  `cover`). It is put in front of every generated file (the preamble of `lean_backend.check_batch`), not in lean/:
  an edit under lean/ moves the Lean key of the paper's measured stores.
- `whole_obligation(spec, r)` states ONE theorem per monotonicity verdict over the whole domain (lam > 0 and the CFL
  region): at every point there is a cell whose atoms hold there, on which H (with |x| as Real.sqrt (x ^ 2), as the
  other statements write it) equals the cell polynomial, and every partial of that polynomial is >= 0 there. The
  proof follows the tree through `whole`; per leaf it proves the rewrite (each square root equals its atom, which
  is >= 0 on the cell) and the check's per-cell fact (the same statement and planner proof as
  `lean_cert.cell_obligations`), moved from the scaled variables w = lam*u back to u.
  Not in Lean: the step from "partials of the cell polynomials >= 0" to "H is non-decreasing" (H is continuous
  and piecewise polynomial; `checks.monotonicity`'s docstring), which is the same for the per-cell label.
- `ingest` reads the results of running the emitted files and judges each with `lean_backend.check_batch` itself
  (its `_run` answered from the record), so acceptance is the checker's own rule; `table` writes the assurance of
  every verdict of the paper's store (MAIN_STORE) to benchmark/sign_cover/ASSURANCE.md; `table --store
  papers/scheme-claims/lean_measured_b2cafbe.json` the same for the pinned run (PAPER_STORE, whose verdicts the
  workshop paper's Lean numbers are about) to ASSURANCE_PIN.md. The levels are assigned the same way for both
  (`level_rows`, `level`); the whole-domain theorem of a unit is the one of lean_results.json whose text the unit's
  current spec gives (the same texts for both stores: they have the same per-cell units).
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from physverify import lean_backend  # noqa: E402
from physverify.schemes import checks, lean_cert, lean_planner, poly as P  # noqa: E402
from physverify.schemes.lean_cert import Unsupported, poly_lean, real  # noqa: E402

OUT = ROOT / "benchmark" / "sign_cover"
RESULTS = OUT / "lean_results.json"
TABLE = OUT / "ASSURANCE.md"
LEAN_WHOLE = "proven (Lean, whole domain)"
MODULE, OPENS = "PhysVerify.Scheme", "PhysVerify PhysVerify.Scheme"
POINT = "ℝ × ℝ × ℝ × ℝ"                                  # (lam, um1, u0, up1)
ORDER = ("lam", "um1", "u0", "up1")
PROJ = {"lam": "p.1", "um1": "p.2.1", "u0": "p.2.2.1", "up1": "p.2.2.2"}

GENERIC = """\
namespace SignCover

/-- A split tree over points of type V: a node splits on x into the closed halves {0 ≤ x} and {0 ≤ -x};
a leaf is the index of a cell. -/
inductive SplitTree (V : Type) where
  | leaf : Nat → SplitTree V
  | node : (V → ℝ) → SplitTree V → SplitTree V → SplitTree V

/-- The leaves, each with the atoms of its path (root first). -/
def SplitTree.paths {V : Type} : SplitTree V → List (Nat × List (V → ℝ))
  | .leaf i => [(i, [])]
  | .node x p n => (p.paths.map fun c => (c.1, x :: c.2)) ++ (n.paths.map fun c => (c.1, (fun v => -x v) :: c.2))

/-- The cells of the leaves cover every point. -/
theorem cover {V : Type} (t : SplitTree V) (v : V) : ∃ c ∈ t.paths, ∀ a ∈ c.2, 0 ≤ a v := by
  induction t with
  | leaf i => exact ⟨(i, []), by simp [SplitTree.paths], by simp⟩
  | node x p n ihp ihn =>
    rcases le_total 0 (x v) with h | h
    · obtain ⟨c, hc, ha⟩ := ihp
      refine ⟨(c.1, x :: c.2), ?_, ?_⟩
      · simp only [SplitTree.paths, List.mem_append, List.mem_map]
        exact Or.inl ⟨c, hc, rfl⟩
      · intro a ha'
        rcases List.mem_cons.mp ha' with rfl | ha'
        · exact h
        · exact ha a ha'
    · obtain ⟨c, hc, ha⟩ := ihn
      refine ⟨(c.1, (fun v => -x v) :: c.2), ?_, ?_⟩
      · simp only [SplitTree.paths, List.mem_append, List.mem_map]
        exact Or.inr ⟨c, hc, rfl⟩
      · intro a ha'
        rcases List.mem_cons.mp ha' with rfl | ha'
        · show 0 ≤ -x v
          linarith
        · exact ha a ha'

/-- Q on the cell of every leaf, the cell being ctx and the atoms of the path. -/
def SplitTree.Under {V : Type} (Q : V → Prop) : SplitTree V → (V → Prop) → Prop
  | .leaf _, ctx => ∀ v, ctx v → Q v
  | .node x p n, ctx => p.Under Q (fun v => ctx v ∧ 0 ≤ x v) ∧ n.Under Q (fun v => ctx v ∧ 0 ≤ -x v)

theorem under_paths {V : Type} (t : SplitTree V) (Q : V → Prop) (ctx : V → Prop) (h : t.Under Q ctx) :
    ∀ c ∈ t.paths, ∀ v, ctx v → (∀ a ∈ c.2, 0 ≤ a v) → Q v := by
  induction t generalizing ctx with
  | leaf i =>
    intro c _ v hv _
    exact h v hv
  | node x p n ihp ihn =>
    intro c hc v hv ha
    simp only [SplitTree.paths, List.mem_append, List.mem_map] at hc
    rcases hc with ⟨d, hd, rfl⟩ | ⟨d, hd, rfl⟩
    · exact ihp _ h.1 d hd v ⟨hv, ha x (by simp)⟩ (fun a ha' => ha a (List.mem_cons_of_mem _ ha'))
    · exact ihn _ h.2 d hd v ⟨hv, ha (fun v => -x v) (by simp)⟩ (fun a ha' => ha a (List.mem_cons_of_mem _ ha'))

/-- Q shown on the cell of every leaf holds on all of ctx (through `cover`). -/
theorem whole {V : Type} (t : SplitTree V) (Q : V → Prop) (ctx : V → Prop) (h : t.Under Q ctx) :
    ∀ v, ctx v → Q v := by
  intro v hv
  obtain ⟨c, hc, ha⟩ := cover t v
  exact under_paths t Q ctx h c hc v hv ha

end SignCover
"""
PREAMBLE = lean_cert.PREAMBLE + "\n\n" + GENERIC


# ---------------------------------------------------------------- the split tree

def split_tree(cells: list, depth: int = 0, idx: list | None = None):
    """The binary split tree whose leaves are `cells` [(poly, atoms)] (atoms = the path, root first):
    ("leaf", i) or ("node", x, pos, neg) with pos the side x >= 0. ValueError unless the cells are exactly the
    leaves of such a tree: every split has both sides, x and -x, and every leaf is one cell."""
    idx = list(range(len(cells))) if idx is None else idx
    if not idx:
        raise ValueError("a split with an empty side: a cell is missing")
    deeper = [i for i in idx if len(cells[i][1]) > depth]
    if not deeper:
        if len(idx) != 1:
            raise ValueError(f"cells {idx} have the same path")
        return ("leaf", idx[0])
    if len(deeper) != len(idx):
        raise ValueError(f"cell {sorted(set(idx) - set(deeper))[0]} ends where others go on splitting")
    x = cells[idx[0]][1][depth]
    pos = [i for i in idx if cells[i][1][depth] == x]
    neg = [i for i in idx if cells[i][1][depth] == P.scale(x, -1)]
    if len(pos) + len(neg) != len(idx):
        raise ValueError(f"cells {idx} do not split on one atom at depth {depth}")
    return ("node", x, split_tree(cells, depth + 1, pos), split_tree(cells, depth + 1, neg))


def leaves(tree, path=()) -> list:
    """[(cell index, path atoms)] in the tree's left-to-right order."""
    if tree[0] == "leaf":
        return [(tree[1], list(path))]
    _, x, pos, neg = tree
    return leaves(pos, (*path, x)) + leaves(neg, (*path, P.scale(x, -1)))


def sign_tree(e):
    """(cells, tree) for expression e: `checks.sign_cells(e)` unchanged, and its split tree. Checked: the
    leaves, ordered by index, are exactly the cells, with the same atoms in the same order."""
    cells = checks.sign_cells(e)
    tree = split_tree(cells)
    got = sorted(leaves(tree), key=lambda t: t[0])
    if [i for i, _ in got] != list(range(len(cells))) or any(a != cells[i][1] for i, a in got):
        raise ValueError("the tree's leaves are not the cells")
    return cells, tree


# ---------------------------------------------------------------- the whole-domain theorem (monotonicity)

def _sqrt_nodes(e, out: list) -> list:
    """The sqrt nodes of e, inner ones first (post-order)."""
    for a in e.args:
        if hasattr(a, "kind"):
            _sqrt_nodes(a, out)
    if e.kind == "sqrt":
        out.append(e)
    return out


def _hook(assign):
    """`checks.sign_cells`' sqrt hook (the value of |x| on the cell given by `assign`)."""
    def h(node, rec):
        a = node.args[0]
        if a.kind != "powi" or a.q % 2:
            raise P.Undecided("square root of something other than an even power")
        x = P.power(rec(a.args[0]), a.q // 2)
        if set(x) <= {()}:
            return P.const(abs(x.get((), Fraction(0))))
        for key, sgn in ((checks._key(x), 1), (checks._key(P.scale(x, -1)), -1)):
            if key in assign:
                return P.scale(x, sgn * assign[key][1])
        raise checks._Split(x)
    return h


def _assign(atoms: list) -> dict:
    """The assignment of `sign_cells` behind a cell's atoms (key of the split polynomial -> (x, sign)): an atom
    is x (sign 1) or -x (sign -1) for the x split on; `_hook` only reads the product x*sign, the atom itself."""
    return {checks._key(a): (a, 1) for a in atoms}


def _real_sub(e, names: dict, values: dict) -> str:
    """`lean_cert.real(e)` with every sqrt node printed as its value on the cell (`values`: id -> Lean text)."""
    k, a = e.kind, e.args
    r = lambda x: _real_sub(x, names, values)
    if k == "sqrt":
        return f"({values[id(e)]})"
    if k == "var":
        return names[e.name]
    if k == "lit":
        return lean_cert.rat(e.q)
    if k == "neg":
        return f"(-{r(a[0])})"
    if k in ("add", "sub", "mul"):
        return f"({r(a[0])} {dict(add='+', sub='-', mul='*')[k]} {r(a[1])})"
    if k == "div":
        return f"({r(a[0])} / {r(a[1])})"
    if k == "powi":
        return f"(({r(a[0])})⁻¹ ^ ({-e.q} : ℕ))" if e.q < 0 else f"({r(a[0])} ^ ({e.q} : ℕ))"
    raise Unsupported(f"{k} is not in the scheme fragment")


def _indent(text: str, n: int) -> str:
    return "\n".join(" " * n + line for line in text.strip().splitlines())


def _scaled_args(vs: list, names: dict) -> str:
    """The arguments of a cell statement over sorted `vs` (lam, w_*), at w = lam*u."""
    inv = {w: x for x, w in checks.SCALED.items()}
    return " ".join(names["lam"] if v == "lam" else f"({names['lam']} * {names[inv[v]]})" for v in vs)


def monotone_parts(spec: dict, r: dict, drop: int | None = None) -> dict:
    """Everything the whole-domain statement and proof need, re-derived from the spec as the check derives it.
    `drop`: leave cell `drop` out of the statement (the negative test; the tree still has its leaf)."""
    e = checks.update(spec)
    if checks.stencil_of(lean_cert.variables(e)) != checks.STENCIL:
        raise Unsupported("five-point updates (limiters.monotonicity_wide) are not split by sign_cells")
    cells, tree = sign_tree(e)
    c = Fraction(spec["claims"]["monotone_cfl"])
    cfl = checks._monotone_cfl_atoms(spec, c)
    goals = lean_cert._monotone_goals(spec, r)          # per cell: 1 goal (empty) or one per stencil argument
    per, k = [], 0
    for (Hc, atoms), row in zip(cells, r["witness"]["cells"], strict=True):
        n = 1 if "empty" in row else len(checks.STENCIL)
        per.append({"poly": Hc, "atoms": atoms, "empty": "empty" in row, "goals": goals[k:k + n]})
        k += n
    if k != len(goals):
        raise Unsupported("the per-cell goals do not line up with the cells")
    return {"e": e, "cells": per, "tree": tree, "cfl": cfl,
            "listed": [i for i in range(len(per)) if i != drop]}


def _disjunct(cell: dict, e, names: dict) -> str:
    roots: list = []
    parts = [f"0 ≤ {poly_lean(a, names)}" for a in cell["atoms"]]
    parts.append(f"{real(e, names, {'lam'}, roots)} = {poly_lean(cell['poly'], names)}")
    parts += [f"0 ≤ {poly_lean(P.derivative(cell['poly'], x), names)}" for x in checks.STENCIL]
    return "(" + " ∧ ".join(parts) + ")"


def _disjunction(M: dict, names: dict) -> str:
    return " ∨ ".join(_disjunct(M["cells"][i], M["e"], names) for i in M["listed"]) or "False"


def whole_statement(M: dict) -> str:
    names = {x: x for x in ORDER}
    hyps = "".join(f"0 ≤ {poly_lean(a, names)} → " for a in M["cfl"])
    return f"∀ {' '.join(ORDER)} : ℝ, 0 < lam → {hyps}{_disjunction(M, names)}"


def _tree_term(tree, names: dict) -> str:
    if tree[0] == "leaf":
        return f"(SignCover.SplitTree.leaf {tree[1]})"
    _, x, pos, neg = tree
    return (f"(SignCover.SplitTree.node (fun p : {POINT} => {poly_lean(x, names)}) "
            f"{_tree_term(pos, names)} {_tree_term(neg, names)})")


def _up(k: int, h: str) -> str:
    """Tactic for `0 ≤ X` from `h : 0 ≤ Y` where X = lam^k * Y as polynomials (k of either sign; hlam : 0 < lam)."""
    if k == 0:
        return f"linarith [{h}]"
    if k > 0:
        return (f"first | linarith [mul_nonneg (pow_nonneg hlam.le {k}) {h}] "
                f"| nlinarith [mul_nonneg (pow_nonneg hlam.le {k}) {h}, hlam]")
    return (f"first | exact (mul_nonneg_iff_of_pos_right (pow_pos hlam {-k})).mp (by linarith [{h}]) "
            f"| nlinarith [{h}, pow_pos hlam {-k}]")


def _leaf_name(tag: str, i: int) -> str:
    return f"{tag}_monotonicity_leaf{i}"


def leaf_statement(M: dict, i: int) -> str:
    """On cell i (lam > 0, the CFL region and the cell's atoms): cell i's disjunct of the whole-domain statement."""
    names = {x: x for x in ORDER}
    cell = M["cells"][i]
    hyps = "".join(f"0 ≤ {poly_lean(a, names)} → " for a in [*M["cfl"], *cell["atoms"]])
    return f"∀ {' '.join(ORDER)} : ℝ, 0 < lam → {hyps}{_disjunct(cell, M['e'], names)}"


def leaf_proof(M: dict, i: int) -> str:
    """Proof of `leaf_statement`: the check's per-cell facts moved from w = lam*u back to u, and the rewrite of H."""
    names = {x: x for x in ORDER}
    cell = M["cells"][i]
    intro = (["lam", "um1", "u0", "up1", "hlam"] + [f"hc{j}" for j in range(len(M["cfl"]))]
             + [f"b{j}" for j in range(len(cell["atoms"]))])
    lines = ["intro " + " ".join(intro), "have hl0 : lam ≠ 0 := ne_of_gt hlam"]
    src = {checks._key(a): f"b{j}" for j, a in enumerate(cell["atoms"])}
    src.update({checks._key(a): f"hc{j}" for j, a in enumerate(M["cfl"])})
    facts = []
    for g, (p, reg, hint) in enumerate(cell["goals"]):
        vs = sorted(P.variables(p).union(*(P.variables(a) for a in reg)))
        lines.append(f"have f{g} : {lean_cert.cell_statement(p, reg)} := by")
        lines.append(_indent(lean_planner.cell_proof(p, reg, hint), 2))
        args = []
        unscaled = [*cell["atoms"], *M["cfl"]]
        for a in reg:
            if a == P.var("lam"):
                args.append("hlam.le")
                continue
            hits = [(u, checks._scaled(u)[1]) for u in unscaled if checks._scaled(u)[0] == a]
            if not hits:
                raise Unsupported(f"atom {P.show(a)} of a per-cell fact has no unscaled source")
            u, kk = hits[0]
            args.append(f"(by {_up(kk, src[checks._key(u)])})")
        lines.append(f"have g{g} := f{g} {_scaled_args(vs, names)} {' '.join(args)}")
        facts.append(p)
    if cell["empty"]:
        lines.append("exfalso")
        lines.append("linarith [g0]")
        return "\n".join(lines)
    # the rewrite: every square root equals its value on the cell, inner ones first
    assign = _assign(cell["atoms"])
    values, eqs, seen = {}, [], set()
    for j, node in enumerate(_sqrt_nodes(M["e"], [])):
        v = P.from_expr(node, _hook(assign))
        values[id(node)] = poly_lean(v, names)
        base = node.args[0]
        lhs = f"Real.sqrt {_real_sub(base, names, values)}"
        if lhs in seen:
            continue
        seen.add(lhs)
        lines.append(f"have r{j} : {lhs} = {values[id(node)]} := by")
        lines.append(f"  rw [show {_real_sub(base, names, values)} = {values[id(node)]} ^ (2 : ℕ) by ring]")
        lines.append(f"  exact Real.sqrt_sq (by first | linarith [{', '.join(src.values()) or 'hlam'}] | norm_num)")
        eqs.append(f"r{j}")
    roots: list = []
    H = real(M["e"], names, {"lam"}, roots)
    lines.append(f"have heq : {H} = {poly_lean(cell['poly'], names)} := by")
    if eqs:
        lines.append(f"  rw [{', '.join(eqs)}]")
    lines.append("  first | ring1 | (field_simp; ring1)")
    for g, x in enumerate(checks.STENCIL):
        scaled, kk = checks._scaled(P.derivative(cell["poly"], x))
        if scaled != facts[g]:
            raise Unsupported("a per-cell fact is not the scaled partial")
        D = poly_lean(P.derivative(cell["poly"], x), names)
        lines.append(f"have d{g} : 0 ≤ {D} := by {_up(-kk, f'g{g}')}")
    lines.append("exact ⟨" + ", ".join([f"b{j}" for j in range(len(cell["atoms"]))] + ["heq", "d0", "d1", "d2"]) + "⟩")
    return "\n".join(lines)


def _leaf_use(M: dict, i: int, path: list, tag: str) -> str:
    """The leaf's goal `∀ v, ctx v → Q v` of `whole`, from the leaf theorem (or, for a cell left out of the
    statement, an attempt that cannot succeed: the negative test)."""
    ctx = "⟨hlam, " + ", ".join(f"hc{j}" for j in range(len(M["cfl"]))) + "⟩" if M["cfl"] else "hlam"
    for j in range(len(path)):
        ctx = f"⟨{ctx}, ha{j}⟩"
    lines = [f"rintro ⟨lam, um1, u0, up1⟩ {ctx}", "try dsimp only at *"]
    if i not in M["listed"]:
        return "\n".join(lines + ["exfalso", "linarith"])
    args = " ".join(["lam um1 u0 up1 hlam"] + [f"hc{j}" for j in range(len(M["cfl"]))]
                    + [f"(by linarith [ha{j}])" for j in range(len(path))])
    pos, n = M["listed"].index(i), len(M["listed"])
    term = f"({_leaf_name(tag, i)} {args})"
    term = term if pos == n - 1 else f"Or.inl {term}"
    for _ in range(pos):
        term = f"Or.inr ({term})"
    return "\n".join(lines + [f"exact {term}"])


def _under_proof(M: dict, tree, tag: str, path=()) -> str:
    if tree[0] == "leaf":
        return _leaf_use(M, tree[1], list(path), tag)
    _, x, pos, neg = tree
    return ("refine ⟨?_, ?_⟩\n· " + _indent(_under_proof(M, pos, tag, (*path, x)), 2)[2:]
            + "\n· " + _indent(_under_proof(M, neg, tag, (*path, P.scale(x, -1))), 2)[2:])


def whole_proof(M: dict, tag: str) -> str:
    pnames = {x: PROJ[x] for x in ORDER}
    hs = " ".join(f"hc{j}" for j in range(len(M["cfl"])))
    ctx = " ∧ ".join(["0 < p.1"] + [f"0 ≤ {poly_lean(a, pnames)}" for a in M["cfl"]])
    pack = "⟨" + ", ".join(["hlam"] + [f"hc{j}" for j in range(len(M["cfl"]))]) + "⟩"
    return (f"intro lam um1 u0 up1 hlam {hs}\n"
            f"refine SignCover.whole (V := {POINT}) {_tree_term(M['tree'], pnames)}\n"
            f"  (fun p : {POINT} => {_disjunction(M, pnames)})\n"
            f"  (fun p : {POINT} => {ctx}) ?_ (lam, um1, u0, up1) {pack}\n"
            + _under_proof(M, M["tree"], tag))


def whole_obligation(spec: dict, r: dict, tag: str, drop: int | None = None) -> list:
    """[(name, statement, proof)] for a monotonicity VERIFIED: one theorem per listed cell (its disjunct on its
    cell; separate declarations, since one proof of all of them exceeds the heartbeat cap on Rusanov's 32 cells),
    then the whole-domain theorem, last, whose proof cites them. The verdict's upgrade needs every one accepted."""
    M = monotone_parts(spec, r, drop)
    items = [(_leaf_name(tag, i), leaf_statement(M, i), leaf_proof(M, i)) for i in M["listed"]]
    return items + [(f"{tag}_monotonicity_whole", whole_statement(M), whole_proof(M, tag))]


def source(items: list) -> str:
    """The file `check_batch` writes for these theorems (the text that is hashed and run)."""
    return f"import {MODULE}\nopen {OPENS}\n\n{PREAMBLE}\n" + "".join(lean_backend._theorem(*it) + "\n" for it in items)


def sha(src: str) -> str:
    return hashlib.sha256(src.encode()).hexdigest()[:20]


# ---------------------------------------------------------------- the paper's units

def _measure_lean():
    path = ROOT / "papers" / "scheme-claims" / "measure_lean.py"
    spec = importlib.util.spec_from_file_location("measure_lean_ro", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _paper_numbers():
    path = ROOT / "papers" / "scheme-claims" / "paper_numbers.py"
    spec = importlib.util.spec_from_file_location("paper_numbers_ro", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main_store(path: Path | None = None) -> tuple[Path, dict]:
    """(path, store) of the paper's MAIN_STORE, or of the store at `path` (e.g. the pinned run PAPER_STORE)."""
    path = path or _paper_numbers().MAIN_STORE
    return path, json.loads(path.read_text())


def unit_specs(ids: set) -> dict:
    """{unit id: spec} for the scheme units of measure_lean.units() whose id is in `ids`, read as it reads them."""
    from physverify import schemes
    from physverify.schemes import bench
    ml = _measure_lean()
    out = {}
    for p in ml.scheme_paths():
        uid = str(p.relative_to(ROOT))
        if uid in ids:
            out[uid] = schemes.load(p)
    B = ROOT / "benchmark" / "scheme-claims"
    for key, spec in ml.bench_specs(B, json.loads((B / "claims.json").read_text()), bench.components):
        if f"benchmark/scheme-claims {key}" in ids:
            out[f"benchmark/scheme-claims {key}"] = spec
    rd = ml.run_dev()
    for key, spec in ml.bench_specs(rd.SPECS, rd.load(), rd.components):
        if f"benchmark/outside {key}" in ids:
            out[f"benchmark/outside {key}"] = spec
    return out


def cell_units(store: dict) -> list[str]:
    """The units whose store has a monotonicity-decided verdict with the per-cell label."""
    return sorted(uid for uid, rec in store["specs"].items()
                  if any(v["guarantee"].startswith(lean_cert.LEAN_CELLS) and v.get("lean_check") == "monotonicity"
                         for v in rec.get("claims", [])))


# the negative cases: the same theorem with one cell left out of the statement (the tree keeps its leaf), which
# Lean must reject; a point inside the left-out cell is on no listed cell (tests/test_sign_cover.py)
NEGATIVE = (("schemes/broken-burgers-nonconservative.json", 1), ("schemes/burgers-engquist-osher.json", 5))


def _checked(spec: dict) -> tuple[dict, dict]:
    from physverify import schemes
    spec = schemes.exact_numbers(spec)
    return spec, checks.monotonicity(spec)


def obligations(store: dict, negative: bool = False) -> dict:
    """{unit id: (name, statement, proof)} or {unit id: "not stated: ..."} for every per-cell monotonicity unit;
    with negative=True also {"<unit id> without cell k": (...)} for NEGATIVE."""
    ids = cell_units(store)
    specs = unit_specs(set(ids))
    out = {}
    for n, uid in enumerate(ids):
        spec, r = _checked(specs[uid])
        if r["status"] != checks.VERIFIED:
            out[uid] = f"not stated: monotonicity is {r['status']} now"
            continue
        try:
            out[uid] = whole_obligation(spec, r, f"u{n}")
        except (Unsupported, P.Undecided, ValueError, KeyError) as ex:
            out[uid] = f"not stated: {ex}"
    if negative:
        for n, (uid, k) in enumerate(NEGATIVE):
            spec, r = _checked(specs[uid])
            out[f"{uid} without cell {k}"] = whole_obligation(spec, r, f"n{n}", drop=k)
    return out


# ---------------------------------------------------------------- run records

def emit(dest: Path) -> None:
    """One .lean file per unit (the exact text check_batch would run) and jobs.json."""
    _, store = main_store()
    dest.mkdir(parents=True, exist_ok=True)
    jobs = {}
    for uid, ob in obligations(store, negative=True).items():
        if isinstance(ob, str):
            print(f"{uid}: {ob}")
            continue
        src = source(ob)
        h = sha(src)
        (dest / f"{h}.lean").write_text(src)
        jobs[h] = {"unit": uid, "name": ob[-1][0]}
        print(f"{uid}: {ob[-1][0]} -> {h}.lean ({len(src)} chars, {len(ob)} theorems)")
    (dest / "jobs.json").write_text(json.dumps(jobs, indent=1, ensure_ascii=False))


def judge(items: list, rec: dict) -> bool:
    """Acceptance by `lean_backend.check_batch` itself, its `_run` answered from the record: every theorem of
    the file accepted."""
    saved = lean_backend._run
    lean_backend._run = lambda src, timeout: (rec["exit"] == 0, rec["log"])
    try:
        out = lean_backend.check_batch(items, preamble=PREAMBLE, module=MODULE, opens=OPENS)
        return all(out[n].ok for n, _, _ in items)
    finally:
        lean_backend._run = saved


def ingest(results: Path) -> None:
    """results: a directory with <sha>.log (Lean's output), <sha>.exit and <sha>.time (wall seconds) per file."""
    _, store = main_store()
    old = json.loads(RESULTS.read_text()) if RESULTS.exists() else {"theorems": {}}
    obs = obligations(store, negative=True)
    current = {sha(source(ob)) for ob in obs.values() if not isinstance(ob, str)}
    out = {"host": json.loads((results / "host.json").read_text()) if (results / "host.json").exists() else old.get("host"),
           "theorems": {h: t for h, t in old["theorems"].items() if h in current}}
    for uid, ob in obs.items():
        if isinstance(ob, str):
            continue
        h = sha(source(ob))
        if not (results / f"{h}.exit").exists():
            continue
        rec = {"exit": int((results / f"{h}.exit").read_text().strip()), "log": (results / f"{h}.log").read_text(),
               "seconds": round(float((results / f"{h}.time").read_text().strip()), 1)}
        ok = judge(ob, rec)
        errors = [ln for ln in rec["log"].splitlines() if ": error" in ln][:5]
        out["theorems"][h] = {"unit": uid, "name": ob[-1][0], "theorems": len(ob), "status": "accepted" if ok else "rejected",
                              "exit": rec["exit"], "seconds": rec["seconds"],
                              # accepted: Lean printed only the axiom lines; rejected: errors and axiom lines (a
                              # rejected record need only stay rejected when judged again)
                              "log": rec["log"] if ok else "\n".join(
                                  ln for ln in rec["log"].splitlines() if ": error" in ln or "depends on axioms" in ln),
                              **({"errors": errors} if errors else {})}
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    RESULTS.write_text(json.dumps(out, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
    print(f"wrote {RESULTS}: {sum(t['status'] == 'accepted' for t in out['theorems'].values())} accepted of {len(out['theorems'])}")


# ---------------------------------------------------------------- the assurance table

LEVELS = ("Lean, whole domain (new)", "Lean, whole statement", "Lean, per cell + cover in Python",
          "exact Python only", "exact rational counterexample, Lean replays it",
          "exact rational counterexample, not replayed in Lean", "coefficient identities Lean-checked",
          "empirical", "UNKNOWN", "other")


def level(v: dict, whole_ok: bool) -> str:
    """The assurance level of one stored verdict."""
    g, verdict = v["guarantee"], v["verdict"]
    if verdict == "UNKNOWN":
        return "UNKNOWN"
    if g.startswith(lean_cert.LEAN_CELLS):
        return "Lean, whole domain (new)" if whole_ok else "Lean, per cell + cover in Python"
    if verdict == "REFUTED" and g.startswith("proven (Lean"):
        return "exact rational counterexample, Lean replays it"
    if verdict == "REFUTED" and g.startswith("exact"):
        return "exact rational counterexample, not replayed in Lean"
    if g.startswith("proven (Lean"):
        return "Lean, whole statement"
    if g.startswith("exact"):
        return "exact Python only"
    if g.startswith("coefficient identities"):
        return "coefficient identities Lean-checked"
    if g.startswith("empirical") or verdict in ("NOT_REFUTED", "REFUTED_EMPIRICALLY"):
        return "empirical"
    return "other"


def whole_theorems(store: dict, results: dict) -> dict:
    """{unit id: {"status", "seconds", "name", "theorems", "note"}} for the per-cell monotonicity units: the unit's
    whole-domain theorem (looked up in `results` by the sha of its text) and what the Lean run did with it. status:
    "accepted" or "rejected" (the record's, with its seconds and its count of Lean theorems in the file), "not run"
    (no record for this text) or "not stated" (no theorem); the last two have seconds None."""
    out = {}
    for uid, ob in obligations(store).items():
        if isinstance(ob, str):
            out[uid] = {"status": "not stated", "seconds": None, "name": None, "theorems": None, "note": ob}
            continue
        t = results["theorems"].get(sha(source(ob)))
        if t is None:
            out[uid] = {"status": "not run", "seconds": None, "name": ob[-1][0], "theorems": len(ob),
                        "note": "not run in Lean for this text"}
        else:
            ok = t["status"] == "accepted"
            out[uid] = {"status": "accepted" if ok else "rejected", "seconds": t["seconds"], "name": t["name"],
                        "theorems": t["theorems"],
                        "note": "accepted" if ok else "rejected: " + "; ".join(t.get("errors", []))[:300]}
    return out


def whole_status(store: dict, results: dict) -> dict:
    """{unit id: (accepted, seconds or None, note)} for the per-cell monotonicity units."""
    return {uid: (w["status"] == "accepted", w["seconds"], w["note"]) for uid, w in whole_theorems(store, results).items()}


def _other_cell_checks(store: dict, uid: str, claim: str) -> bool:
    """True if a check the verdict rests on, other than monotonicity, also carries the per-cell label."""
    from physverify.schemes import claims as C
    by = {r["check"]: r.get("guarantee", "") for r in store["specs"][uid].get("checks", [])}
    return any(by.get(c, "").startswith(lean_cert.LEAN_CELLS) for c in C.rests_on(claim, ["monotonicity"]) if c != "monotonicity")


def lifted(store: dict, uid: str, v: dict) -> bool:
    """True if the stored verdict v of unit uid is one the unit's whole-domain theorem lifts to `Lean, whole domain
    (new)` when Lean accepts it: a decided verdict with the per-cell label that rests on monotonicity and on no other
    per-cell check (the condition of table_text and level)."""
    return (v["verdict"] != "UNKNOWN" and v["guarantee"].startswith(lean_cert.LEAN_CELLS)
            and v.get("lean_check") == "monotonicity" and not _other_cell_checks(store, uid, v["claim"]))


def whole_by_kind(store: dict, results: dict) -> dict:
    """{claim kind: {unit id: whole_theorems entry, plus "verdicts": that kind's verdicts on the unit}}: which
    whole-domain theorem each lifted verdict rests on, by the verdict's claim kind (as the assurance table names it).
    Verdicts of one kind on one unit share the unit's theorem, so it is listed once; one theorem may serve several
    kinds (e.g. monotone_under_cfl and selects_entropy_solution on burgers-rusanov.json)."""
    whole, out = whole_theorems(store, results), {}
    for uid, rec in store["specs"].items():
        for v in rec.get("claims", []):
            if lifted(store, uid, v):
                e = out.setdefault(v.get("kind") or v["claim"], {}).setdefault(uid, {**whole[uid], "verdicts": []})
                e["verdicts"].append(v["verdict"])
    return out


def level_rows(path: Path | None = None) -> tuple[Path, dict, dict, list]:
    """(path, store, whole_status, rows) with one row (unit kind, claim kind, verdict, level) per stored verdict of
    the store at `path` (default MAIN_STORE), levelled by `level` exactly as the table does."""
    path, store = main_store(path)
    results = json.loads(RESULTS.read_text()) if RESULTS.exists() else {"theorems": {}}
    whole = whole_status(store, results)
    rows = []
    for uid, rec in store["specs"].items():
        for v in rec.get("claims", []):
            ok = lifted(store, uid, v) and whole.get(uid, (False,))[0]
            rows.append((rec["kind"], v.get("kind") or v["claim"], v["verdict"], level(v, ok)))
    return path, store, whole, rows


# Stores other than MAIN_STORE that have a generated table here: the scheme-claims paper's pinned run (PAPER_STORE,
# lean_measured_b2cafbe.json), the run every Lean number of the workshop paper (papers/workshop-exact-checker) is from.
PIN_TABLE = OUT / "ASSURANCE_PIN.md"


def _store_name(path: Path) -> str:
    pn = _paper_numbers()
    return {pn.MAIN_STORE: "the paper's MAIN_STORE", pn.PAPER_STORE: "the paper's pinned run, PAPER_STORE"}.get(
        path, "a store")


def table_text(path: Path | None = None) -> str:
    path, store, whole, rows = level_rows(path)
    results = json.loads(RESULTS.read_text()) if RESULTS.exists() else {"theorems": {}}
    by_unit = Counter((r[0], r[3]) for r in rows)
    per_level = Counter(r[3] for r in rows)
    per_claim = Counter((r[1], r[2], r[3]) for r in rows)
    cmd = "table" if path == _paper_numbers().MAIN_STORE else f"table --store {path.relative_to(ROOT)}"
    out = ["# Assurance per verdict", "",
           f"Generated by `uv run python tools/sign_cover.py {cmd}` from `{path.relative_to(ROOT)}` ({_store_name(path)}: "
           f"{len(store['specs'])} units, {len(rows)} verdicts) and `{RESULTS.relative_to(ROOT)}` (the Lean runs of the "
           "whole-domain theorems). Do not edit by hand; `tests/test_sign_cover.py` regenerates it.", "",
           "Levels:", "",
           f"- **Lean, whole domain (new)**: `{LEAN_WHOLE}`. One Lean theorem over lam > 0 and the CFL region: at every point "
           "some sign cell holds (the split tree and `SignCover.cover`), H with its square roots equals that cell's "
           "polynomial there, and every partial of the polynomial is >= 0 there (the check's per-cell certificate). Not in "
           "Lean: that this makes H non-decreasing (H is continuous and piecewise polynomial; the same step as for the "
           "per-cell label).",
           f"- **Lean, whole statement**: `proven (Lean)` on a VERIFIED or NOT_REFUTED verdict: the claim itself (or its "
           "class statement) is the Lean theorem.",
           f"- **Lean, per cell + cover in Python**: `{lean_cert.LEAN_CELLS}`.",
           "- **exact Python only**: an exact (rational, symbolic) Python check, no Lean theorem.",
           "- **exact rational counterexample**: REFUTED at an exact rational witness; `Lean replays it` when the negated "
           "claim (or the step identities) is a Lean theorem at that point (`proven (Lean)`).",
           "- **coefficient identities Lean-checked**, **empirical** (NOT_REFUTED, REFUTED_EMPIRICALLY and empirical "
           "labels), **UNKNOWN**: as the store labels them.", "",
           "## Counts per level", "", "| level | verdicts |", "|---|---:|"]
    out += [f"| {lv} | {per_level[lv]} |" for lv in LEVELS if per_level[lv]]
    out += [f"| total | {len(rows)} |", "", "## Counts per unit kind", "",
            "| unit kind | " + " | ".join(lv for lv in LEVELS if per_level[lv]) + " |",
            "|---|" + "---:|" * sum(1 for lv in LEVELS if per_level[lv])]
    for kind in sorted({k for k, _ in by_unit}):
        out.append(f"| {kind} | " + " | ".join(str(by_unit[kind, lv]) for lv in LEVELS if per_level[lv]) + " |")
    out += ["", "## Counts per claim and verdict", "", "| claim | verdict | level | verdicts |", "|---|---|---|---:|"]
    out += [f"| {c} | {vd} | {lv} | {n} |" for (c, vd, lv), n in sorted(per_claim.items())]
    out += ["", "## The whole-domain theorems (monotonicity, per unit)", "",
            "| unit | cells | Lean | wall s |", "|---|---:|---|---:|"]
    for uid, (ok, secs, note) in sorted(whole.items()):
        ncells = _cells_of(uid)
        out.append(f"| {uid} | {ncells} | {note} | {'' if secs is None else secs} |")
    host = results.get("host")
    if host:
        out += ["", f"Wall time: `lake env lean` on one file per unit (the generic lemmas, the per-cell facts and the "
                f"whole-domain theorem), import included, on {host.get('name', '?')} ({host.get('cpus', '?')} CPUs)."]
    out += ["", "Not covered: the per-cell label of `tvd_harten` (cells pruned when lower-dimensional, so the leaves are "
            "not a full split tree) and of `depth_positivity_exact` (square roots of g*h kept as variables, so H is not "
            "equal to the cell polynomial, only bounded through it) stays `Lean, per cell + cover in Python`.", ""]
    return "\n".join(out)


# The supplement of the workshop paper prints the pinned run's levels per claim kind and verdict from this file.
PIN_TEX = ROOT / "papers" / "workshop-exact-checker-supplement" / "assurance_by_kind.tex"


def _tex(s: str) -> str:
    return s.replace("_", r"\_\allowbreak{}")


def tex_table(path: Path) -> str:
    """The store's verdicts per (claim kind, verdict, level), as a longtable for the workshop paper's supplement:
    the rows of table_text's "Counts per claim and verdict", from the same `level_rows`."""
    path, store, _, rows = level_rows(path)
    per_claim = Counter((r[1], r[2], r[3]) for r in rows)
    out = [f"% generated by `uv run python tools/sign_cover.py table --store {path.relative_to(ROOT)}` (sign_cover.tex_table);",
           f"% do not edit. {len(store['specs'])} units, {len(rows)} verdicts; tests/test_sign_cover.py regenerates it.",
           r"\begin{longtable}{@{}p{0.31\linewidth}p{0.2\linewidth}p{0.33\linewidth}r@{}}",
           r"\toprule claim kind & verdict & level & verdicts \\ \midrule \endhead",
           r"\bottomrule \endfoot"]
    out += [rf"\code{{{_tex(c)}}} & {_tex(vd)} & {lv} & {n} \\" for (c, vd, lv), n in sorted(per_claim.items())]
    out += [rf"\midrule total & & & {len(rows)} \\", r"\end{longtable}", ""]
    return "\n".join(out)


_CELLS: dict = {}


def _cells_of(uid: str) -> int | str:
    return _CELLS.get(uid, "")


def table(check: bool = False, store: Path | None = None) -> int:
    """Write (or with check=True compare) the table of MAIN_STORE (ASSURANCE.md) or of PAPER_STORE
    (`--store papers/scheme-claims/lean_measured_b2cafbe.json`, ASSURANCE_PIN.md). Other stores are refused."""
    pn = _paper_numbers()
    path = store or pn.MAIN_STORE
    dest = {pn.MAIN_STORE: TABLE, pn.PAPER_STORE: PIN_TABLE}.get(path.resolve())
    if dest is None:
        print(f"no table for {path}: only MAIN_STORE and PAPER_STORE have one")
        return 2
    _, st = main_store(path.resolve())
    specs = unit_specs(set(cell_units(st)))
    from physverify import schemes
    for uid, spec in specs.items():
        try:
            _CELLS[uid] = len(checks.sign_cells(checks.update(schemes.exact_numbers(spec))))
        except Exception:                                     # noqa: BLE001  (a count for the table only)
            _CELLS[uid] = "?"
    files = {dest: table_text(path.resolve())}
    if dest == PIN_TABLE:
        files[PIN_TEX] = tex_table(path.resolve())
    if check:
        stale = [f for f, text in files.items() if not (f.exists() and f.read_text() == text)]
        print("up to date" if not stale else f"{', '.join(map(str, stale))} differ(s) from the generator")
        return 1 if stale else 0
    for f, text in files.items():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text)
        print(f"wrote {f}")
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "emit":
        emit(Path(sys.argv[2]))
    elif cmd == "ingest":
        ingest(Path(sys.argv[2]))
    elif cmd == "table":
        st = Path(sys.argv[sys.argv.index("--store") + 1]) if "--store" in sys.argv else None
        sys.exit(table("--check" in sys.argv, (ROOT / st) if st and not st.is_absolute() else st))
    else:
        print(__doc__)
        sys.exit(2)
