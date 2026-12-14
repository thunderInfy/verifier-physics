"""Usage: uv run python tools/sign_cover.py emit DIR | ingest RESULTS | emit-gluing DIR [UNIT] | ingest-gluing RESULTS
       | emit-harten DIR | ingest-harten RESULTS | emit-depth DIR | ingest-depth RESULTS | table [--check] [--store STORE]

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
- `harten_obligation`: the same for the per-cell verdicts of `limiters.tvd_harten`, whose split drops lower-dimensional
  cells: the split redone with nothing dropped (`harten_tree`), one theorem per half-cell, the whole-domain theorem
  through `whole`, and the local maximum principle claim from it (`emit-harten` / `ingest-harten`, records in
  lean_harten_results.json; a section of the table; an accepted claim theorem lifts the unit's
  local_max_principle_under_cfl verdicts, `CLAIM_LIFTS`). A split too large to write out (superbee's
  1444 half-cells) takes the dense route (`dense_obligation`): the check's own split, dropped cells excluded at points
  off finitely many hyperplanes, the conclusion extended to every state by continuity; emit-harten / ingest-harten
  also cover the pinned run's units (`harten_all`).
- `depth_obligation`: the same for the per-cell verdicts of `systems.depth_positivity_exact`, whose cells keep
  sqrt(g h_j) as a relaxed variable: the per-cell facts are used at that square root itself, so the cells are about
  the real state; one theorem per cell, the whole-domain theorem through `whole`, the one-step positive depth from it,
  and the claim over every step n by induction (`DEPTH_INDUCTION`) (`emit-depth` / `ingest-depth`, records in
  lean_depth_results.json; a section of the table; an accepted claim over n lifts the unit's positive_depth_under_cfl
  verdicts, `CLAIM_LIFTS`).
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
from physverify.schemes import checks, lean_cert, lean_planner, poly as P, systems  # noqa: E402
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

# The gluing step (H non-decreasing from the per-cell facts), stated once, in front of the gluing files only (not in
# lean/, for the same reason as GENERIC); it needs more of Mathlib than PhysVerify.Scheme imports.
GLUING = """\
namespace SignCover

open Set Filter Topology

/-- Step 1, local monotonicity glued: f continuous on [a, b] and monotone on some [t, c], c > t, at every
t ∈ [a, b) is monotone on [a, b]. -/
theorem monotoneOn_of_local_mono {f : ℝ → ℝ} {a b : ℝ} (hf : ContinuousOn f (Icc a b))
    (h : ∀ t ∈ Ico a b, ∃ c, t < c ∧ MonotoneOn f (Icc t c)) : MonotoneOn f (Icc a b) := by
  intro x hx y hy hxy
  have hsub : Icc x b ⊆ {z | f x ≤ f z} := by
    apply IsClosed.Icc_subset_of_forall_mem_nhdsWithin
    · have hc := (hf.mono (Icc_subset_Icc hx.1 le_rfl)).preimage_isClosed_of_isClosed isClosed_Icc
        (isClosed_Ici (a := f x))
      rw [inter_comm]
      exact hc
    · exact le_refl (f x)
    · rintro z ⟨hz, hzI⟩
      obtain ⟨c, hzc, hmono⟩ := h z ⟨le_trans hx.1 hzI.1, hzI.2⟩
      rw [mem_nhdsGT_iff_exists_Ioo_subset]
      refine ⟨c, hzc, fun w hw => ?_⟩
      have : f z ≤ f w := hmono ⟨le_rfl, hzc.le⟩ ⟨hw.1.le, hw.2.le⟩ hw.1.le
      exact le_trans hz this
  exact hsub ⟨hxy, hy.2⟩

/-- Step 1 (the generic 1D gluing lemma): f continuous on [a, b]; at every t ∈ [a, b) some p agrees with f on
(t, t + ε) ∩ (-∞, b] and is differentiable there with derivative ≥ 0. Then f is monotone on [a, b]. -/
theorem monotoneOn_of_local_deriv {f : ℝ → ℝ} {a b : ℝ} (hf : ContinuousOn f (Icc a b))
    (h : ∀ t ∈ Ico a b, ∃ ε > 0, ∃ p : ℝ → ℝ, ∀ s ∈ Ioo t (t + ε), s ≤ b →
      f s = p s ∧ DifferentiableAt ℝ p s ∧ 0 ≤ deriv p s) : MonotoneOn f (Icc a b) := by
  apply monotoneOn_of_local_mono hf
  intro t ht
  obtain ⟨ε, hε, p, hp⟩ := h t ht
  refine ⟨min (t + ε / 2) b, lt_min (by linarith) ht.2, ?_⟩
  have hin : ∀ s ∈ Ioo t (min (t + ε / 2) b), s ∈ Ioo t (t + ε) ∧ s ≤ b := fun s hs =>
    ⟨⟨hs.1, by linarith [hs.2.trans_le (min_le_left _ _)]⟩, (hs.2.trans_le (min_le_right _ _)).le⟩
  have heq : ∀ s ∈ Ioo t (min (t + ε / 2) b), f =ᶠ[𝓝 s] p := fun s hs =>
    Filter.eventuallyEq_of_mem (isOpen_Ioo.mem_nhds hs) (fun w hw => (hp w (hin w hw).1 (hin w hw).2).1)
  apply monotoneOn_of_deriv_nonneg (convex_Icc _ _)
  · exact hf.mono (Icc_subset_Icc ht.1 (min_le_right _ _))
  · rw [interior_Icc]
    intro s hs
    exact ((hp s (hin s hs).1 (hin s hs).2).2.1.congr_of_eventuallyEq (heq s hs)).differentiableWithinAt
  · rw [interior_Icc]
    intro s hs
    rw [(heq s hs).deriv_eq]
    exact (hp s (hin s hs).1 (hin s hs).2).2.2

/-- Horner evaluation c₀ + t (c₁ + t (c₂ + …)): a univariate polynomial with real coefficients. -/
def horner : List ℝ → ℝ → ℝ
  | [], _ => 0
  | c :: cs, t => c + t * horner cs t

/-- Its derivative. -/
def hornerD : List ℝ → ℝ → ℝ
  | [], _ => 0
  | _ :: cs, t => horner cs t + t * hornerD cs t

theorem hasDerivAt_horner (cs : List ℝ) (t : ℝ) : HasDerivAt (horner cs) (hornerD cs t) t := by
  induction cs with
  | nil => simpa [horner, hornerD] using hasDerivAt_const t (0 : ℝ)
  | cons c cs ih =>
    have h : HasDerivAt (fun x => c + x * horner cs x) (horner cs t + t * hornerD cs t) t := by
      have h0 := ((hasDerivAt_id' t).mul ih).const_add c
      simpa using h0
    have e : horner (c :: cs) = fun x => c + x * horner cs x := by
      funext x
      simp [horner]
    rw [e]
    exact h

theorem continuous_horner (cs : List ℝ) : Continuous (horner cs) :=
  continuous_iff_continuousAt.mpr fun t => (hasDerivAt_horner cs t).continuousAt

noncomputable def toPoly : List ℝ → Polynomial ℝ
  | [] => 0
  | c :: cs => Polynomial.C c + Polynomial.X * toPoly cs

theorem eval_toPoly (cs : List ℝ) (t : ℝ) : (toPoly cs).eval t = horner cs t := by
  induction cs with
  | nil => simp [toPoly, horner]
  | cons c cs ih => simp [toPoly, horner, ih]

/-- A polynomial that is not identically zero has no zero on some (t, t + ε). -/
theorem horner_right_isolated (cs : List ℝ) (t : ℝ) :
    ∃ ε > 0, (∀ s ∈ Ioo t (t + ε), horner cs s ≠ 0) ∨ (∀ s, horner cs s = 0) := by
  by_cases h : ∀ s, horner cs s = 0
  · exact ⟨1, one_pos, Or.inr h⟩
  · obtain ⟨s0, hs0⟩ := not_forall.mp h
    have hp : toPoly cs ≠ 0 := by
      intro hp
      apply hs0
      rw [← eval_toPoly, hp, Polynomial.eval_zero]
    have hfin : {x | horner cs x = 0}.Finite := by
      refine (Polynomial.finite_setOf_isRoot hp).subset ?_
      intro x hx
      simp only [Set.mem_setOf_eq] at hx ⊢
      rw [Polynomial.IsRoot, eval_toPoly]
      exact hx
    have hcl : IsClosed ({x | horner cs x = 0} \\ {t}) := (hfin.subset diff_subset).isClosed
    have hnot : t ∉ ({x | horner cs x = 0} \\ {t}) := fun h => h.2 rfl
    obtain ⟨ε, hε, hball⟩ := Metric.isOpen_iff.mp hcl.isOpen_compl t hnot
    refine ⟨ε, hε, Or.inl ?_⟩
    intro s hs hzero
    have hsb : s ∈ Metric.ball t ε := by
      rw [Metric.mem_ball, Real.dist_eq, abs_lt]
      constructor <;> linarith [hs.1, hs.2]
    exact hball hsb ⟨hzero, fun h' => by rw [mem_singleton_iff] at h'; linarith [hs.1]⟩

/-- A continuous function with no zero on (t, t + ε) (or none at all) that is ≥ 0 at t + ε/2 is ≥ 0 on [t, t + ε). -/
theorem nonneg_on_Ico {g : ℝ → ℝ} {t ε : ℝ} (hε : 0 < ε) (hc : Continuous g)
    (h : (∀ s ∈ Ioo t (t + ε), g s ≠ 0) ∨ (∀ s, g s = 0)) (hm : 0 ≤ g (t + ε / 2)) :
    ∀ s ∈ Ico t (t + ε), 0 ≤ g s := by
  rcases h with h | h
  · have hmI : t + ε / 2 ∈ Ioo t (t + ε) := ⟨by linarith, by linarith⟩
    have hpos : 0 < g (t + ε / 2) := lt_of_le_of_ne hm (fun e => h _ hmI e.symm)
    intro s hs
    by_contra hneg'
    have hneg : g s < 0 := not_le.mp hneg'
    have h0 : (0 : ℝ) ∈ uIcc (g s) (g (t + ε / 2)) := mem_uIcc.mpr (Or.inl ⟨hneg.le, hpos.le⟩)
    obtain ⟨r, hr, hr0⟩ := intermediate_value_uIcc hc.continuousOn h0
    have hrs : r ≠ s := fun e => by rw [e] at hr0; linarith
    have hrm : r ≠ t + ε / 2 := fun e => by rw [e] at hr0; linarith
    apply h r _ hr0
    rcases mem_uIcc.mp hr with ⟨h1, h2⟩ | ⟨h1, h2⟩
    · exact ⟨lt_of_le_of_lt hs.1 (lt_of_le_of_ne h1 (Ne.symm hrs)), by linarith⟩
    · exact ⟨by linarith, lt_of_lt_of_le (lt_of_le_of_ne h2 hrs) hs.2.le⟩
  · intro s _
    rw [h s]

/-- Every node of a split tree over ℝ is a polynomial. -/
def SplitTree.AllPoly : SplitTree ℝ → Prop
  | .leaf _ => True
  | .node x p n => (∃ cs : List ℝ, ∀ s, x s = horner cs s) ∧ p.AllPoly ∧ n.AllPoly

/-- No node changes sign on (t, t + ε) (or it is identically zero). -/
def SplitTree.Tame (t ε : ℝ) : SplitTree ℝ → Prop
  | .leaf _ => True
  | .node x p n => ((∀ s ∈ Ioo t (t + ε), x s ≠ 0) ∨ (∀ s, x s = 0)) ∧ p.Tame t ε ∧ n.Tame t ε

theorem SplitTree.tame_mono (T : SplitTree ℝ) {t ε δ : ℝ} (hδ : δ ≤ ε) (h : T.Tame t ε) : T.Tame t δ := by
  induction T with
  | leaf i => trivial
  | node x p n ihp ihn =>
    refine ⟨?_, ihp h.2.1, ihn h.2.2⟩
    rcases h.1 with h1 | h1
    · exact Or.inl fun s hs => h1 s ⟨hs.1, by linarith [hs.2]⟩
    · exact Or.inr h1

theorem SplitTree.tame_exists (T : SplitTree ℝ) (hT : T.AllPoly) (t : ℝ) : ∃ ε > 0, T.Tame t ε := by
  induction T with
  | leaf i => exact ⟨1, one_pos, trivial⟩
  | node x p n ihp ihn =>
    obtain ⟨⟨cs, hx⟩, hp, hn⟩ := hT
    obtain ⟨ε0, h0, hx0⟩ := horner_right_isolated cs t
    obtain ⟨ε1, h1, hp1⟩ := ihp hp
    obtain ⟨ε2, h2, hn2⟩ := ihn hn
    refine ⟨min ε0 (min ε1 ε2), lt_min h0 (lt_min h1 h2), ?_, ?_, ?_⟩
    · rcases hx0 with h | h
      · exact Or.inl fun s hs => by
          rw [hx s]
          exact h s ⟨hs.1, by linarith [hs.2, min_le_left ε0 (min ε1 ε2)]⟩
      · exact Or.inr fun s => by rw [hx s]; exact h s
    · exact p.tame_mono (le_trans (min_le_right _ _) (min_le_left _ _)) hp1
    · exact n.tame_mono (le_trans (min_le_right _ _) (min_le_right _ _)) hn2

theorem SplitTree.atoms_tame (T : SplitTree ℝ) (hT : T.AllPoly) {t ε : ℝ} (h : T.Tame t ε) :
    ∀ c ∈ T.paths, ∀ a ∈ c.2, Continuous a ∧ ((∀ s ∈ Ioo t (t + ε), a s ≠ 0) ∨ (∀ s, a s = 0)) := by
  induction T with
  | leaf i =>
    intro c hc a ha
    simp [SplitTree.paths] at hc
    subst hc
    simp at ha
  | node x p n ihp ihn =>
    obtain ⟨⟨cs, hx⟩, hp, hn⟩ := hT
    have hxc : Continuous x := by
      have : x = horner cs := funext hx
      rw [this]
      exact continuous_horner cs
    intro c hc a ha
    simp only [SplitTree.paths, List.mem_append, List.mem_map] at hc
    rcases hc with ⟨d, hd, rfl⟩ | ⟨d, hd, rfl⟩
    · rcases List.mem_cons.mp ha with rfl | ha'
      · exact ⟨hxc, h.1⟩
      · exact ihp hp h.2.1 d hd a ha'
    · rcases List.mem_cons.mp ha with rfl | ha'
      · refine ⟨hxc.neg, ?_⟩
        rcases h.1 with h1 | h1
        · exact Or.inl fun s hs e => h1 s hs (neg_eq_zero.mp e)
        · exact Or.inr fun s => by simp [h1 s]
      · exact ihn hn h.2.2 d hd a ha'

/-- Step 2 (the cell lemma): for a split tree whose nodes are polynomials along the line, at every t some cell
holds on all of [t, t + ε). -/
theorem SplitTree.right_cell (T : SplitTree ℝ) (hT : T.AllPoly) (t : ℝ) :
    ∃ ε > 0, ∃ c ∈ T.paths, ∀ a ∈ c.2, ∀ s ∈ Ico t (t + ε), 0 ≤ a s := by
  obtain ⟨ε, hε, hTame⟩ := T.tame_exists hT t
  obtain ⟨c, hc, ha⟩ := cover T (t + ε / 2)
  refine ⟨ε, hε, c, hc, fun a hac => ?_⟩
  obtain ⟨hcont, htame⟩ := T.atoms_tame hT hTame c hc a hac
  exact nonneg_on_Ico hε hcont htame (ha a hac)

/-- Q i on the cell of every leaf i. -/
def SplitTree.UnderI {V : Type} (Q : Nat → V → Prop) : SplitTree V → (V → Prop) → Prop
  | .leaf i, ctx => ∀ v, ctx v → Q i v
  | .node x p n, ctx => p.UnderI Q (fun v => ctx v ∧ 0 ≤ x v) ∧ n.UnderI Q (fun v => ctx v ∧ 0 ≤ -x v)

theorem underI_paths {V : Type} (t : SplitTree V) (Q : Nat → V → Prop) (ctx : V → Prop) (h : t.UnderI Q ctx) :
    ∀ c ∈ t.paths, ∀ v, ctx v → (∀ a ∈ c.2, 0 ≤ a v) → Q c.1 v := by
  induction t generalizing ctx with
  | leaf i =>
    intro c hc v hv _
    simp [SplitTree.paths] at hc
    subst hc
    exact h v hv
  | node x p n ihp ihn =>
    intro c hc v hv ha
    simp only [SplitTree.paths, List.mem_append, List.mem_map] at hc
    rcases hc with ⟨d, hd, rfl⟩ | ⟨d, hd, rfl⟩
    · exact ihp _ h.1 d hd v ⟨hv, ha x (by simp)⟩ (fun a ha' => ha a (List.mem_cons_of_mem _ ha'))
    · exact ihn _ h.2 d hd v ⟨hv, ha (fun v => -x v) (by simp)⟩ (fun a ha' => ha a (List.mem_cons_of_mem _ ha'))

/-- Steps 1 and 2 together: f continuous on [a, b]; a split tree over ℝ with polynomial nodes; on the cell of each
leaf i (within [a, b]) f equals the polynomial CS i and its derivative is ≥ 0. Then f is monotone on [a, b]. -/
theorem monotoneOn_of_cells {f : ℝ → ℝ} {a b : ℝ} (hf : ContinuousOn f (Icc a b)) (T : SplitTree ℝ)
    (hT : T.AllPoly) (CS : Nat → List ℝ)
    (hU : T.UnderI (fun i s => f s = horner (CS i) s ∧ 0 ≤ hornerD (CS i) s) (fun s => s ∈ Icc a b)) :
    MonotoneOn f (Icc a b) := by
  apply monotoneOn_of_local_deriv hf
  intro t ht
  obtain ⟨ε, hε, c, hc, hcell⟩ := T.right_cell hT t
  refine ⟨ε, hε, horner (CS c.1), fun s hs hsb => ?_⟩
  have hQ := underI_paths T _ _ hU c hc s ⟨le_trans ht.1 hs.1.le, hsb⟩
    (fun a ha => hcell a ha s ⟨hs.1.le, hs.2⟩)
  exact ⟨hQ.1, (hasDerivAt_horner _ s).differentiableAt, by rw [(hasDerivAt_horner _ s).deriv]; exact hQ.2⟩

/-- Step 3, from the axes to the componentwise order: C order-convex (its truth set an interval) and H monotone on
every segment of each axis inside C × C × C, the other two arguments fixed, give `MonotoneOn3 C H`:
H a b c ≤ H a' b c ≤ H a' b' c ≤ H a' b' c', each step on one axis segment inside the box. -/
theorem monotoneOn3_of_axes {C : ℝ → Prop} {H : ℝ → ℝ → ℝ → ℝ}
    (hC : ∀ x y z : ℝ, C x → C z → x ≤ y → y ≤ z → C y)
    (h1 : ∀ v w a b : ℝ, (∀ s ∈ Icc a b, C s ∧ C v ∧ C w) → MonotoneOn (fun s => H s v w) (Icc a b))
    (h2 : ∀ u w a b : ℝ, (∀ s ∈ Icc a b, C u ∧ C s ∧ C w) → MonotoneOn (fun s => H u s w) (Icc a b))
    (h3 : ∀ u v a b : ℝ, (∀ s ∈ Icc a b, C u ∧ C v ∧ C s) → MonotoneOn (fun s => H u v s) (Icc a b)) :
    MonotoneOn3 C H := by
  intro a b c a' b' c' ha hb hc ha' hb' hc' haa hbb hcc
  have seg : ∀ x x' : ℝ, C x → C x' → ∀ s ∈ Icc x x', C s :=
    fun x x' hx hx' s hs => hC x s x' hx hx' hs.1 hs.2
  have e1 : H a b c ≤ H a' b c :=
    h1 b c a a' (fun s hs => ⟨seg a a' ha ha' s hs, hb, hc⟩) ⟨le_rfl, haa⟩ ⟨haa, le_rfl⟩ haa
  have e2 : H a' b c ≤ H a' b' c :=
    h2 a' c b b' (fun s hs => ⟨ha', seg b b' hb hb' s hs, hc⟩) ⟨le_rfl, hbb⟩ ⟨hbb, le_rfl⟩ hbb
  have e3 : H a' b' c ≤ H a' b' c' :=
    h3 a' b' c c' (fun s hs => ⟨ha', hb', seg c c' hc hc' s hs⟩) ⟨le_rfl, hcc⟩ ⟨hcc, le_rfl⟩ hcc
  exact e1.trans (e2.trans e3)

end SignCover
"""
GIMPORTS = ("Mathlib.Analysis.Calculus.Deriv.MeanValue", "Mathlib.Algebra.Polynomial.Roots",
            "Mathlib.Topology.Order.IntermediateValue", "Mathlib.Topology.Algebra.Order.Field",
            "Mathlib.Tactic.LinearCombination")
GMODULE = MODULE + "".join(f"\nimport {m}" for m in GIMPORTS)      # check_batch writes `import {module}`
GPREAMBLE = PREAMBLE + "\n\n" + GLUING
GLUE_RESULTS = OUT / "lean_gluing_results.json"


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
    disjunct = M.get("disjunct", _disjunct)
    return " ∨ ".join(disjunct(M["cells"][i], M["e"], names) for i in M["listed"]) or "False"


# M's optional keys "order", "point", "proj", "disjunct", "leaf" (the variables, the point type, its projections, the
# disjunct of a cell and the leaf theorem's name), "hyps" (M, names -> the hypotheses after 0 < lam, as Lean text) and
# "names" (names -> names with the cells' other variables, e.g. sqrt(g h_j)) let `whole_statement`, `whole_proof` and
# the leaf goals serve other kinds than monotonicity (`harten_parts`, `depth_parts`); the defaults are monotonicity's:
# the CFL atoms, each `0 ≤ atom`, and the names as they are.
def _hyps(M: dict, names: dict) -> list:
    if "hyps" in M:
        return M["hyps"](M, names)
    return [f"0 ≤ {poly_lean(a, names)}" for a in M["cfl"]]


def whole_statement(M: dict) -> str:
    order = M.get("order", ORDER)
    names = {x: x for x in order}
    hyps = "".join(f"{h} → " for h in _hyps(M, names))
    return f"∀ {' '.join(order)} : ℝ, 0 < lam → {hyps}{_disjunction(M, names)}"


def _tree_term(tree, names: dict, point: str = POINT) -> str:
    if tree[0] == "leaf":
        return f"(SignCover.SplitTree.leaf {tree[1]})"
    _, x, pos, neg = tree
    return (f"(SignCover.SplitTree.node (fun p : {point} => {poly_lean(x, names)}) "
            f"{_tree_term(pos, names, point)} {_tree_term(neg, names, point)})")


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
    lines += _heq_lines(M["e"], cell["poly"], _hook(_assign(cell["atoms"])), names, list(src.values()))
    for g, x in enumerate(checks.STENCIL):
        scaled, kk = checks._scaled(P.derivative(cell["poly"], x))
        if scaled != facts[g]:
            raise Unsupported("a per-cell fact is not the scaled partial")
        D = poly_lean(P.derivative(cell["poly"], x), names)
        lines.append(f"have d{g} : 0 ≤ {D} := by {_up(-kk, f'g{g}')}")
    lines.append("exact ⟨" + ", ".join([f"b{j}" for j in range(len(cell["atoms"]))] + ["heq", "d0", "d1", "d2"]) + "⟩")
    return "\n".join(lines)


def _heq_lines(e, poly: P.Poly, hook, names: dict, hyps: list, positive: frozenset = frozenset({"lam"}),
               square: str = "ring", only: bool = False) -> list:
    """Tactic lines proving `heq : H = poly` on a cell: every square root equals its value on the cell (`hook`, the
    sign_cells hook of the cell's assignment), inner ones first, each >= 0 by linarith from the cell's atoms `hyps`.
    A square root whose value is itself (a cell variable printed as that root, e.g. sqrt(g h_j)) needs no rewrite.
    `positive`: the variables `real` may divide by; `square`: the tactic for `argument = value ^ 2`; `only`: linarith
    from the atoms alone (`linarith only`, much faster in a large context)."""
    values, eqs, seen, lines = {}, [], set(), []
    bare = lambda s: s.replace("(", "").replace(")", "")
    for j, node in enumerate(_sqrt_nodes(e, [])):
        v = P.from_expr(node, hook)
        values[id(node)] = poly_lean(v, names)
        base = node.args[0]
        lhs = f"Real.sqrt {_real_sub(base, names, values)}"
        if lhs in seen or bare(lhs) == bare(values[id(node)]):
            continue
        seen.add(lhs)
        lines.append(f"have r{j} : {lhs} = {values[id(node)]} := by")
        lines.append(f"  rw [show {_real_sub(base, names, values)} = {values[id(node)]} ^ (2 : ℕ) by {square}]")
        lines.append(f"  exact Real.sqrt_sq (by first | linarith{' only' if only else ''} [{', '.join(hyps) or 'hlam'}] "
                     "| norm_num)")
        eqs.append(f"r{j}")
    roots: list = []
    H = real(e, names, set(positive), roots)
    lines.append(f"have heq : {H} = {poly_lean(poly, names)} := by")
    if eqs:
        lines.append(f"  rw [{', '.join(eqs)}]")
    lines.append("  first | ring1 | (field_simp; ring1)")
    return lines


def _leaf_use(M: dict, i: int, path: list, tag: str) -> str:
    """The leaf's goal `∀ v, ctx v → Q v` of `whole`, from the leaf theorem (or, for a cell left out of the
    statement, an attempt that cannot succeed: the negative test)."""
    order = M.get("order", ORDER)
    nh = len(_hyps(M, {x: x for x in order}))
    ctx = "⟨hlam, " + ", ".join(f"hc{j}" for j in range(nh)) + "⟩" if nh else "hlam"
    for j in range(len(path)):
        ctx = f"⟨{ctx}, ha{j}⟩"
    lines = [f"rintro ⟨{', '.join(order)}⟩ {ctx}", "try dsimp only at *"]
    if i not in M["listed"]:
        return "\n".join(lines + ["exfalso", "linarith"])
    args = " ".join([f"{' '.join(order)} hlam"] + [f"hc{j}" for j in range(nh)]
                    + [f"(by linarith [ha{j}])" for j in range(len(path))])
    pos, n = M["listed"].index(i), len(M["listed"])
    term = f"({M.get('leaf', _leaf_name)(tag, i)} {args})"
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
    order, point, proj = M.get("order", ORDER), M.get("point", POINT), M.get("proj", PROJ)
    pnames = M.get("names", dict)({x: proj[x] for x in order})
    hyps = _hyps(M, pnames)
    hs = " ".join(f"hc{j}" for j in range(len(hyps)))
    ctx = " ∧ ".join(["0 < p.1"] + hyps)
    pack = "⟨" + ", ".join(["hlam"] + [f"hc{j}" for j in range(len(hyps))]) + "⟩"
    return (f"intro {' '.join(order)} hlam {hs}\n"
            f"refine SignCover.whole (V := {point}) {_tree_term(M['tree'], pnames, point)}\n"
            f"  (fun p : {point} => {_disjunction(M, pnames)})\n"
            f"  (fun p : {point} => {ctx}) ?_ ({', '.join(order)}) {pack}\n"
            + _under_proof(M, M["tree"], tag))


def whole_obligation(spec: dict, r: dict, tag: str, drop: int | None = None) -> list:
    """[(name, statement, proof)] for a monotonicity VERIFIED: one theorem per listed cell (its disjunct on its
    cell; separate declarations, since one proof of all of them exceeds the heartbeat cap on Rusanov's 32 cells),
    then the whole-domain theorem, last, whose proof cites them. The verdict's upgrade needs every one accepted."""
    M = monotone_parts(spec, r, drop)
    items = [(_leaf_name(tag, i), leaf_statement(M, i), leaf_proof(M, i)) for i in M["listed"]]
    return items + [(f"{tag}_monotonicity_whole", whole_statement(M), whole_proof(M, tag))]


class Prefixed(list):
    """Theorems with a preamble of their own: `pre` goes after PREAMBLE, `module` names the imports."""
    pre, module = "", MODULE


def source(items: list) -> str:
    """The file `check_batch` writes for these theorems (the text that is hashed and run); for `Prefixed` theorems
    with their imports and their own preamble after PREAMBLE."""
    body = "".join(lean_backend._theorem(*it) + "\n" for it in items)
    if isinstance(items, Prefixed):
        return f"import {items.module}\nopen {OPENS}\n\n{PREAMBLE}\n\n{items.pre}\n" + body
    return f"import {MODULE}\nopen {OPENS}\n\n{PREAMBLE}\n" + body


# ---------------------------------------------------------------- the whole-domain theorem (tvd_harten)
#
# `limiters._tvd_cells` splits the five-point update into sign cells (`limiters.cells`) and each cell once more by the
# sign s of the upwind difference delta; it drops (prunes) a node of the split, with everything below it, and a half,
# when a Farkas certificate shows it lies in a hyperplane. Every atom is a homogeneous linear form, so no cell is
# empty: a pruned cell is lower-dimensional, not void. Here the split is redone without dropping anything
# (`harten_tree`), so the leaves are a full split tree and `SignCover.whole` applies unchanged. Each leaf is a half-cell:
# on it H equals the cell polynomial, and Harten's two conditions (C >= 0 and C <= 1 with the upwind split) are
# proven for every nu in the claimed range by the same planner as `lean_cert.cell_obligations`, from a Farkas
# certificate in nu: the check's own for a retained half (the statement of its per-cell theorem), a fresh one for a
# pruned leaf (`limiters.farkas_in_nu` on the leaf; none found -> no theorem).

HORDER = ("lam", *checks.STENCIL5)
HPOINT = "ℝ × ℝ × ℝ × ℝ × ℝ × ℝ"                    # (lam, um2, um1, u0, up1, up2)
HPROJ = {"lam": "p.1", "um2": "p.2.1", "um1": "p.2.2.1", "u0": "p.2.2.2.1", "up1": "p.2.2.2.2.1", "up2": "p.2.2.2.2.2"}


def harten_tree(e) -> tuple[list, tuple]:
    """(halves, tree) for the update e: the split of `limiters.cells(e)` with nothing dropped, each sign leaf split
    once more on the upwind difference (`delta`, set by the caller through `halves_of`). Here: the sign leaves
    [{"poly", "atoms", "assign", "pruned"}] (pruned: at or below a node `limiters._cells` drops) and the sign tree.
    Checked: the leaves that are not pruned are exactly `limiters.cells(e)`'s cells (same atoms, same order)."""
    from physverify.schemes import limiters as Lm
    e = Lm.intern(e)
    out: list = []

    def build(assign: dict, pruned: bool):
        try:
            p = Lm.normal(e, assign)
        except checks._Split as s:
            kids = []
            for sgn in (1, -1):
                a2 = {**assign, checks._key(s.p): (s.p, sgn)}
                kids.append(build(a2, pruned or Lm.lower_dimensional(Lm._atoms(a2)) is not None))
            return ("node", s.p, *kids)
        out.append({"poly": p, "atoms": Lm._atoms(assign), "assign": assign, "pruned": pruned})
        return ("leaf", len(out) - 1)

    tree = build({}, False)
    kept = sorted(tuple(map(checks._key, c["atoms"])) for c in out if not c["pruned"])
    if kept != sorted(tuple(map(checks._key, c["atoms"])) for c in Lm.cells(e)["cells"]):
        raise ValueError("the unpruned split does not keep limiters.cells' cells")
    return out, tree


def harten_parts(spec: dict, r: dict, drop: int | None = None) -> dict:
    """Everything the whole-domain TVD-cell statement and proof need (the `M` of `whole_statement`/`whole_proof`):
    one leaf per half-cell of the unpruned split, the CFL region lo <= a*lam <= hi as two atoms, and per leaf the two
    Harten conditions with their nu-form goals (`lean_cert._tvd_goals`' formulas) and whether the check kept it."""
    from physverify.schemes import limiters as Lm
    lo, hi = Lm._tvd_range(spec)
    a = Lm._advection(spec)
    e = checks.update(spec)
    if r["check"] != "tvd_harten" or r["status"] != checks.VERIFIED or "cells" not in r["witness"]:
        raise Unsupported("no sign-cell certificate of tvd_harten")
    signs, stree = harten_tree(e)
    delta = P.add(P.var("u0"), P.var("um1"), -1) if a > 0 else P.add(P.var("up1"), P.var("u0"), -1)
    nu_atoms = [P.add(Lm.NU, P.const(lo), -1), P.add(P.const(hi), Lm.NU, -1)]
    halves = []
    for c in signs:
        N, Nl = Lm._in_nu(P.add(c["poly"], P.var("u0"), -1), a), P.add(c["poly"], P.var("u0"), -1)
        for s in (1, -1):
            sd = P.scale(delta, s)
            atoms = c["atoms"] + [sd]
            kept = not c["pruned"] and Lm.lower_dimensional(atoms) is None
            if a > 0:
                goals, conds = [P.scale(N, -s), P.scale(P.add(N, delta), s)], [P.scale(Nl, -s), P.scale(P.add(Nl, delta), s)]
            else:
                goals, conds = [P.scale(N, s), P.scale(P.add(delta, N, -1), s)], [P.scale(Nl, s), P.scale(P.add(delta, Nl, -1), s)]
            if not kept and any(Lm.farkas_in_nu(g, atoms, lo, hi) is None for g in goals):
                raise Unsupported(f"farkas_in_nu finds no certificate on dropped half-cell {len(halves)} of the "
                                  f"unpruned split ({len(signs)} sign leaves, {sum(c['pruned'] for c in signs)} "
                                  "of them dropped)")
            halves.append({"poly": c["poly"], "atoms": atoms, "assign": c["assign"], "kept": kept, "conds": conds,
                           "goals": [(g, atoms + nu_atoms, {"nu_interval": (lo, hi), "cell_atoms": atoms}) for g in goals]})

    def with_halves(t):
        if t[0] == "leaf":
            return ("node", delta, ("leaf", 2 * t[1]), ("leaf", 2 * t[1] + 1))
        return ("node", t[1], with_halves(t[2]), with_halves(t[3]))

    kept_goals = [g for h in halves if h["kept"] for g in h["goals"]]
    want = lean_cert._tvd_goals(spec, r)
    if sorted((P.show(p), tuple(map(P.show, at))) for p, at, _ in kept_goals) != sorted(
            (P.show(p), tuple(map(P.show, at))) for p, at, _ in want):
        raise ValueError("the kept halves' goals are not lean_cert._tvd_goals'")
    cfl = [P.add(P.scale(P.var("lam"), a), P.const(lo), -1), P.add(P.const(hi), P.scale(P.var("lam"), a), -1)]
    return {"e": e, "cells": halves, "tree": with_halves(stree), "cfl": cfl, "a": a, "lo": lo, "hi": hi,
            "listed": [i for i in range(len(halves)) if i != drop], "order": HORDER, "point": HPOINT, "proj": HPROJ,
            "disjunct": _harten_disjunct, "leaf": _harten_leaf_name}


def _harten_leaf_name(tag: str, i: int) -> str:
    return f"{tag}_tvd_harten_leaf{i}"


def _harten_disjunct(half: dict, e, names: dict) -> str:
    roots: list = []
    parts = [f"0 ≤ {poly_lean(x, names)}" for x in half["atoms"]]
    parts.append(f"{real(e, names, {'lam'}, roots)} = {poly_lean(half['poly'], names)}")
    parts += [f"0 ≤ {poly_lean(c, names)}" for c in half["conds"]]
    return "(" + " ∧ ".join(parts) + ")"


def harten_leaf_statement(M: dict, i: int) -> str:
    names = {x: x for x in HORDER}
    half = M["cells"][i]
    hyps = "".join(f"0 ≤ {poly_lean(x, names)} → " for x in [*M["cfl"], *half["atoms"]])
    return f"∀ {' '.join(HORDER)} : ℝ, 0 < lam → {hyps}{_harten_disjunct(half, M['e'], names)}"


def harten_leaf_proof(M: dict, i: int, only: bool = False) -> str:
    """Per goal the per-cell fact (`lean_cert.cell_statement` in nu, the planner's proof) taken at nu = a*lam, then
    the rewrite of H on the cell and the two conditions in lam. `only` (the dense route): each linarith outside the
    per-cell facts uses only the hypotheses it needs (`linarith only`), with the earlier forms as fallbacks."""
    from physverify.schemes import limiters as Lm
    names = {x: x for x in HORDER}
    half = M["cells"][i]
    m = len(half["atoms"])
    lines = ["intro " + " ".join([*HORDER, "hlam", "hc0", "hc1"] + [f"b{j}" for j in range(m)])]
    for g, (p, atoms, hint) in enumerate(half["goals"]):
        lines.append(f"have f{g} : {lean_cert.cell_statement(p, atoms)} := by")
        lines.append(_indent(lean_planner.cell_proof(p, atoms, hint), 2))
        vs = sorted(P.variables(p).union(*(P.variables(x) for x in atoms)))
        args = [f"({lean_cert.rat(M['a'])} * lam)" if v == "nu" else v for v in vs]
        o = " only" if only else ""
        args += [f"b{j}" for j in range(m)] + [f"(by linarith{o} [hc0])", f"(by linarith{o} [hc1])"]
        lines.append(f"have g{g} := f{g} {' '.join(args)}")
        lines.append(f"have d{g} : 0 ≤ {poly_lean(half['conds'][g], names)} := by first | "
                     + (f"linarith only [g{g}] | " if only else "") + f"linarith [g{g}] | nlinarith [g{g}]")
    lines += _heq_lines(M["e"], half["poly"], Lm._hook(half["assign"]), names, [f"b{j}" for j in range(m)], only=only)
    lines.append("exact ⟨" + ", ".join([f"b{j}" for j in range(m)] + ["heq", "d0", "d1"]) + "⟩")
    return "\n".join(lines)


def _lmp_name(tag: str) -> str:
    return f"{tag}_local_max_principle"


def _lmp_range_gives_lam_nonneg(spec: dict) -> bool:
    """Whether lo <= a*lam <= hi alone gives lam >= 0 (a > 0 and lo >= 0, or a < 0 and hi <= 0)."""
    from physverify.schemes import limiters as Lm
    lo, hi = Lm._tvd_range(spec)
    a = Lm._advection(spec)
    return (a > 0 and lo >= 0) or (a < 0 and hi <= 0)


def lmp_statement(spec: dict) -> str:
    """The local maximum principle claim over the spec's closed range lo <= a*lam <= hi (claims.tvd_cfl), lam = 0
    included: `lean_cert._tvd_head` without its `0 < lam`, which the refutation side keeps (there negated, a narrower
    claim, so a stronger refutation). Where the range alone allows lam < 0, `0 ≤ lam` (dt/dx is not negative) takes
    its place. The whole-domain theorem keeps `0 < lam`; `lmp_proof` covers lam = 0 by itself."""
    roots: list = []
    H = real(checks.update(spec), {"lam": "lam", **{x: f"(w {i})" for i, x in enumerate(checks.STENCIL5)}}, {"lam"}, roots)
    head = lean_cert._tvd_head(spec).replace("0 < lam → ", "" if _lmp_range_gives_lam_nonneg(spec) else "0 ≤ lam → ", 1)
    return f"{head}PhysVerify.Scheme.LocalMaxPrinciple (fun w : Fin 5 → ℝ => {H})"


def lmp_proof(M: dict, tag: str, spec: dict) -> str:
    """lam = 0: H is w 2 (the update is u_i - lam*(...)), between any bounds of the stencil. lam > 0: from the
    whole-domain theorem at (lam, w 0, ..., w 4): on the half-cell that holds, H = the cell polynomial lies between
    u_i and its upwind neighbour (Harten's conditions), so between any bounds m, M of the stencil."""
    up = "1" if M["a"] > 0 else "3"
    nonneg = _lmp_range_gives_lam_nonneg(spec)
    lines = ["intro lam " + ("" if nonneg else "hnn ") + "hlo hhi w m M hw",
             "obtain ⟨hu0, hU0⟩ := hw 2",
             "rcases eq_or_lt_of_le (show (0 : ℝ) ≤ lam by linarith) with hz | hlam",
             "· subst hz", "  beta_reduce", "  simp only [zero_mul, sub_zero]", "  constructor <;> linarith",
             f"· have h := {tag}_tvd_harten_whole lam (w 0) (w 1) (w 2) (w 3) (w 4) hlam (by linarith) (by linarith)",
             f"  obtain ⟨hu1, hU1⟩ := hw {up}", "  beta_reduce",
             "  rcases h with " + " | ".join(["h"] * len(M["listed"]))]
    for i in M["listed"]:
        pat = ", ".join(["-"] * (len(M["cells"][i]["atoms"]) - 1) + ["hs", "heq", "d0", "d1"])
        lines += [f"  · obtain ⟨{pat}⟩ := h", "    constructor <;> linarith"]
    return "\n".join(lines)


def harten_obligation(spec: dict, r: dict, tag: str, drop: int | None = None, dense: bool | None = None) -> list:
    """[(name, statement, proof)] for a tvd_harten VERIFIED on sign cells: one theorem per half-cell of the unpruned
    split, the whole-domain theorem `<tag>_tvd_harten_whole` citing them, then (not with `drop`) the local maximum
    principle claim itself from it, last. `drop`: leave half `drop` out of the whole statement (the negative test).
    An unpruned split of more than HARTEN_FULL_MAX half-cells takes the dense route (`dense_obligation`); `dense`
    forces one route (the live Lean test runs the dense one on a small unit)."""
    if dense is None:
        dense = 2 * len(harten_tree(checks.update(spec))[0]) > HARTEN_FULL_MAX
    if dense:
        return dense_obligation(spec, r, tag, drop)
    M = harten_parts(spec, r, drop)
    items = [(_harten_leaf_name(tag, i), harten_leaf_statement(M, i), harten_leaf_proof(M, i)) for i in M["listed"]]
    items.append((f"{tag}_tvd_harten_whole", whole_statement(M), whole_proof(M, tag)))
    if drop is None:
        items.append((_lmp_name(tag), lmp_statement(spec), lmp_proof(M, tag, spec)))
    return items


# ---------------------------------------------------------------- tvd_harten: the dense route (large splits)
#
# Superbee's unpruned split has 722 sign leaves, 672 of them below a dropped node: 1444 half-cells. One disjunct per
# half with H written out (about 20k characters) makes a whole statement of about 30 MB, so the route above does not
# scale to it (and Farkas in nu finds no certificate on 12 of its dropped halves, where the condition vanishes on the
# half's span). The dense route keeps the split of `limiters._cells` itself: a dropped node, and a dropped half of a
# kept cell, is a leaf with no theorem of its own, and every kept half is a leaf with the check's per-cell theorems,
# as above. The tree is walked only at a point off the finitely many hyperplanes {x = 0}, x a node of the split or
# the upwind difference (`<tag>_tvd_harten_generic`): there a dropped leaf cannot hold (the Farkas certificate that
# dropped it puts it inside one of those hyperplanes; linarith finds it again), so a kept half holds and gives Harten's
# conditions, that is, H between u_i and its upwind neighbour. That conclusion is a closed condition on the state and
# H is continuous, so it holds at every state (`<tag>_tvd_harten_whole`): at v, the points v + t*d (d a fixed
# rational direction on none of the hyperplanes) are off all of them for every small t > 0 (`SignCover.eventually_ne`),
# and a closed set of t holding for those t holds at 0 (`SignCover.at_zero`). This is the cover argument the check
# itself gives for the dropped cells (they are lower-dimensional, and the kept closed cells cover a dense set), here
# checked by Lean. H is a definition `<tag>_H` in front of the theorems, so its text appears once.

HARTEN_FULL_MAX = 256                     # half-cells of the unpruned split above which the dense route is taken
DENSE = """\
namespace SignCover

/-- c + t * e ≠ 0 for every t > 0 close enough to 0, when e ≠ 0. -/
theorem eventually_ne (c e : ℝ) (he : e ≠ 0) :
    ∀ᶠ t in nhdsWithin (0 : ℝ) (Set.Ioi 0), c + t * e ≠ 0 := by
  rcases eq_or_ne c 0 with hc | hc
  · filter_upwards [self_mem_nhdsWithin] with t ht
    rw [hc, zero_add]
    exact mul_ne_zero (ne_of_gt ht) he
  · have h : Filter.Tendsto (fun t : ℝ => c + t * e) (nhds 0) (nhds (c + 0 * e)) :=
      ((continuous_const.add (continuous_id.mul continuous_const)).tendsto (0 : ℝ))
    rw [zero_mul, add_zero] at h
    exact nhdsWithin_le_nhds (h.eventually_ne hc)

/-- A closed set of reals that holds every t > 0 close enough to 0 holds 0. -/
theorem at_zero (S : Set ℝ) (hS : IsClosed S) (h : ∀ᶠ t in nhdsWithin (0 : ℝ) (Set.Ioi 0), t ∈ S) :
    (0 : ℝ) ∈ S :=
  hS.mem_of_tendsto (tendsto_nhdsWithin_of_tendsto_nhds Filter.tendsto_id) h

end SignCover
"""
DIMPORTS = ("Mathlib.Topology.Order.OrderClosed", "Mathlib.Topology.Algebra.Ring.Real", "Mathlib.Tactic.LinearCombination")
DMODULE = MODULE + "".join(f"\nimport {m}" for m in DIMPORTS)      # check_batch writes `import {module}`


class Dense(Prefixed):
    """The theorems of a dense-route file; `pre` (DENSE and the definition of H) and `module` (the imports) go in front
    of them; `leaves`, `kept`: the leaves of its split and how many of them are kept halves."""
    pre, module, leaves, kept = "", MODULE, 0, 0


def harten_source(ob) -> str:
    """`source`: for the dense route with its imports and preamble (the text `check_batch` runs)."""
    return source(ob)


def _dense_tree(e, delta) -> tuple[list, tuple, list]:
    """(leaves, tree, nodes): the split of `limiters._cells` (a child the check drops is a leaf) with each kept cell
    split once more on delta (each half a leaf); a dropped leaf has "zero": an atom that vanishes on it (the atom of
    `limiters.lower_dimensional`'s certificate). nodes: the split's polynomials, delta first."""
    from physverify.schemes import limiters as Lm
    e = Lm.intern(e)
    leaves, nodes, cells = [], [delta], []

    def zero(atoms):
        cert = Lm.lower_dimensional(atoms)
        return None if cert is None else next(j for j, x in enumerate(atoms) if P.show(x) == cert["atom"])

    def leaf(d: dict):
        leaves.append(d)
        return ("leaf", len(leaves) - 1)

    def build(assign: dict):
        try:
            p = Lm.normal(e, assign)
        except checks._Split as s:
            nodes.append(s.p)
            kids = []
            for sgn in (1, -1):
                a2 = {**assign, checks._key(s.p): (s.p, sgn)}
                j = zero(Lm._atoms(a2))
                kids.append(build(a2) if j is None else leaf({"atoms": Lm._atoms(a2), "kept": False, "zero": j}))
            return ("node", s.p, *kids)
        cells.append(Lm._atoms(assign))
        kids = []
        for sgn in (1, -1):
            atoms = Lm._atoms(assign) + [P.scale(delta, sgn)]
            j = zero(atoms)
            kids.append(leaf({"poly": p, "atoms": atoms, "assign": assign, "s": sgn, "kept": j is None, "zero": j}))
        return ("node", delta, *kids)

    tree = build({})
    if sorted(tuple(map(checks._key, c)) for c in cells) != sorted(
            tuple(map(checks._key, c["atoms"])) for c in Lm.cells(e)["cells"]):
        raise ValueError("the dense split does not keep limiters.cells' cells")
    return leaves, tree, nodes


def dense_parts(spec: dict, r: dict, drop: int | None = None) -> dict:
    """The `M` of the dense route: leaves (kept halves with their Harten goals as in `harten_parts`), the tree, the
    hyperplanes ("planes", each node up to sign once; every dropped leaf's "plane" is the one its zero atom is on) and
    a direction "dir" on none of them."""
    import random
    from physverify.schemes import limiters as Lm
    lo, hi = Lm._tvd_range(spec)
    a = Lm._advection(spec)
    e = checks.update(spec)
    if r["check"] != "tvd_harten" or r["status"] != checks.VERIFIED or "cells" not in r["witness"]:
        raise Unsupported("no sign-cell certificate of tvd_harten")
    delta = P.add(P.var("u0"), P.var("um1"), -1) if a > 0 else P.add(P.var("up1"), P.var("u0"), -1)
    leaves, tree, nodes = _dense_tree(e, delta)
    planes, where = [], {}
    for x in nodes:
        if checks._key(x) not in where:
            for y in (x, P.scale(x, -1)):
                where[checks._key(y)] = len(planes)
            planes.append(x)
    nu_atoms = [P.add(Lm.NU, P.const(lo), -1), P.add(P.const(hi), Lm.NU, -1)]
    for c in leaves:
        if not c["kept"]:
            c["plane"] = where[checks._key(c["atoms"][c["zero"]])]
            continue
        s = c["s"]
        N, Nl = Lm._in_nu(P.add(c["poly"], P.var("u0"), -1), a), P.add(c["poly"], P.var("u0"), -1)
        if a > 0:
            goals, conds = [P.scale(N, -s), P.scale(P.add(N, delta), s)], [P.scale(Nl, -s), P.scale(P.add(Nl, delta), s)]
        else:
            goals, conds = [P.scale(N, s), P.scale(P.add(delta, N, -1), s)], [P.scale(Nl, s), P.scale(P.add(delta, Nl, -1), s)]
        c["conds"] = conds
        c["goals"] = [(g, c["atoms"] + nu_atoms, {"nu_interval": (lo, hi), "cell_atoms": c["atoms"]}) for g in goals]
    kept_goals = [g for c in leaves if c["kept"] for g in c["goals"]]
    if sorted((P.show(p), tuple(map(P.show, at))) for p, at, _ in kept_goals) != sorted(
            (P.show(p), tuple(map(P.show, at))) for p, at, _ in lean_cert._tvd_goals(spec, r)):
        raise ValueError("the kept halves' goals are not lean_cert._tvd_goals'")
    rng = random.Random(0)
    for _ in range(1000):
        d = {x: Fraction(rng.choice([k for k in range(-9, 10) if k])) for x in checks.STENCIL5}
        if all(P.evaluate(x, d) for x in planes):
            break
    else:
        raise Unsupported("no direction off every hyperplane of the split found")
    cfl = [P.add(P.scale(P.var("lam"), a), P.const(lo), -1), P.add(P.const(hi), P.scale(P.var("lam"), a), -1)]
    kept = [i for i, c in enumerate(leaves) if c["kept"]]
    if drop is not None and drop not in kept:
        raise ValueError(f"leaf {drop} is not a kept half")
    return {"e": e, "cells": leaves, "tree": tree, "cfl": cfl, "a": a, "lo": lo, "hi": hi, "planes": planes, "dir": d,
            "listed": [i for i in kept if i != drop]}


def _dense_h(tag: str, names: dict) -> str:
    return f"{tag}_H " + " ".join(names[x] for x in HORDER)


def _dense_q(M: dict, tag: str, names: dict) -> str:
    """H between u_i and its upwind neighbour (Harten's two conditions with the upwind split)."""
    H, u, up = _dense_h(tag, names), names["u0"], names["um1" if M["a"] > 0 else "up1"]
    return f"({up} ≤ {H} ∧ {H} ≤ {u}) ∨ ({u} ≤ {H} ∧ {H} ≤ {up})"


def _dense_hyps(M: dict, names: dict) -> list:
    return [f"0 ≤ {poly_lean(x, names)}" for x in M["cfl"]] + [f"{poly_lean(x, names)} ≠ 0" for x in M["planes"]]


def dense_leaf_statement(M: dict, i: int, tag: str) -> str:
    """`harten_leaf_statement` with H as `<tag>_H` (its proof, `harten_leaf_proof`, is unchanged)."""
    names = {x: x for x in HORDER}
    half = M["cells"][i]
    hyps = "".join(f"0 ≤ {poly_lean(x, names)} → " for x in [*M["cfl"], *half["atoms"]])
    parts = ([f"0 ≤ {poly_lean(x, names)}" for x in half["atoms"]] + [f"{_dense_h(tag, names)} = {poly_lean(half['poly'], names)}"]
             + [f"0 ≤ {poly_lean(c, names)}" for c in half["conds"]])
    return f"∀ {' '.join(HORDER)} : ℝ, 0 < lam → {hyps}({' ∧ '.join(parts)})"


def _dense_use(M: dict, i: int, path: list, tag: str) -> str:
    """A leaf's goal of `whole`: a dropped leaf contradicts the point's being off its hyperplane; a kept half gives H
    between u_i and the upwind value from its theorem; a kept half left out (`drop`) is tried by linarith, which fails."""
    nh = len(M["cfl"]) + len(M["planes"])
    ctx = "⟨hlam, " + ", ".join(f"hc{j}" for j in range(nh)) + "⟩"
    for j in range(len(path)):
        ctx = f"⟨{ctx}, ha{j}⟩"
    lines = [f"rintro ⟨{', '.join(HORDER)}⟩ {ctx}", "try dsimp only at *"]
    leaf = M["cells"][i]
    if not leaf["kept"]:
        only = ", ".join(f"ha{j}" for j in range(len(path)))
        return "\n".join(lines + [f"exact (hc{len(M['cfl']) + leaf['plane']} "
                                  f"(le_antisymm (by linarith only [{only}]) (by linarith only [{only}]))).elim"])
    if i not in M["listed"]:
        return "\n".join(lines + ["exfalso", "linarith"])
    pat = ", ".join(["-"] * len(leaf["atoms"]) + ["heq", "d0", "d1"])
    args = " ".join([*HORDER, "hlam"] + [f"hc{j}" for j in range(len(M["cfl"]))]
                    + [f"(by linarith only [ha{j}])" for j in range(len(path))])
    side = "left" if (leaf["s"] > 0) == (M["a"] > 0) else "right"
    return "\n".join(lines + [f"obtain ⟨{pat}⟩ := {_harten_leaf_name(tag, i)} {args}", side,
                              "constructor <;> linarith only [heq, d0, d1]"])


def _dense_under(M: dict, tree, tag: str, path=()) -> str:
    if tree[0] == "leaf":
        return _dense_use(M, tree[1], list(path), tag)
    _, x, pos, neg = tree
    return ("refine ⟨?_, ?_⟩\n· " + _indent(_dense_under(M, pos, tag, (*path, x)), 2)[2:]
            + "\n· " + _indent(_dense_under(M, neg, tag, (*path, P.scale(x, -1))), 2)[2:])


def dense_generic_statement(M: dict, tag: str) -> str:
    names = {x: x for x in HORDER}
    hyps = "".join(f"{h} → " for h in _dense_hyps(M, names))
    return f"∀ {' '.join(HORDER)} : ℝ, 0 < lam → {hyps}{_dense_q(M, tag, names)}"


def dense_generic_proof(M: dict, tag: str) -> str:
    pnames = {x: HPROJ[x] for x in HORDER}
    hyps = _dense_hyps(M, pnames)
    hs = " ".join(f"hc{j}" for j in range(len(hyps)))
    ctx = " ∧ ".join(["0 < p.1"] + hyps)
    pack = "⟨" + ", ".join(["hlam"] + [f"hc{j}" for j in range(len(hyps))]) + "⟩"
    return (f"intro {' '.join(HORDER)} hlam {hs}\n"
            f"refine SignCover.whole (V := {HPOINT}) {_tree_term(M['tree'], pnames, HPOINT)}\n"
            f"  (fun p : {HPOINT} => {_dense_q(M, tag, pnames)})\n"
            f"  (fun p : {HPOINT} => {ctx}) ?_ ({', '.join(HORDER)}) {pack}\n"
            + _dense_under(M, M["tree"], tag))


def dense_whole_statement(M: dict, tag: str) -> str:
    names = {x: x for x in HORDER}
    hyps = "".join(f"0 ≤ {poly_lean(x, names)} → " for x in M["cfl"])
    return f"∀ {' '.join(HORDER)} : ℝ, 0 < lam → {hyps}{_dense_q(M, tag, names)}"


def dense_whole_proof(M: dict, tag: str) -> str:
    """From the generic theorem along v + t*d, t > 0 small (off every hyperplane), and closedness at t = 0."""
    names = {x: x for x in HORDER}
    d = M["dir"]
    tn = {x: x if x == "lam" else f"({x} + t * {lean_cert.rat(d[x])})" for x in HORDER}
    nc = len(M["cfl"])
    evs = ", ".join(f"SignCover.eventually_ne ({poly_lean(x, names)}) {lean_cert.rat(P.evaluate(x, d))} (by norm_num)"
                    for x in M["planes"])
    hs = " ".join(f"h{k}" for k in range(len(M["planes"])))
    gens = " ".join(f"(fun h => h{k} (by linear_combination h))" for k in range(len(M["planes"])))
    cs = " ".join(f"hc{j}" for j in range(nc))
    return "\n".join([
        f"intro {' '.join(HORDER)} hlam {cs}",
        f"have hH : Continuous (fun t : ℝ => {_dense_h(tag, tn)}) := by",
        f"  unfold {tag}_H",
        "  fun_prop",
        f"have hS : IsClosed {{t : ℝ | {_dense_q(M, tag, tn)}}} :=",
        "  ((isClosed_le (by fun_prop) hH).inter (isClosed_le hH (by fun_prop))).union",
        "    ((isClosed_le (by fun_prop) hH).inter (isClosed_le hH (by fun_prop)))",
        "have h0 := SignCover.at_zero _ hS (by",
        f"  filter_upwards [{evs}] with t {hs}",
        f"  exact {tag}_tvd_harten_generic {' '.join(tn[x] for x in HORDER)} hlam {cs} {gens})",
        "simp only [Set.mem_setOf_eq, zero_mul, add_zero] at h0",
        "exact h0"])


def dense_lmp_proof(M: dict, tag: str, spec: dict) -> str:
    """`lmp_proof` from `<tag>_tvd_harten_whole` of the dense route (H between u_i and its upwind neighbour)."""
    up = "1" if M["a"] > 0 else "3"
    nonneg = _lmp_range_gives_lam_nonneg(spec)
    return "\n".join([
        "intro lam " + ("" if nonneg else "hnn ") + "hlo hhi w m M hw",
        "obtain ⟨hu0, hU0⟩ := hw 2",
        "rcases eq_or_lt_of_le (show (0 : ℝ) ≤ lam by linarith) with hz | hlam",
        "· subst hz", "  beta_reduce", "  simp only [zero_mul, sub_zero]", "  constructor <;> linarith",
        f"· have h := {tag}_tvd_harten_whole lam (w 0) (w 1) (w 2) (w 3) (w 4) hlam (by linarith) (by linarith)",
        f"  obtain ⟨hu1, hU1⟩ := hw {up}",
        f"  unfold {tag}_H at h",
        "  beta_reduce",
        "  rcases h with ⟨h1, h2⟩ | ⟨h1, h2⟩ <;> constructor <;> linarith"])


def dense_obligation(spec: dict, r: dict, tag: str, drop: int | None = None) -> Dense:
    """The dense route's file: one theorem per kept half (as `harten_obligation`'s, H as `<tag>_H`), the generic-point
    theorem, then (not with `drop`) the whole-domain theorem and the local maximum principle claim, last. `drop`:
    leave kept half `drop` out (the negative test: the generic-point theorem must be rejected)."""
    M = dense_parts(spec, r, drop)
    names = {x: x for x in HORDER}
    items = Dense((_harten_leaf_name(tag, i), dense_leaf_statement(M, i, tag), harten_leaf_proof(M, i, only=True))
                  for i in M["listed"])
    items.append((f"{tag}_tvd_harten_generic", dense_generic_statement(M, tag), dense_generic_proof(M, tag)))
    if drop is None:
        items.append((f"{tag}_tvd_harten_whole", dense_whole_statement(M, tag), dense_whole_proof(M, tag)))
        items.append((_lmp_name(tag), lmp_statement(spec), dense_lmp_proof(M, tag, spec)))
    items.pre = (f"{DENSE}\nnoncomputable def {tag}_H ({' '.join(HORDER)} : ℝ) : ℝ :=\n"
                 f"  {real(M['e'], names, {'lam'}, [])}\n")
    items.module = DMODULE
    items.leaves, items.kept = len(M["cells"]), sum(c["kept"] for c in M["cells"])
    return items


# ---------------------------------------------------------------- the whole-domain theorem (depth_positivity_exact)
#
# `systems.depth_positivity_exact` writes the depth update with m_j = h_j*u_j and splits it into sign cells
# (`systems._depth_cells`); a square root of g*h_j is not split but kept as a variable s_j, and the certificates are
# over the scaled variables w_j = lam*u_j, z_j = lam*s_j with z_j only known >= 0 (s_j^2 = g h_j is forgotten). The
# per-cell facts (`lean_cert._depth_goals`: every depth coefficient c_j >= 0, and one of them or their sum minus
# eps*t >= 0) are universally quantified over those relaxed variables, so they hold in particular at z_j =
# lam*Real.sqrt (g*h_j), s_j = Real.sqrt (g*h_j): nothing about the root is assumed but Real.sqrt's own facts
# (>= 0, and > 0 for g*h_j > 0). With s_j printed as that root, the atoms of the cells are functions of the real
# state, `SignCover.whole` applies to them unchanged (it takes any functions as nodes), and on each cell the real
# h_i^{n+1} equals sum_j c_j h_j: every other square root is a |x| of the split, rewritten as for monotonicity.

DORDER = ("lam", "g", "hm1", "h0", "hp1", "um1", "u0", "up1")
DPOINT = " × ".join(["ℝ"] * len(DORDER))
DPROJ = {x: "p" + ".2" * i + (".1" if i < len(DORDER) - 1 else "") for i, x in enumerate(DORDER)}
DPOS = frozenset({"lam", "g", "hm1", "h0", "hp1"})               # what `real` may divide by (all > 0 in the claim)
DSQUARE = "first | ring1 | (field_simp; ring1) | field_simp"    # (h_j*u_j)^2/h_j^2 = u_j^2 needs h_j ≠ 0
DEPTH_POS = ("∀ a b c x y z : ℝ, 0 ≤ a → 0 ≤ b → 0 ≤ c → 0 < x → 0 < y → 0 < z → 0 < a + b + c → "
             "0 < a * x + b * y + c * z")
DEPTH_POS_PROOF = """\
intro a b c x y z ha hb hc hx hy hz h
rcases lt_or_eq_of_le ha with ha' | ha'
· linarith [mul_pos ha' hx, mul_nonneg hb hy.le, mul_nonneg hc hz.le]
· rcases lt_or_eq_of_le hb with hb' | hb'
  · linarith [mul_nonneg ha hx.le, mul_pos hb' hy, mul_nonneg hc hz.le]
  · have hc' : 0 < c := by linarith
    linarith [mul_nonneg ha hx.le, mul_nonneg hb hy.le, mul_pos hc' hz]"""


def _dnames(names: dict) -> dict:
    """`names` with the check's variable s_j printed as the square root it stands for, Real.sqrt (g * h_j)."""
    return {**names, **{f"s_{j}": f"(Real.sqrt ({names['g']} * {names['h' + j]}))" for j in systems.SLOTS}}


def _depth_hyps(M: dict, names: dict) -> list:
    """After 0 < lam: g > 0, h_j > 0 and lam*(|u_j| + sqrt(g h_j)) <= c at the three stencil cells (the claim's)."""
    n = names
    return ([f"0 < {n['g']}"] + [f"0 < {n['h' + j]}" for j in systems.SLOTS]
            + [f"{n['lam']} * (|{n['u' + j]}| + Real.sqrt ({n['g']} * {n['h' + j]})) ≤ {lean_cert.rat(M['c'])}"
               for j in systems.SLOTS])


def _lam_power(scaled: P.Poly, p: P.Poly) -> int:
    """k with scaled = lam^k * p at w_j = lam*u_j, z_j = lam*s_j (`systems._depth_scaled` undone)."""
    lam = P.var("lam")
    back = P.subst(scaled, {**{f"w_{j}": P.mul(lam, P.var(f"u{j}")) for j in systems.SLOTS},
                            **{f"z_{j}": P.mul(lam, P.var(f"s_{j}")) for j in systems.SLOTS}})
    for k in range(4):
        if back == P.mul(P.power(lam, k), p):
            return k
    raise Unsupported(f"{P.show(scaled)} is not lam^k times its unscaled form")


def _depth_name(tag: str, i: int) -> str:
    return f"{tag}_depth_leaf{i}"


def depth_parts(spec: dict, r: dict, drop: int | None = None, cfl: Fraction | None = None) -> dict:
    """Everything the depth whole-domain statement and proof need (the `M` of `whole_statement`/`whole_proof`),
    re-derived as the check derives it: the update e (in h_j, m_j) and eu (m_j = h_j*u_j), the cells of eu with their
    depth coefficients, the split tree and the per-cell goals of `lean_cert._depth_goals`. `drop`: leave cell `drop`
    out of the statement; `cfl`: state the CFL bound as this number instead of the claimed one (negative tests)."""
    from physverify.expr import E, substitute, var
    if r["check"] != "depth_positivity_exact" or r["status"] != checks.VERIFIED:
        raise Unsupported("no sign-cell certificate of depth_positivity_exact")
    e = systems.read(spec)["update"][0]
    eu = substitute(e, {f"m{j}": E("mul", (var(f"h{j}"), var(f"u{j}"))) for j in systems.SLOTS})
    cells, roots = systems._depth_cells(eu)
    if set(roots) - {f"s_{j}" for j in systems.SLOTS}:
        raise Unsupported(f"square roots other than sqrt(g h_j) are kept as variables: {sorted(roots)}")
    tree = split_tree(cells)
    got = sorted(leaves(tree), key=lambda t: t[0])
    if [i for i, _ in got] != list(range(len(cells))) or any(a != cells[i][1] for i, a in got):
        raise ValueError("the tree's leaves are not the cells")
    goals = lean_cert._depth_goals(spec, r)
    per, k = [], 0
    for (Hc, atoms), row in zip(cells, r["witness"]["cells"], strict=True):
        n = 1 if "empty" in row else len(systems.DEPTH) + 1
        co = systems._depth_coefficients(Hc)
        if co is None:
            raise Unsupported("a cell polynomial is not linear in the depths")
        per.append({"poly": Hc, "atoms": atoms, "empty": "empty" in row, "goals": goals[k:k + n],
                    "coeffs": [co.get(h, {}) for h in systems.DEPTH]})
        k += n
    if k != len(goals):
        raise Unsupported("the per-cell goals do not line up with the cells")
    c = Fraction(spec["claims"]["riemann"]["cfl"])
    return {"e": eu, "e_m": e, "cells": per, "tree": tree, "c": c if cfl is None else cfl,
            "listed": [i for i in range(len(per)) if i != drop], "order": DORDER, "point": DPOINT, "proj": DPROJ,
            "disjunct": _depth_disjunct, "leaf": _depth_name, "hyps": _depth_hyps, "names": _dnames}


def _coeff_texts(cell: dict, names: dict) -> list:
    return [f"({poly_lean(c, names)} : ℝ)" for c in cell["coeffs"]]


def _depth_sum(cell: dict, names: dict) -> str:
    C = _coeff_texts(cell, names)
    return " + ".join(f"{c} * {names['h' + j]}" for c, j in zip(C, systems.SLOTS))


def _depth_disjunct(cell: dict, e, names: dict) -> str:
    """On the cell (its atoms hold): h_i^{n+1} = sum_j c_j h_j, every c_j >= 0 and sum_j c_j > 0."""
    names = _dnames(names)
    roots: list = []
    C = _coeff_texts(cell, names)
    parts = [f"0 ≤ {poly_lean(a, names)}" for a in cell["atoms"]]
    parts.append(f"{real(e, names, set(DPOS), roots)} = {_depth_sum(cell, names)}")
    parts += [f"0 ≤ {c}" for c in C] + [f"0 < {' + '.join(C)}"]
    return "(" + " ∧ ".join(parts) + ")"


def depth_leaf_statement(M: dict, i: int) -> str:
    names = {x: x for x in DORDER}
    hyps = "".join(f"{h} → " for h in _depth_hyps(M, names))
    atoms = "".join(f"0 ≤ {poly_lean(a, _dnames(names))} → " for a in M["cells"][i]["atoms"])
    return f"∀ {' '.join(DORDER)} : ℝ, 0 < lam → {hyps}{atoms}{_depth_disjunct(M['cells'][i], M['e'], names)}"


def _depth_value(node, atoms: list) -> P.Poly:
    """The value of a square root of the update on the cell with these atoms: of the cells `systems._depth_cells`
    gives for the node alone, the one whose atoms are all atoms of this cell."""
    got = [p for p, at in systems._depth_cells(node)[0] if all(a in atoms for a in at)]
    if len(got) != 1:
        raise Unsupported("a square root has no single value on the cell")
    return got[0]


def depth_leaf_proof(M: dict, i: int) -> str:
    """The check's per-cell facts at w_j = lam*u_j, z_j = lam*sqrt(g h_j), s_j = sqrt(g h_j) (each hypothesis of a fact:
    a scaled cell atom from the cell's atom, any other from the claim's hypotheses and Real.sqrt's facts), then
    h_i^{n+1} = the cell polynomial (`_heq_lines`) = sum_j c_j h_j, c_j >= 0 and sum_j c_j > 0 (from the strict fact
    p - eps*t >= 0 with t = 1 or z_j > 0)."""
    names = _dnames({x: x for x in DORDER})
    cell = M["cells"][i]
    S = systems.SLOTS
    b = [f"b{j}" for j in range(len(cell["atoms"]))]
    lines = ["intro " + " ".join([*DORDER, "hlam", "hg", *[f"hh{j}" for j in S], *[f"hc{j}" for j in S], *b]),
             "have hl0 : lam ≠ 0 := ne_of_gt hlam"]
    hint = ["hlam"]
    for j in S:
        lines += [f"have hn{j} : h{j} ≠ 0 := ne_of_gt hh{j}",
                  f"have hs{j} : 0 < Real.sqrt (g * h{j}) := Real.sqrt_pos.mpr (mul_pos hg hh{j})",
                  f"have hz{j} : 0 < lam * Real.sqrt (g * h{j}) := mul_pos hlam hs{j}",
                  f"have hp{j} : lam * u{j} ≤ lam * |u{j}| := mul_le_mul_of_nonneg_left (le_abs_self u{j}) hlam.le",
                  f"have hq{j} : lam * (-u{j}) ≤ lam * |u{j}| := mul_le_mul_of_nonneg_left (neg_le_abs u{j}) hlam.le"]
        hint += [f"hc{j}", f"hp{j}", f"hq{j}", f"hz{j}", f"hs{j}"]
    inst = {"lam": "lam", **{f"w_{j}": f"(lam * u{j})" for j in S}, **{f"z_{j}": f"(lam * Real.sqrt (g * h{j}))" for j in S},
            **{f"s_{j}": f"(Real.sqrt (g * h{j}))" for j in S}}
    own = {checks._key(systems._depth_scaled(a)): (j, a) for j, a in enumerate(cell["atoms"])}
    for g, (p, reg, h) in enumerate(cell["goals"]):
        vs = sorted(P.variables(p).union(*(P.variables(a) for a in reg)))
        if set(vs) - set(inst):
            raise Unsupported(f"a per-cell fact has variables {sorted(set(vs) - set(inst))}")
        lines.append(f"have f{g} : {lean_cert.cell_statement(p, reg)} := by")
        lines.append(_indent(lean_planner.cell_proof(p, reg, h), 2))
        args = []
        for a in reg:
            hit = own.get(checks._key(a))
            if hit is not None and a == systems._depth_scaled(hit[1]):
                args.append(f"(by {_up(_lam_power(a, hit[1]), b[hit[0]])})")
            else:
                args.append(f"(by linarith [{', '.join(hint)}])")
        lines.append(f"have g{g} := f{g} {' '.join(inst[v] for v in vs)} {' '.join(args)}")
    if cell["empty"]:
        return "\n".join(lines + ["exfalso", "linarith [g0]"])
    lines += _heq_lines(M["e"], cell["poly"], lambda node, rec: _depth_value(node, cell["atoms"]), names,
                        b + [f"hs{j}" for j in S], positive=DPOS, square=DSQUARE)
    roots: list = []
    lines += [f"have hdec : {real(M['e'], names, set(DPOS), roots)} = {_depth_sum(cell, names)} := by",
              "  rw [heq]", "  ring1"]
    C, Ct = cell["coeffs"], _coeff_texts(cell, names)
    scaled = [systems._depth_scaled(c) for c in C]
    for g in range(3):
        if scaled[g] != cell["goals"][g][0]:
            raise Unsupported("a per-cell fact is not the scaled depth coefficient")
        lines.append(f"have k{g} : 0 ≤ {Ct[g]} := by {_up(-_lam_power(scaled[g], C[g]), f'g{g}')}")
    q, total = cell["goals"][3][0], P.add(P.add(scaled[0], scaled[1]), scaled[2])
    hits = [(t, p) for t in [*(P.var(f"z_{j}") for j in S), P.const(1)] for p in [*scaled, total]
            if p and P.add(q, P.scale(t, systems.DEPTH_EPS)) == p]
    if not hits:
        raise Unsupported("the strict fact is not a coefficient (or their sum) minus eps*t")
    t, p = hits[0]
    if _lam_power(p, P.add(P.add(C[0], C[1]), C[2]) if p == total else C[scaled.index(p)]) != 0:
        raise Unsupported("the strict fact is scaled by a power of lam")
    tpos = [] if t == P.const(1) else [f"hz{next(iter(P.variables(t)))[2:]}"]
    lines.append(f"have hsum : 0 < {' + '.join(Ct)} := by linarith [{', '.join(['g3', 'k0', 'k1', 'k2', *tpos])}]")
    lines.append("exact ⟨" + ", ".join([*b, "hdec", "k0", "k1", "k2", "hsum"]) + "⟩")
    return "\n".join(lines)


def _depth_claim_name(tag: str) -> str:
    return f"{tag}_positive_depth"


def depth_claim_statement(M: dict) -> str:
    """The verdict's claim over the spec's own variables (depths h_j, momenta m_j): lam > 0, g > 0, h_j > 0 and
    lam*(|m_j/h_j| + sqrt(g h_j)) <= c at the three stencil cells give h_i^{n+1} > 0."""
    names = {x: x for x in ("lam", "g", "hm1", "h0", "hp1", "mm1", "m0", "mp1")}
    hyps = "".join(f"{h} → " for h in _depth_hyps(M, {**names, **{f"u{j}": f"m{j} / h{j}" for j in systems.SLOTS}}))
    roots: list = []
    return f"∀ lam g hm1 h0 hp1 mm1 m0 mp1 : ℝ, 0 < lam → {hyps}0 < {real(M['e_m'], names, set(DPOS), roots)}"


def depth_claim_proof(M: dict, tag: str) -> str:
    """From the whole-domain theorem at u_j = m_j / h_j (h_j * (m_j / h_j) = m_j as h_j ≠ 0): on the cell that holds,
    h_i^{n+1} = sum_j c_j h_j with c_j >= 0, sum_j c_j > 0 and h_j > 0, so it is > 0 (`<tag>_depth_pos`)."""
    from physverify.expr import variables
    S = systems.SLOTS
    hyps = ["hlam", "hg", *[f"hh{j}" for j in S], *[f"hc{j}" for j in S]]
    used = [j for j in S if f"m{j}" in variables(M["e_m"])]
    lines = ["intro lam g hm1 h0 hp1 mm1 m0 mp1 " + " ".join(hyps),
             f"have h := {tag}_depth_whole lam g hm1 h0 hp1 {' '.join(f'(m{j} / h{j})' for j in S)} {' '.join(hyps)}"]
    for j in used:
        lines += [f"have hn{j} : h{j} ≠ 0 := ne_of_gt hh{j}", f"have e{j} : h{j} * (m{j} / h{j}) = m{j} := by field_simp"]
    if used:
        lines.append(f"rw [{', '.join(f'e{j}' for j in used)}] at h")
    lines.append("rcases h with " + " | ".join(["h"] * len(M["listed"])))
    for i in M["listed"]:
        pat = ", ".join(["-"] * len(M["cells"][i]["atoms"]) + ["heq", "k0", "k1", "k2", "hs"])
        lines += [f"· obtain ⟨{pat}⟩ := h", "  rw [heq]",
                  f"  exact {tag}_depth_pos _ _ _ _ _ _ k0 k1 k2 hhm1 hh0 hhp1 hs"]
    return "\n".join(lines)


# The induction over n, in front of every depth file only (in GENERIC it would change the text, and so stale the Lean
# record, of every other file). Cells `ι` with the neighbour maps L, R: on a periodic grid L i = i - 1, R i = i + 1;
# a boundary that copies grid states into ghost cells is the same with L, R sending an edge cell to the cell copied.
DEPTH_INDUCTION = """\
namespace DepthInduction

/-- The induction over n. Depths `h n i` on cells `ι` with left and right neighbours `L i`, `R i`; `cfl n j`: the CFL
condition at cell j of step n. If each step keeps the depth positive at i whenever it is positive and the CFL
condition holds at L i, i and R i, then positive initial depth stays positive at step n as long as the CFL condition
held at every cell of the steps before n. -/
theorem step_induction {ι : Type*} (L R : ι → ι) (h : ℕ → ι → ℝ) (cfl : ℕ → ι → Prop)
    (step : ∀ n i, 0 < h n (L i) → 0 < h n i → 0 < h n (R i) →
      cfl n (L i) → cfl n i → cfl n (R i) → 0 < h (n + 1) i)
    (h0 : ∀ i, 0 < h 0 i) :
    ∀ n, (∀ k < n, ∀ i, cfl k i) → ∀ i, 0 < h n i := by
  intro n
  induction n with
  | zero => intro _; exact h0
  | succ n ih =>
    intro hc i
    have hp := ih (fun k hk => hc k (Nat.lt_succ_of_lt hk))
    have hn := hc n (Nat.lt_succ_self n)
    exact step n i (hp _) (hp _) (hp _) (hn _) (hn _) (hn _)

end DepthInduction
"""
DSTENCIL = ("hm1", "h0", "hp1", "mm1", "m0", "mp1")


def _depth_all_n_name(tag: str) -> str:
    return f"{tag}_positive_depth_all_n"


def _depth_cfl(M: dict, h: str, m: str) -> str:
    return f"lam * (|{m} / {h}| + Real.sqrt (g * {h})) ≤ {lean_cert.rat(M['c'])}"


def depth_all_n_statement(spec: dict, M: dict) -> str:
    """The verdict's claim over every step n (claims.py `_DEPTH_STEP`, the registry's "for all positive data and every
    step at which the CFL condition holds on every stencil"): cells ι with neighbour maps L, R (periodic, or a boundary
    that copies grid states into ghost cells), lam > 0 and g > 0 fixed, positive initial depth, the orbit (h^n, m^n) of
    the unit's full update (depth and momentum, as the spec writes them, at the stencil L i, i, R i), and the CFL
    condition at every cell of every step before n, a hypothesis about the orbit itself: then h^n_i > 0 at every i."""
    upd = systems.read(spec)["update"]
    if len(upd) != 2:
        raise Unsupported(f"the update has {len(upd)} components, not (h, m)")
    names = {x: x for x in ("lam", "g", *DSTENCIL)}
    args = " ".join(f"({x} n {j})" for x in ("h", "m") for j in ("(L i)", "i", "(R i)"))
    steps = "".join(f"(∀ n i, {x} (n + 1) i = (fun {' '.join(DSTENCIL)} : ℝ => {real(e, names, set(DPOS), [])}) {args}) → "
                    for x, e in zip(("h", "m"), upd))
    return ("∀ (ι : Type) (L R : ι → ι) (lam g : ℝ) (h m : ℕ → ι → ℝ), 0 < lam → 0 < g → (∀ i, 0 < h 0 i) → "
            f"{steps}∀ n, (∀ k < n, ∀ i, {_depth_cfl(M, 'h k i', 'm k i')}) → ∀ i, 0 < h n i")


def depth_all_n_proof(M: dict, tag: str) -> str:
    """`DepthInduction.step_induction` with the step `<tag>_positive_depth` at the stencil L i, i, R i of step n (the
    depth update rewritten by the orbit's hypothesis); the momentum update is not used (it enters only through the
    CFL premise, which is on the orbit)."""
    at = " ".join(f"({x} n {j})" for x in ("h", "m") for j in ("(L i)", "i", "(R i)"))
    return "\n".join([
        "intro ι L R lam g h m hlam hg hpos hh _hm",
        f"exact DepthInduction.step_induction L R h (fun k j => {_depth_cfl(M, 'h k j', 'm k j')})",
        f"  (fun n i a b c d e f => by rw [hh n i]; exact {_depth_claim_name(tag)} lam g {at} hlam hg a b c d e f) hpos"])


def depth_obligation(spec: dict, r: dict, tag: str, drop: int | None = None, cfl: Fraction | None = None) -> Prefixed:
    """[(name, statement, proof)] for a depth_positivity_exact VERIFIED: `<tag>_depth_pos` (a + b + c > 0 with a, b,
    c >= 0 and x, y, z > 0 gives a x + b y + c z > 0), one theorem per cell, the whole-domain theorem
    `<tag>_depth_whole` over (h_j, u_j) citing them, then (not with `drop`) the one step over (h_j, m_j) from it,
    `<tag>_positive_depth`, and the verdict's claim itself over every step n from that, `<tag>_positive_depth_all_n`,
    last. The file's own preamble is DEPTH_INDUCTION. `drop` / `cfl`: the negative tests of `depth_parts`."""
    M = depth_parts(spec, r, drop, cfl)
    items = Prefixed([(f"{tag}_depth_pos", DEPTH_POS, DEPTH_POS_PROOF)])
    items.pre = DEPTH_INDUCTION
    items += [(_depth_name(tag, i), depth_leaf_statement(M, i), depth_leaf_proof(M, i)) for i in M["listed"]]
    items.append((f"{tag}_depth_whole", whole_statement(M), whole_proof(M, tag)))
    if drop is None:
        items.append((_depth_claim_name(tag), depth_claim_statement(M), depth_claim_proof(M, tag)))
        items.append((_depth_all_n_name(tag), depth_all_n_statement(spec, M), depth_all_n_proof(M, tag)))
    return items


# ---------------------------------------------------------------- the gluing: H non-decreasing (monotonicity)

def _line_coeffs(p: P.Poly, x: str) -> list:
    """[c_0, c_1, ...] with p = sum c_j * x^j, each c_j a polynomial in the other variables."""
    by: dict = {}
    for m, c in p.items():
        j = dict(m).get(("v", x), 0)
        rest = tuple((a, k) for a, k in m if a != ("v", x))
        by.setdefault(j, {})[rest] = by.setdefault(j, {}).get(rest, 0) + c
    return [by.get(j, {}) for j in range(max(by, default=-1) + 1)]


def _horner(p: P.Poly, x: str, names: dict) -> str:
    """The Lean list of `_line_coeffs` (each coefficient printed with `names`)."""
    return "[" + ", ".join(poly_lean(c, names) for c in _line_coeffs(p, x)) + "]"


def _line_names(x: str) -> dict:
    return {v: ("s" if v == x else v) for v in ORDER}


def _line_tree(tree, x: str) -> str:
    """The split tree restricted to the line through the point in direction x (x -> s), over ℝ."""
    if tree[0] == "leaf":
        return f"(SignCover.SplitTree.leaf {tree[1]})"
    _, a, pos, neg = tree
    return (f"(SignCover.SplitTree.node (fun s : ℝ => {poly_lean(a, _line_names(x))}) "
            f"{_line_tree(pos, x)} {_line_tree(neg, x)})")


def _allpoly_proof(tree, x: str) -> str:
    """Proof of `SplitTree.AllPoly` for `_line_tree`: each node equals the Horner form of its coefficients in s."""
    if tree[0] == "leaf":
        return "trivial"
    _, a, pos, neg = tree
    names = _line_names(x)
    return (f"refine ⟨⟨{_horner(a, x, names)}, fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩\n"
            "· " + _indent(_allpoly_proof(pos, x), 2)[2:] + "\n· " + _indent(_allpoly_proof(neg, x), 2)[2:])


def _cfl_conj(M: dict, names: dict) -> str:
    return " ∧ ".join(f"0 ≤ {poly_lean(a, names)}" for a in M["cfl"]) or "True"


def _h_text(M: dict, names: dict) -> str:
    roots: list = []
    return real(M["e"], names, {"lam"}, roots)


def _mono_name(tag: str, x: str) -> str:
    return f"{tag}_monotone_{x}"


def mono_statement(M: dict, x: str) -> str:
    """H non-decreasing in x on every segment [a, b] of the x-axis (the other arguments and lam > 0 fixed) on
    which the CFL atoms hold."""
    names = _line_names(x)
    fixed = [v for v in ORDER if v != x]
    return (f"∀ {' '.join(fixed)} a b : ℝ, 0 < lam → (∀ s ∈ Set.Icc a b, {_cfl_conj(M, names)}) → "
            f"MonotoneOn (fun s : ℝ => {_h_text(M, names)}) (Set.Icc a b)")


def _mono_leaf(M: dict, i: int, path: list, x: str, g: int, tag: str) -> str:
    """The leaf goal of `UnderI`: on cell i of the line, H = the Horner form of cell i's polynomial in s and its
    derivative is >= 0, from the leaf theorem at (lam, ..., s, ...)."""
    ctx = "hs"
    for j in range(len(path)):
        ctx = f"⟨{ctx}, ha{j}⟩"
    nc = len(M["cfl"])
    lines = [f"rintro s {ctx}", "try dsimp only at *"]
    if nc:
        lines.append(f"obtain ⟨{', '.join(f'hc{j}' for j in range(nc))}⟩ := hseg s hs")
    args = " ".join(["lam" if v == "lam" else ("s" if v == x else v) for v in ORDER] + ["hlam"]
                    + [f"hc{j}" for j in range(nc)] + [f"(by linarith [ha{j}])" for j in range(len(path))])
    drops = ", ".join(["-"] * len(M["cells"][i]["atoms"]) + ["heq", "d0", "d1", "d2"])
    lines.append(f"obtain ⟨{drops}⟩ := {_leaf_name(tag, i)} {args}")
    lines += ["refine ⟨?_, ?_⟩",
              "· simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]",
              "  linear_combination heq",
              "· simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]",
              # a partial that is the zero polynomial is printed `0 ≤ (0)`, which Lean reads over ℕ: then the
              # derivative of the Horner form is 0 + s * 0 (or 0) and simp closes it
              f"  first | linear_combination d{g} | simp"]
    return "\n".join(lines)


def _underI_proof(M: dict, tree, x: str, g: int, tag: str, path=()) -> str:
    if tree[0] == "leaf":
        return _mono_leaf(M, tree[1], list(path), x, g, tag)
    _, a, pos, neg = tree
    return ("refine ⟨?_, ?_⟩\n· " + _indent(_underI_proof(M, pos, x, g, tag, (*path, a)), 2)[2:]
            + "\n· " + _indent(_underI_proof(M, neg, x, g, tag, (*path, P.scale(a, -1))), 2)[2:])


def mono_proof(M: dict, x: str, tag: str) -> str:
    """Proof of `mono_statement`: `SignCover.monotoneOn_of_cells` on the split tree restricted to the line, with
    each leaf's facts from its leaf theorem (the theorems the whole-domain theorem cites)."""
    names = _line_names(x)
    fixed = [v for v in ORDER if v != x]
    g = checks.STENCIL.index(x)
    cs = "[" + ", ".join(_horner(c["poly"], x, names) for c in M["cells"]) + "]"
    return (f"intro {' '.join(fixed)} a b hlam hseg\n"
            f"refine SignCover.monotoneOn_of_cells (f := fun s : ℝ => {_h_text(M, names)})\n"
            f"  (Continuous.continuousOn (by fun_prop))\n"
            f"  {_line_tree(M['tree'], x)}\n"
            f"  ?_ (fun i => List.getD {cs} i []) ?_\n"
            "· " + _indent(_allpoly_proof(M["tree"], x), 2)[2:] + "\n"
            "· " + _indent(_underI_proof(M, M["tree"], x, g, tag), 2)[2:])


def monotone_statement(M: dict) -> str:
    """The three directions together, for every lam > 0."""
    parts = []
    for x in checks.STENCIL:
        names = _line_names(x)
        fixed = [v for v in ORDER if v not in ("lam", x)]
        parts.append(f"(∀ {' '.join(fixed)} a b : ℝ, (∀ s ∈ Set.Icc a b, {_cfl_conj(M, names)}) → "
                     f"MonotoneOn (fun s : ℝ => {_h_text(M, names)}) (Set.Icc a b))")
    return "∀ lam : ℝ, 0 < lam → " + " ∧ ".join(parts)


def monotone_proof(tag: str) -> str:
    terms = []
    for x in checks.STENCIL:
        fixed = [v for v in ORDER if v not in ("lam", x)]
        terms.append(f"fun {' '.join(fixed)} a b h => {_mono_name(tag, x)} lam {' '.join(fixed)} a b hlam h")
    return "intro lam hlam\nexact ⟨" + ", ".join(terms) + "⟩"


def per_value_cfl(M: dict) -> list | None:
    """The CFL atoms as one per-value condition C(u) (atoms in lam and u), when the region is C(um1) ∧ C(u0) ∧
    C(up1) in the order `_cfl_conj` prints it: three equal blocks, block k in lam and the k-th stencil argument only,
    each atom affine in it (so C's truth set is an interval for lam > 0). None otherwise."""
    cfl = M["cfl"]
    if not cfl or len(cfl) % len(checks.STENCIL):
        return None
    m = len(cfl) // len(checks.STENCIL)
    blocks = []
    for k, x in enumerate(checks.STENCIL):
        block = cfl[k * m:(k + 1) * m]
        if any(P.variables(a) - {"lam", x} for a in block):
            return None
        if any(dict(mono).get(("v", x), 0) > 1 for a in block for mono in a):
            return None
        blocks.append([P.subst(a, {x: P.var("u")}) for a in block])
    return blocks[0] if all(b == blocks[0] for b in blocks) else None


def _c_text(atoms: list) -> str:
    return " ∧ ".join(f"0 ≤ {poly_lean(a, {'lam': 'lam', 'u': 'u'})}" for a in atoms)


def monotone3_statement(M: dict, atoms: list) -> str:
    """H monotone in the componentwise order on C × C × C (`MonotoneOn3`, PhysVerify.Scheme), for every lam > 0."""
    stencil = " ".join(checks.STENCIL)
    return (f"∀ lam : ℝ, 0 < lam → MonotoneOn3 (fun u : ℝ => {_c_text(atoms)}) "
            f"(fun {stencil} : ℝ => {_h_text(M, {x: x for x in ORDER})})")


def monotone3_proof(tag: str, atoms: list) -> str:
    """`SignCover.monotoneOn3_of_axes` from `<tag>_monotone`: C order-convex (each atom affine in u with slope a
    rational multiple of lam > 0), and each axis hypothesis from the conjunct of `<tag>_monotone`, the box
    C s ∧ C v ∧ C w regrouped into the flat CFL conjunction it states."""
    m = len(atoms)
    grp = lambda p: p[0] if m == 1 else "⟨" + ", ".join(p) + "⟩"
    hx, hz = [f"hx{j}" for j in range(m)], [f"hz{j}" for j in range(m)]
    conv = "first | linarith | nlinarith [k1, k2, hlam]"
    lines = ["intro lam hlam",
             f"obtain ⟨m1, m2, m3⟩ := {tag}_monotone lam hlam",
             "refine SignCover.monotoneOn3_of_axes ?_ ?_ ?_ ?_",
             "· intro x y z hx hz hxy hyz",
             "  try dsimp only at hx hz ⊢",
             "  have k1 := mul_le_mul_of_nonneg_left hxy hlam.le",
             "  have k2 := mul_le_mul_of_nonneg_left hyz hlam.le",
             f"  obtain {grp(hx)} := hx",
             f"  obtain {grp(hz)} := hz",
             f"  exact {conv}" if m == 1 else "  exact ⟨" + ", ".join(f"by {conv}" for _ in range(m)) + "⟩"]
    for k in range(len(checks.STENCIL)):
        cs = [[f"c{k2 * m + j}" for j in range(m)] for k2 in range(len(checks.STENCIL))]
        flat = [c for block in cs for c in block]
        lines += [f"· intro v w a b h",
                  f"  exact m{k + 1} v w a b (fun s hs => by",
                  f"    obtain ⟨{', '.join(grp(b) for b in cs)}⟩ := h s hs",
                  f"    exact ⟨{', '.join(flat)}⟩)"]
    return "\n".join(lines)


def gluing_obligation(spec: dict, r: dict, tag: str) -> list:
    """`whole_obligation`'s theorems, then one theorem per stencil argument (H non-decreasing in it on every
    segment of its axis inside the CFL region), `<tag>_monotone`, the three together, and, when the CFL region is
    a product of one per-value condition C (`per_value_cfl`), `<tag>_monotone3`: H monotone in the componentwise
    order on C × C × C, last."""
    M = monotone_parts(spec, r)
    items = whole_obligation(spec, r, tag)
    items += [(_mono_name(tag, x), mono_statement(M, x), mono_proof(M, x, tag)) for x in checks.STENCIL]
    items += [(f"{tag}_monotone", monotone_statement(M), monotone_proof(tag))]
    atoms = per_value_cfl(M)
    if atoms is not None:
        items += [(f"{tag}_monotone3", monotone3_statement(M, atoms), monotone3_proof(tag, atoms))]
    return items


def gluing_source(items: list) -> str:
    """The file `check_batch` writes for the gluing theorems (more Mathlib imports and the GLUING lemmas)."""
    return (f"import {GMODULE}\nopen {OPENS}\n\n{GPREAMBLE}\n"
            + "".join(lean_backend._theorem(*it) + "\n" for it in items))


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


def judge(items: list, rec: dict, gluing: bool = False) -> bool:
    """Acceptance by `lean_backend.check_batch` itself, its `_run` answered from the record: every theorem of
    the file accepted. gluing: the file of `gluing_source` (its imports and preamble); a `Prefixed` file (the dense route,
    the depth files): its own."""
    saved = lean_backend._run
    lean_backend._run = lambda src, timeout: (rec["exit"] == 0, rec["log"])
    try:
        if isinstance(items, Prefixed):
            pre, mod = PREAMBLE + "\n\n" + items.pre, items.module
        else:
            pre, mod = (GPREAMBLE, GMODULE) if gluing else (PREAMBLE, MODULE)
        out = lean_backend.check_batch(items, preamble=pre, module=mod, opens=OPENS)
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


HARTEN_RESULTS = OUT / "lean_harten_results.json"
_HALVES: dict = {}                       # unit id -> (half-cells of the unpruned split, of them kept by the check)
# the negative cases: the whole-domain theorem with a kept half-cell left out of the statement, which Lean must reject
# (a point inside that half, e.g. u0 > um1, is on no other listed half); for superbee (the dense route) its kept leaf 1
# left out of the generic-point theorem (a point inside it, off every hyperplane, is on no other leaf)
NEGATIVE_HARTEN = (('benchmark/outside ["lax-friedrichs-global-advection.json", {}]', 0),
                   ("schemes/limiters/advection-superbee.json", 1))


def harten_units(store: dict) -> list[str]:
    """The units whose store has a tvd_harten-decided verdict with the per-cell label."""
    return sorted(uid for uid, rec in store["specs"].items()
                  if any(v["guarantee"].startswith(lean_cert.LEAN_CELLS) and v.get("lean_check") == "tvd_harten"
                         for v in rec.get("claims", [])))


_OBS: dict = {}          # (route, unit ids, negative) -> obligations: their texts depend on the unit ids only


def _memo(key: tuple, build) -> dict:
    """A copy of build()'s dict, built once per key (superbee's dense obligation takes about a minute)."""
    if key not in _OBS:
        _OBS[key] = build()
    return dict(_OBS[key])


def harten_obligations(store: dict, negative: bool = False) -> dict:
    """{unit id: [(name, statement, proof)]} (`harten_obligation`, tags t0, t1, ...) or {unit id: "not stated: ..."};
    with negative=True also {"<unit id> without half k": (...)} for NEGATIVE_HARTEN."""
    return _memo(("harten", tuple(harten_units(store)), negative), lambda: _harten_obligations(store, negative))


def _harten_obligations(store: dict, negative: bool) -> dict:
    from physverify import schemes
    from physverify.schemes import limiters as Lm
    ids = harten_units(store)
    specs = unit_specs(set(ids) | {uid for uid, _ in NEGATIVE_HARTEN} if negative else set(ids))
    # tags in MAIN_STORE's order, then the store's other units: a unit's text is the same for every store
    ref = harten_units(main_store()[1])
    order = ref + [u for u in ids if u not in ref]
    # a unit outside MAIN_STORE takes the tag of the first such unit with the same update, range and flux (superbee
    # is in the pinned run twice, once through benchmark/scheme-claims), so both have one text and one Lean run
    same = {u: (lmp_statement(s), Lm._advection(s)) for u in order[len(ref):] for s in [schemes.exact_numbers(specs[u])]}
    out = {}
    for uid in ids:
        spec = schemes.exact_numbers(specs[uid])
        r = Lm.tvd_harten(spec)
        twin = uid if uid in ref else next(u for u in order[len(ref):] if same[u] == same[uid])
        try:
            out[uid] = harten_obligation(spec, r, f"t{order.index(twin)}")
            ob = out[uid]
            halves = ob.leaves if isinstance(ob, Dense) else sum(1 for name, _, _ in ob if "_leaf" in name)
            _HALVES[uid] = (halves, len(lean_cert._tvd_goals(spec, r)) // 2)
        except (Unsupported, P.Undecided, ValueError, KeyError) as ex:
            out[uid] = f"not stated: {ex}"
    if negative:
        for n, (uid, k) in enumerate(NEGATIVE_HARTEN):
            spec = schemes.exact_numbers(specs[uid])
            out[f"{uid} without half {k}"] = harten_obligation(spec, Lm.tvd_harten(spec), f"tn{n}", drop=k)
    return out


def harten_all(negative: bool = False) -> dict:
    """`harten_obligations` of MAIN_STORE, then of PAPER_STORE's other units (superbee's tvd_harten verdicts are
    per-cell only in the pinned run): every text emit-harten writes and ingest-harten records."""
    out = harten_obligations(main_store()[1], negative=negative)
    for uid, ob in harten_obligations(main_store(_paper_numbers().PAPER_STORE)[1]).items():
        out.setdefault(uid, ob)
    return out


def emit_harten(dest: Path) -> None:
    """One .lean file per unit (`harten_source`: the preamble of the monotonicity files, and for the dense route
    its own after it) and jobs.json."""
    dest.mkdir(parents=True, exist_ok=True)
    jobs = {}
    for uid, ob in harten_all(negative=True).items():
        if isinstance(ob, str):
            print(f"{uid}: {ob}")
            continue
        src = harten_source(ob)
        h = sha(src)
        (dest / f"{h}.lean").write_text(src)
        jobs[h] = {"unit": uid, "name": ob[-1][0]}
        print(f"{uid}: {ob[-1][0]} -> {h}.lean ({len(src)} chars, {len(ob)} theorems)")
    (dest / "jobs.json").write_text(json.dumps(jobs, indent=1, ensure_ascii=False))


def ingest_harten(results: Path) -> None:
    """As `ingest_gluing`, into HARTEN_RESULTS (files of `harten_source`, judged with their preamble)."""
    _ingest_into(results, harten_all(negative=True), harten_source, HARTEN_RESULTS, gluing=False)


def harten_status(store: dict, results: dict) -> dict:
    """{unit id: {"status", "seconds", "name", "theorems", "halves", "kept", "statements"}} for `harten_units(store)`
    (statements: [(name, statement)] of the whole-domain theorem and the local maximum principle)."""
    out = {}
    for uid, ob in harten_obligations(store).items():
        if isinstance(ob, str):
            out[uid] = {"status": "not stated", "seconds": None, "name": None, "theorems": None, "halves": None,
                        "kept": None, "statements": [], "note": ob}
            continue
        t = results["theorems"].get(sha(harten_source(ob)))
        out[uid] = {"status": "not run" if t is None else t["status"], "seconds": None if t is None else t["seconds"],
                    "name": ob[-1][0], "theorems": len(ob), "halves": _HALVES[uid][0], "kept": _HALVES[uid][1],
                    "statements": [(n, s) for n, s, _ in ob if "_leaf" not in n]}
    return out


def _harten_section(store: dict) -> tuple[list, dict]:
    """(lines, harten_status) for the units whose tvd_harten cells have a whole-domain theorem (`harten_obligation`)
    and its Lean record (HARTEN_RESULTS, timed on its own host). The levels above take its accepted claims through
    `CLAIM_LIFTS`, not from this section."""
    results = json.loads(HARTEN_RESULTS.read_text()) if HARTEN_RESULTS.exists() else {"theorems": {}}
    st = harten_status(store, results)
    out = ["", "## Lean whole-domain theorems of tvd_harten (the local maximum principle)", "",
           f"Generated from `{HARTEN_RESULTS.relative_to(ROOT)}`. `limiters._tvd_cells` certifies Harten's two conditions "
           "with the upwind split (C >= 0 and C <= 1, where H - u_i = -C (u_i - u_(i-1)) for a > 0) on each closed "
           "half-cell (a sign cell split once more by the sign of the upwind difference), and drops the nodes of the split "
           "and the halves that a Farkas certificate shows to lie in a hyperplane. Every atom is a homogeneous linear form, "
           "so no cell is empty: the dropped ones are lower-dimensional, and the check's cover argument for them is "
           "topological (in Python). Here the split is redone with nothing dropped (`harten_tree`), every leaf a "
           "half-cell, so `SignCover.whole` applies unchanged. `<tag>_tvd_harten_whole`: for lam > 0 with lo <= a*lam <= "
           "hi, at every state (u_(i-2), ..., u_(i+2)) some listed half-cell holds, H (|x| as Real.sqrt (x ^ 2)) equals "
           "its polynomial there, and both conditions hold there. On a kept half the conditions are the statements of the "
           "check's per-cell theorems; on a dropped one they are true as well and proven from a Farkas certificate in nu "
           "found for that leaf (the same planner), not assumed. From it, `<tag>_local_max_principle` is the verdict's "
           "claim itself: H lies between any bounds of its five stencil values (`LocalMaxPrinciple` of "
           "PhysVerify.Scheme) for every lam with lo <= a*lam <= hi, the spec's closed range claims.tvd_cfl, lam = 0 "
           "included. Its proof splits on lam: at lam = 0, H is u_i; for lam > 0 it is the whole-domain theorem. (The "
           "refutation side negates the same statement with lam > 0 added, a narrower claim.) An independent review of "
           "the earlier statements, which assumed lam > 0 and so left lam = 0 out, is in `benchmark/sign_cover/referee/`. "
           "Later reviews there found the closed-range statements to match their specs: minmod's and the global "
           "Lax-Friedrichs's (`harten-depth-statements-review.json`) and superbee's in ASSURANCE_PIN.md "
           "(`monotone3-superbee-statements-review.json`). "
           "This section lifts, in the counts above, the local_max_principle_under_cfl verdicts of the units whose "
           "`<tag>_local_max_principle` is accepted for the current text (`CLAIM_LIFTS`): that theorem is the claim "
           "itself. Harten's lemma (TV non-increasing) is not part of these theorems, so the tvd_under_cfl verdicts "
           "that rest on tvd_harten (superbee's, in the pinned run) stay `Lean, per cell + cover in Python`: TV "
           "non-increase is not proved per unit.", "",
           f"A split of more than {HARTEN_FULL_MAX} half-cells (superbee: 722 sign leaves, 1444 half-cells, of which "
           "the check keeps 50; written out as above the whole statement alone would be about 30 MB) takes the dense "
           "route (`dense_obligation`): its leaves are the check's own split, a dropped node or half a leaf with no "
           "theorem, a kept half a leaf with the check's per-cell theorems as above, and H is a definition `<tag>_H`. "
           "`<tag>_tvd_harten_generic`: at every state off the hyperplanes {x = 0} of the split's atoms (x a node or the "
           "upwind difference) H lies between u_i and its upwind neighbour; a dropped leaf cannot hold there, since the "
           "Farkas certificate that dropped it puts it in one of those hyperplanes (linarith finds it again). "
           "`<tag>_tvd_harten_whole`: the same at every state, lam > 0 and lo <= a*lam <= hi: H is continuous and the "
           "conclusion closed, and v + t*d (d a fixed rational direction on no hyperplane) is off all of them for every "
           "small t > 0 (`SignCover.eventually_ne`, `SignCover.at_zero`). This is the check's own cover argument for "
           "the dropped cells (lower-dimensional, so the kept closed cells cover a dense set), here checked by Lean. "
           "The claim is then proven from it as above.", "",
           "| unit | leaves of the split (kept halves + dropped) | theorems | Lean | wall s |", "|---|---:|---:|---|---:|"]
    for uid, w in sorted(st.items()):
        halves = "" if w["halves"] is None else f"{w['halves']} ({w['kept']} + {w['halves'] - w['kept']})"
        out.append(f"| {uid} | {halves} | {w['theorems'] or ''} | {w.get('note') or w['status']} | "
                   f"{'' if w['seconds'] is None else w['seconds']} |")
    host = results.get("host")
    if host:
        out += ["", f"Wall time: `lake env lean` on one file per unit (the generic lemmas, one theorem per half-cell, the "
                f"whole-domain theorem and the claim), import included, on {host.get('name', '?')} "
                f"({host.get('cpus', '?')} CPUs)."]
    done = [(uid, w) for uid, w in sorted(st.items()) if w["status"] == "accepted"]
    if done:
        out += ["", "Statements of the accepted claims (`#print axioms`: propext, Classical.choice, Quot.sound only):"]
        for uid, w in done:
            out += ["", f"{uid}:", "", "```lean"]
            out += [f"theorem {n} : {s}" for n, s in w["statements"] if n.endswith("_local_max_principle")]
            out += ["```"]
    return out, st


DEPTH_RESULTS = OUT / "lean_depth_results.json"
_DCELLS: dict = {}                       # unit id -> number of cells (leaves of the split tree)
# the negative case: lax-friedrichs's claim stated with the CFL bound 3/2 instead of 9/10, which is false (an exact
# positive stencil state with h_i^{n+1} < 0, `systems._depth_point`); Lean must reject it
NEGATIVE_DEPTH = (("schemes/systems/shallow-water-lax-friedrichs.json", Fraction(3, 2)),)


def depth_units(store: dict) -> list[str]:
    """The units whose store has a depth_positivity_exact-decided verdict with the per-cell label."""
    return sorted(uid for uid, rec in store["specs"].items()
                  if any(v["guarantee"].startswith(lean_cert.LEAN_CELLS) and v.get("lean_check") == "depth_positivity_exact"
                         for v in rec.get("claims", [])))


def _depth_checked(spec: dict) -> tuple[dict, dict]:
    from physverify import schemes
    spec = schemes.exact_numbers(spec)
    return spec, systems.depth_positivity_exact(spec)


def depth_obligations(store: dict, negative: bool = False) -> dict:
    """{unit id: [(name, statement, proof)]} (`depth_obligation`, tags d0, d1, ... in MAIN_STORE's order) or {unit id:
    "not stated: ..."}; with negative=True also {"<unit id> with cfl c": (...)} for NEGATIVE_DEPTH."""
    return _memo(("depth", tuple(depth_units(store)), negative), lambda: _depth_obligations(store, negative))


def _depth_obligations(store: dict, negative: bool) -> dict:
    ids = depth_units(store)
    specs = unit_specs(set(ids) | {uid for uid, _ in NEGATIVE_DEPTH} if negative else set(ids))
    ref = depth_units(main_store()[1])
    order = ref + [u for u in ids if u not in ref]
    out = {}
    for uid in ids:
        spec, r = _depth_checked(specs[uid])
        try:
            out[uid] = depth_obligation(spec, r, f"d{order.index(uid)}")
            _DCELLS[uid] = len(depth_parts(spec, r)["cells"])
        except (Unsupported, P.Undecided, ValueError, KeyError) as ex:
            out[uid] = f"not stated: {ex}"
    if negative:
        for n, (uid, c) in enumerate(NEGATIVE_DEPTH):
            spec, r = _depth_checked(specs[uid])
            out[f"{uid} with cfl {c}"] = depth_obligation(spec, r, f"dn{n}", cfl=c)
    return out


def emit_depth(dest: Path) -> None:
    """One .lean file per unit (`source`, the same preamble as the monotonicity files) and jobs.json."""
    _, store = main_store()
    dest.mkdir(parents=True, exist_ok=True)
    jobs = {}
    for uid, ob in depth_obligations(store, negative=True).items():
        if isinstance(ob, str):
            print(f"{uid}: {ob}")
            continue
        src = source(ob)
        h = sha(src)
        (dest / f"{h}.lean").write_text(src)
        jobs[h] = {"unit": uid, "name": ob[-1][0]}
        print(f"{uid}: {ob[-1][0]} -> {h}.lean ({len(src)} chars, {len(ob)} theorems)")
    (dest / "jobs.json").write_text(json.dumps(jobs, indent=1, ensure_ascii=False))


def ingest_depth(results: Path) -> None:
    """As `ingest_harten`, into DEPTH_RESULTS."""
    _, store = main_store()
    _ingest_into(results, depth_obligations(store, negative=True), source, DEPTH_RESULTS, gluing=False)


def depth_status(store: dict, results: dict) -> dict:
    """{unit id: {"status", "seconds", "name", "theorems", "cells", "statements"}} for `depth_units(store)`
    (statements: [(name, statement)] of the claim)."""
    out = {}
    for uid, ob in depth_obligations(store).items():
        if isinstance(ob, str):
            out[uid] = {"status": "not stated", "seconds": None, "name": None, "theorems": None, "cells": None,
                        "statements": [], "note": ob}
            continue
        t = results["theorems"].get(sha(source(ob)))
        out[uid] = {"status": "not run" if t is None else t["status"], "seconds": None if t is None else t["seconds"],
                    "name": ob[-1][0], "theorems": len(ob), "cells": _DCELLS[uid],
                    "statements": [(n, s) for n, s, _ in ob if n.endswith("_positive_depth_all_n")]}
    return out


def _depth_section(store: dict) -> tuple[list, dict]:
    """(lines, depth_status) for the units whose depth_positivity_exact cells have a whole-domain theorem
    (`depth_obligation`) and its Lean record (DEPTH_RESULTS, timed on its own host). The levels above take its
    accepted claims over every step n through `CLAIM_LIFTS`, not from this section."""
    results = json.loads(DEPTH_RESULTS.read_text()) if DEPTH_RESULTS.exists() else {"theorems": {}}
    st = depth_status(store, results)
    out = ["", "## Lean whole-domain theorems of depth_positivity_exact (positive depth)", "",
           f"Generated from `{DEPTH_RESULTS.relative_to(ROOT)}`. `systems.depth_positivity_exact` writes the depth update "
           "with m_j = h_j u_j, splits it into closed sign cells, and keeps each sqrt(g h_j) as a variable s_j; its "
           "certificates (every depth coefficient c_j >= 0, and one of them or their sum > 0) are over w_j = lam u_j and "
           "z_j = lam s_j with z_j only known >= 0, forgetting z_j^2 = lam^2 g h_j. Those per-cell facts are universally "
           "quantified, so here they are used at z_j = lam Real.sqrt (g h_j): the square root of g h_j is eliminated, not "
           "bounded, and nothing about it is assumed beyond Real.sqrt's own facts (>= 0, and > 0 as g h_j > 0). With s_j "
           "printed as that root, the cells' atoms are functions of the real state, the split tree is full (no cell is "
           "dropped), and `SignCover.whole` applies unchanged. `<tag>_depth_whole`: for lam > 0, g > 0, h_j > 0 and "
           "lam (|u_j| + sqrt(g h_j)) <= c at the three stencil cells, some cell holds, h_i^{n+1} (its other square roots "
           "|x| as Real.sqrt (x ^ 2), rewritten on the cell) equals sum_j c_j h_j there, every c_j >= 0 and sum_j c_j > 0. "
           "From it, `<tag>_positive_depth` is one step over the spec's variables (h_j, m_j): h_j^n > 0 and "
           "lam (|m_j / h_j| + sqrt(g h_j)) <= c for j = i-1, i, i+1 give h_i^{n+1} > 0. From that, by induction over n "
           "in Lean (`DepthInduction.step_induction`, in the depth files' own preamble), `<tag>_positive_depth_all_n` "
           "is the verdict's claim itself, over every step: on cells with neighbour maps L, R (a periodic grid, or a "
           "boundary that copies grid states into ghost cells), for lam > 0 and g > 0, positive initial depth, the "
           "orbit (h^n, m^n) of the unit's full update (depth and momentum as the spec writes them, at the stencil L i, "
           "i, R i) and the CFL condition at every cell of every step before n (a hypothesis about the orbit itself), "
           "h^n_i > 0 at every cell. An accepted `<tag>_positive_depth_all_n` for the current text lifts the unit's "
           "positive_depth_under_cfl verdicts in the counts above (`CLAIM_LIFTS`); the one-step theorem alone never "
           "does. Unlike the tvd_harten claims above, these keep lam > 0 as "
           "a hypothesis, and rightly: the check's claim is for lam = dt/dx > 0 with an upper CFL bound only (no closed "
           "range that holds 0), and Lax-Friedrichs's flux divides by 2*lam, undefined at lam = 0. An independent review "
           "found the `<tag>_positive_depth` statements to match their specs: "
           "`benchmark/sign_cover/referee/harten-depth-statements-review.json`; a review of the "
           "`<tag>_positive_depth_all_n` statements against the claim found them to match "
           "(`benchmark/sign_cover/referee/depth-all-n-statements-review.json`, not blind).", "",
           "| unit | cells | theorems | Lean | wall s |", "|---|---:|---:|---|---:|"]
    for uid, w in sorted(st.items()):
        out.append(f"| {uid} | {'' if w['cells'] is None else w['cells']} | {w['theorems'] or ''} | "
                   f"{w.get('note') or w['status']} | {'' if w['seconds'] is None else w['seconds']} |")
    host = results.get("host")
    if host:
        out += ["", f"Wall time: `lake env lean` on one file per unit (the generic lemmas and the induction, one theorem "
                f"per cell, the whole-domain theorem, the step and the claim), import included, on {host.get('name', '?')} "
                f"({host.get('cpus', '?')} CPUs)."]
    done = [(uid, w) for uid, w in sorted(st.items()) if w["status"] == "accepted"]
    if done:
        out += ["", "Statements of the accepted claims (`#print axioms`: propext, Classical.choice, Quot.sound only):"]
        for uid, w in done:
            out += ["", f"{uid}:", "", "```lean"]
            out += [f"theorem {n} : {s}" for n, s in w["statements"]]
            out += ["```"]
    return out, st


def gluing_obligations(store: dict) -> dict:
    """{unit id: [(name, statement, proof)]} (`gluing_obligation`) or {unit id: "not stated: ..."}, for the units
    of `obligations` (same tags)."""
    ids = cell_units(store)
    specs = unit_specs(set(ids))
    out = {}
    for n, uid in enumerate(ids):
        spec, r = _checked(specs[uid])
        if r["status"] != checks.VERIFIED:
            out[uid] = f"not stated: monotonicity is {r['status']} now"
            continue
        try:
            out[uid] = gluing_obligation(spec, r, f"u{n}")
        except (Unsupported, P.Undecided, ValueError, KeyError) as ex:
            out[uid] = f"not stated: {ex}"
    return out


def emit_gluing(dest: Path, only: str | None = None) -> None:
    """One .lean file per unit (`gluing_source`), and jobs.json; `only`: the units whose id contains it."""
    _, store = main_store()
    dest.mkdir(parents=True, exist_ok=True)
    jobs = {}
    for uid, ob in gluing_obligations(store).items():
        if only and only not in uid:
            continue
        if isinstance(ob, str):
            print(f"{uid}: {ob}")
            continue
        src = gluing_source(ob)
        h = sha(src)
        (dest / f"{h}.lean").write_text(src)
        jobs[h] = {"unit": uid, "name": ob[-1][0]}
        print(f"{uid}: {ob[-1][0]} -> {h}.lean ({len(src)} chars, {len(ob)} theorems)")
    (dest / "jobs.json").write_text(json.dumps(jobs, indent=1, ensure_ascii=False))


def ingest_gluing(results: Path) -> None:
    """As `ingest`, into GLUE_RESULTS (results/host.json names the machine; records of another host are not
    mixed in: a host change starts the file afresh)."""
    _, store = main_store()
    _ingest_into(results, gluing_obligations(store), gluing_source, GLUE_RESULTS, gluing=True)


def _ingest_into(results: Path, obs: dict, src, dest: Path, gluing: bool) -> None:
    host = json.loads((results / "host.json").read_text())
    old = json.loads(dest.read_text()) if dest.exists() else {"theorems": {}}
    current = {sha(src(ob)) for ob in obs.values() if not isinstance(ob, str)}
    keep = old["theorems"] if old.get("host") == host else {}
    out = {"host": host, "theorems": {h: t for h, t in keep.items() if h in current}}
    for uid, ob in obs.items():
        if isinstance(ob, str):
            continue
        h = sha(src(ob))
        if not (results / f"{h}.exit").exists():
            continue
        rec = {"exit": int((results / f"{h}.exit").read_text().strip()), "log": (results / f"{h}.log").read_text(),
               "seconds": round(float((results / f"{h}.time").read_text().strip()), 1)}
        ok = judge(ob, rec, gluing=gluing)
        errors = [ln for ln in rec["log"].splitlines() if ": error" in ln][:5]
        out["theorems"][h] = {"unit": uid, "name": ob[-1][0], "theorems": len(ob), "status": "accepted" if ok else "rejected",
                              "exit": rec["exit"], "seconds": rec["seconds"],
                              "log": rec["log"] if ok else "\n".join(
                                  ln for ln in rec["log"].splitlines() if ": error" in ln or "depends on axioms" in ln),
                              **({"errors": errors} if errors else {})}
    dest.write_text(json.dumps(out, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
    print(f"wrote {dest}: {sum(t['status'] == 'accepted' for t in out['theorems'].values())} accepted of {len(out['theorems'])}")


def gluing_status(store: dict, results: dict) -> dict:
    """{unit id: {"status", "seconds", "name", "statement", "conclusions"}} for the units of `gluing_obligations`
    (name, statement: the file's last theorem; conclusions: [(name, statement)] of `<tag>_monotone` and, when
    stated, `<tag>_monotone3`)."""
    out = {}
    for uid, ob in gluing_obligations(store).items():
        if isinstance(ob, str):
            out[uid] = {"status": "not stated", "seconds": None, "name": None, "statement": None, "conclusions": []}
            continue
        t = results["theorems"].get(sha(gluing_source(ob)))
        out[uid] = {"status": "not run" if t is None else t["status"], "seconds": None if t is None else t["seconds"],
                    "name": ob[-1][0], "statement": ob[-1][1],
                    "conclusions": [(n, s) for n, s, _ in ob if re.fullmatch(r"u\d+_monotone3?", n)]}
    return out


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


def _other_cell_checks(store: dict, uid: str, claim: str, check: str = "monotonicity") -> bool:
    """True if a check the verdict rests on, other than `check` (the one that decided it), also carries the per-cell
    label."""
    from physverify.schemes import claims as C
    by = {r["check"]: r.get("guarantee", "") for r in store["specs"][uid].get("checks", [])}
    return any(by.get(c, "").startswith(lean_cert.LEAN_CELLS) for c in C.rests_on(claim, [check]) if c != check)


def lifted(store: dict, uid: str, v: dict) -> bool:
    """True if the stored verdict v of unit uid is one the unit's whole-domain theorem lifts to `Lean, whole domain
    (new)` when Lean accepts it: a decided verdict with the per-cell label that rests on monotonicity and on no other
    per-cell check (the condition of table_text and level)."""
    return (v["verdict"] != "UNKNOWN" and v["guarantee"].startswith(lean_cert.LEAN_CELLS)
            and v.get("lean_check") == "monotonicity" and not _other_cell_checks(store, uid, v["claim"]))


# The verdicts other than monotonicity's that a whole-domain theorem lifts to `Lean, whole domain (new)`, and only
# these: claim -> (the check whose per-cell label the verdict has, the record file, the obligations of that check's
# units, the suffix of the theorem that states the claim, the last theorem of the unit's file). tvd_under_cfl is not
# here: its verdicts rest on tvd_harten too, but its claim (TV non-increasing) is not proved per unit; the theorems of
# lean_harten_results.json state the local maximum principle only.
CLAIM_LIFTS = {
    "local_max_principle_under_cfl": ("tvd_harten", HARTEN_RESULTS, harten_obligations, "_local_max_principle"),
    # the claim over every step n (induction over n in Lean); the one-step `<tag>_positive_depth` never lifts
    "positive_depth_under_cfl": ("depth_positivity_exact", DEPTH_RESULTS, depth_obligations, "_positive_depth_all_n"),
}


def claim_lift(store: dict, uid: str, v: dict) -> str | None:
    """The claim of CLAIM_LIFTS under which the stored verdict v of unit uid is lifted when its unit's theorem is
    accepted (`claim_theorems`): a decided verdict of that claim with the per-cell label of the entry's check and no
    other per-cell check it rests on; None for every other verdict."""
    lift = CLAIM_LIFTS.get(v["claim"])
    if (lift is None or v["verdict"] == "UNKNOWN" or not v["guarantee"].startswith(lean_cert.LEAN_CELLS)
            or v.get("lean_check") != lift[0] or _other_cell_checks(store, uid, v["claim"], lift[0])):
        return None
    return v["claim"]


def claim_theorems(store: dict, records: dict | None = None) -> dict:
    """{claim of CLAIM_LIFTS: {unit id: {"status", "seconds", "name", "theorems", "note", "record"}}} over the units of
    the entry's obligations. status "accepted" only if the record file (`records[path]` if given, else the file)
    has an accepted record for the unit's CURRENT text (by its sha, as `whole_theorems`) and that file's last theorem
    is the claim's (`<tag><suffix>`); else "rejected", "not run" (no record for this text) or "not stated" (no
    theorem, or the file does not end in the claim). Only "accepted" lifts."""
    out = {}
    for claim, (_, path, obligations_of, suffix) in CLAIM_LIFTS.items():
        if records is not None and path in records:
            res = records[path]
        else:
            res = json.loads(path.read_text()) if path.exists() else {"theorems": {}}
        out[claim] = {}
        for uid, ob in obligations_of(store).items():
            e = {"status": "not stated", "seconds": None, "name": None, "theorems": None, "record": path.name}
            if isinstance(ob, str):
                out[claim][uid] = {**e, "note": ob}
                continue
            if not ob[-1][0].endswith(suffix):
                out[claim][uid] = {**e, "note": f"the file ends in {ob[-1][0]}, not the claim (*{suffix})"}
                continue
            t = res["theorems"].get(sha(source(ob)))
            e = {**e, "name": ob[-1][0], "theorems": len(ob)}
            if t is None:
                out[claim][uid] = {**e, "status": "not run", "note": "not run in Lean for this text"}
            elif t["name"] != ob[-1][0]:
                out[claim][uid] = {**e, "status": "not stated", "note": f"the record is of {t['name']}, not the claim"}
            elif t["status"] == "accepted":
                out[claim][uid] = {**e, "status": "accepted", "seconds": t["seconds"], "note": "accepted"}
            else:
                out[claim][uid] = {**e, "status": "rejected", "seconds": t["seconds"],
                                   "note": "rejected: " + "; ".join(t.get("errors", []))[:300]}
    return out


def whole_by_kind(store: dict, results: dict, claims: bool = True) -> dict:
    """{claim kind: {unit id: whole_theorems entry, plus "verdicts": that kind's verdicts on the unit}}: which
    whole-domain theorem each lifted verdict rests on, by the verdict's claim kind (as the assurance table names it).
    Verdicts of one kind on one unit share the unit's theorem, so it is listed once; one theorem may serve several
    kinds (e.g. monotone_under_cfl and selects_entropy_solution on burgers-rusanov.json). With `claims`, also the
    verdicts of CLAIM_LIFTS, each with its `claim_theorems` entry (whose "record" names the record file: another
    host than lean_results.json's); without, the monotonicity theorems of `results` only."""
    whole, out = whole_theorems(store, results), {}
    ct = claim_theorems(store) if claims else {}
    for uid, rec in store["specs"].items():
        for v in rec.get("claims", []):
            ck = claim_lift(store, uid, v) if claims else None
            if lifted(store, uid, v):
                entry = whole[uid]
            elif ck is not None:
                entry = ct[ck].get(uid) or {"status": "not stated", "seconds": None, "name": None, "theorems": None,
                                            "note": "no theorem stated", "record": CLAIM_LIFTS[ck][1].name}
            else:
                continue
            e = out.setdefault(v.get("kind") or v["claim"], {}).setdefault(uid, {**entry, "verdicts": []})
            e["verdicts"].append(v["verdict"])
    return out


def level_rows(path: Path | None = None, records: dict | None = None) -> tuple[Path, dict, dict, list]:
    """(path, store, whole_status, rows) with one row (unit kind, claim kind, verdict, level) per stored verdict of
    the store at `path` (default MAIN_STORE), levelled by `level` exactly as the table does: a per-cell verdict is
    lifted by its unit's accepted monotonicity theorem (`lifted`) or by an accepted theorem of its claim
    (`claim_lift`, `claim_theorems`; `records`: as there)."""
    path, store = main_store(path)
    results = json.loads(RESULTS.read_text()) if RESULTS.exists() else {"theorems": {}}
    whole = whole_status(store, results)
    ct = claim_theorems(store, records)
    rows = []
    for uid, rec in store["specs"].items():
        for v in rec.get("claims", []):
            ck = claim_lift(store, uid, v)
            ok = ((lifted(store, uid, v) and whole.get(uid, (False,))[0])
                  or (ck is not None and ct[ck].get(uid, {}).get("status") == "accepted"))
            rows.append((rec["kind"], v.get("kind") or v["claim"], v["verdict"], level(v, ok)))
    return path, store, whole, rows


# ---------------------------------------------------------------- what each Lean level proves (sub-rows)
#
# Three levels hold verdicts whose Lean theorems prove different things; adding them up as "Lean-proved verdicts" is
# wrong. Each is split here by what the theorem behind the verdict concludes, derived from the verdict (its claim
# kind, deciding check and that check's relation in physverify/schemes/claims.py), never from a count.

WHOLE_DOMAIN, WHOLE_STATEMENT = "Lean, whole domain (new)", "Lean, whole statement"
REPLAYED = "exact rational counterexample, Lean replays it"
# {level: ((sub-row id, label), ...)}; "other" collects whatever no rule places and must stay empty (tests).
SUBLEVELS = {
    WHOLE_DOMAIN: (("monotone", "componentwise monotonicity certificate (cells + cover) of a claim it is equivalent to"),
                   ("conditional", "CONDITIONAL: a monotonicity certificate used as the premise of an implication "
                                   "not formalised in Lean (the row's premise, claims.py)"),
                   ("claim", "the theorem is the claim itself (CLAIM_LIFTS)"),
                   ("other", "other")),
    WHOLE_STATEMENT: (("restricted", "known restricted: the writer's domain is narrower than the claim's (documented "
                                     "range loss)"),
                      ("match", "domain matched by the census (DOMAIN_CENSUS)"),
                      ("unchecked", "unchecked: the kind (or its sub-case) is not in DOMAIN_CENSUS")),
    REPLAYED: (("direct", "direct counterexample: the replayed theorem is the negated claim at a witness"),
               ("necessary", "a NECESSARY condition fails at a witness; the implication to the negated claim is the "
                             "row's premise (claims.py), cited, not in Lean"),
               ("other", "other")),
}

# The domain census (research/next-paper/domain-census.md, written at commit aad1ea85; every cited line re-read at
# this commit, none changed): how the statement writer's hypotheses compare with the claim's domain, for every claim
# kind a verdict can have at `Lean, whole statement`. {(claim kind, sub-case or None): (verdict, census line, writer,
# claim's domain)}. Verdicts: MATCH (the writer's domain is the claim's); MATCH_LAM (the statements assume 0 < lam:
# the claim's domain if lam = dt/dx > 0, as checks.py:3 defines it; narrower by lam < 0 only, against the
# conservation check's printed side condition "lam = dt/dx != 0", where the identity holds too); RESTRICTED (a
# documented range loss: the claimed CFL range contains nu = 0, or half of it needs lam < 0). The census's scalar and
# system rows of `conservative` have the same verdict and are one entry here. A kind or sub-case not listed is
# "unchecked".
MATCH, MATCH_LAM, RESTRICTED = "match", "match if lam > 0", "restricted"
CENSUS_NOTE = "research/next-paper/domain-census.md"
DOMAIN_CENSUS = {
    ("conservative", None): (MATCH_LAM, f"{CENSUS_NOTE}:45-46", "physverify/schemes/lean_cert.py:142 "
                             "(conservation_statement; head :122)", "physverify/claimkinds.py:51-54; side condition "
                             "physverify/schemes/checks.py:263, :274; physverify/schemes/systems.py:219"),
    ("consistent", "flux without lam"): (MATCH, f"{CENSUS_NOTE}:47", "physverify/schemes/lean_cert.py:151 "
                                         "(consistency_statement)", "physverify/claimkinds.py:47-50; "
                                         "physverify/schemes/systems.py:297-298"),
    ("consistent", "flux with lam"): (MATCH_LAM, f"{CENSUS_NOTE}:48", "physverify/schemes/lean_cert.py:151 "
                                      "(consistency_statement)", "physverify/claimkinds.py:47-50; "
                                      "physverify/schemes/checks.py:310-337"),
    ("tvd_monotone_class", None): (MATCH, f"{CENSUS_NOTE}:49", "physverify/schemes/lean_cert.py:394 (class_statement)",
                                   "physverify/claimkinds.py:201-208; benchmark/classes/monotone-flux-class.json:4-5"),
    ("del_equations", None): (MATCH, f"{CENSUS_NOTE}:50", "physverify/variational.py:237 (statement)",
                              "physverify/claimkinds.py:374-377; physverify/variational.py:16-17"),
    ("discrete_momentum_conserved", None): (MATCH, f"{CENSUS_NOTE}:51", "physverify/variational.py:237 (statement)",
                                            "physverify/claimkinds.py:378-383"),
    ("update_conserves", None): (MATCH, f"{CENSUS_NOTE}:52", "physverify/variational.py:836 (update_statement); "
                                 "physverify/kernel.py:63", "physverify/claimkinds.py:384-388; "
                                 "physverify/variational.py:572"),
    ("update_conserves_order_p", None): (MATCH, f"{CENSUS_NOTE}:53", "physverify/variational.py:836; "
                                         "physverify/kernel.py:63", "physverify/claimkinds.py:389-395"),
    # done before the census (its line 6): the claimed range contains nu = 0, or (Lax-Friedrichs, nu in [-1, 1]) half
    # of it needs lam < 0; papers/workshop-exact-checker-supplement/main.tex (Section D) and
    # research/next-paper/p1-lift-options.md
    ("positive_under_cfl", None): (RESTRICTED, f"{CENSUS_NOTE}:6", "physverify/schemes/lean_cert.py:162 "
                                   "(positivity_statement)", "the spec's claims.positive_cfl range"),
    ("tvd_under_cfl", None): (RESTRICTED, f"{CENSUS_NOTE}:6", "physverify/schemes/lean_cert.py:312, :320 "
                              "(_tvd_head, harten_obligations: TVD through Harten's lemma)", "the spec's claims.tvd_cfl range"),
}


def lam_in_flux(spec: dict) -> bool:
    """True if a numerical flux the consistency statement writes (lean_cert.layout's "nf", every component) mentions
    lam: the census's sub-case of `consistent` (a flux without lam makes the statement's `0 < lam` vacuous)."""
    from physverify import schemes
    from physverify.expr import variables
    nf = lean_cert.layout(schemes.exact_numbers(spec))["nf"] or []
    return any("lam" in variables(F) for F in nf)


def census_case(kind: str, spec: dict | None) -> str | None:
    """The census sub-case of a verdict of claim kind `kind` on a unit with `spec` (None for kinds the census does not
    split; for `consistent` without a spec, "no spec", which no census entry has)."""
    if kind != "consistent":
        return None
    if spec is None:
        return "no spec"
    return "flux with lam" if lam_in_flux(spec) else "flux without lam"


def census_entry(kind: str, case: str | None) -> tuple | None:
    """The DOMAIN_CENSUS entry of (kind, case), or None (unchecked)."""
    return DOMAIN_CENSUS.get((kind, case))


# What the Lean theorem replayed for a REFUTED verdict concludes, by its deciding check (`lean_check`):
# NEGATED: the negated claim, or the negation of the statement its EQUIVALENT check decides, at the witness
# (lean_cert.obligations for conservation/consistency/positivity; lean_cert.refutation_obligations, l.433-496: `¬ (...
# TVD ...)`, `¬ (... LocalMaxPrinciple ...)`, `¬ MonotoneOn3` / `¬ MonotoneVec`, `¬ (... 0 ≤ Q)`);
# CONDITION: the check's own condition only (the steady-step identities with uL < uR and f'(uL) < f'(uR)), not the
# claim. A check not listed here has no replayed refutation (classified "other").
NEGATED, CONDITION = "negated claim", "check condition"
REF_THEOREM = {"conservation": NEGATED, "consistency": NEGATED, "positivity": NEGATED, "monotonicity": NEGATED,
               "entropy_stability": NEGATED, "tv_increase": NEGATED, "max_principle_violation": NEGATED,
               "steady_nonentropy_step": CONDITION, "steady_nonentropy_step_semidiscrete": CONDITION}


class JudgeBug(ValueError):
    """A REFUTED verdict whose deciding row is SUFFICIENT: a failing sufficient test can never refute (claims.py)."""


def _row(claim: str, check: str) -> tuple | None:
    """The row (check, relation, premise[, requires]) of `check` under `claim` in claims.CLAIMS, or None."""
    from physverify.schemes import claims as C
    return next((r for r in C.CLAIMS.get(claim, ("", ()))[1] if r[0] == check), None)


def _certificate_meaning(kind: str) -> str | None:
    """For a variational or kernel kind (decided by its own Lean certificate, no lean_check): the name of the Lean
    theorem giving a REFUTED certificate's meaning (variational.MEANING, kernel's MEANING), each a rational point at
    which the claim fails; None if there is none."""
    from physverify import kernel, variational
    texts = [variational.MEANING.get((kind, "REFUTED")), kernel.Kernel.MEANING.get((kind, "REFUTED"))]
    names = {t.split(":", 1)[0] for t in texts if t}
    return ", ".join(sorted(names)) or None


def refutation_class(v: dict) -> tuple[str, str]:
    """(sub-row id, why) of a REFUTED verdict replayed in Lean. A scheme verdict: the relation of its deciding check
    (`lean_check`) under its claim (claims.CLAIMS) and what the replayed theorem concludes (REF_THEOREM); a
    SUFFICIENT relation raises JudgeBug (a sufficient test's failure gives UNKNOWN, never REFUTED). A variational or
    kernel verdict: its REFUTED certificate's meaning theorem, the claim's failure at a rational point (direct)."""
    from physverify.schemes import claims as C
    kind, check = v.get("kind") or v["claim"], v.get("lean_check")
    if check is None:
        m = _certificate_meaning(kind)
        return ("direct", f"{kind}: REFUTED certificate, {m}") if m else ("other", f"{kind}: no deciding check")
    row = _row(v["claim"], check)
    if row is None:
        return "other", f"{check} has no row under {v['claim']}"
    if row[1] == C.SUFFICIENT:
        raise JudgeBug(f"{v['claim']} REFUTED by {check}, a SUFFICIENT row: its failure can never refute")
    theorem = REF_THEOREM.get(check)
    if theorem == NEGATED:
        return "direct", f"{check} ({row[1]}): the negated claim at the witness"
    if theorem == CONDITION:
        return "necessary", f"{check} ({row[1]}): {row[2]}"
    return "other", f"{check}: no replayed theorem kind"


def whole_domain_class(store: dict, uid: str, v: dict) -> tuple[str, str]:
    """(sub-row id, why) of a verdict at `Lean, whole domain (new)`: lifted by a claim theorem (CLAIM_LIFTS) -> "claim";
    lifted by its unit's monotonicity theorem -> by the relation of monotonicity under its claim: EQUIVALENT ->
    "monotone" (the certificate decides the claim itself), SUFFICIENT -> "conditional" (the row's premise, e.g.
    Crandall-Majda for selects_entropy_solution, is an implication not formalised in Lean)."""
    from physverify.schemes import claims as C
    if claim_lift(store, uid, v) is not None:
        return "claim", f"{v['claim']}: the accepted theorem is the claim ({CLAIM_LIFTS[v['claim']][3][1:]})"
    row = _row(v["claim"], v.get("lean_check") or "")
    if row is not None and lifted(store, uid, v):
        if row[1] == C.EQUIVALENT:
            return "monotone", f"{v['claim']}: monotonicity is EQUIVALENT to the claim"
        if row[1] == C.SUFFICIENT:
            return "conditional", f"{v['claim']}: monotonicity is SUFFICIENT through: {row[2]}"
    return "other", f"{v['claim']}: no rule"


def split_rows(path: Path | None = None, records: dict | None = None) -> tuple[Path, dict, list]:
    """(path, store, rows) with one row (unit id, unit kind, claim kind, verdict, level, sub-row id or None, why) per
    stored verdict, in `level_rows` order and with its levels; the sub-row for the levels of SUBLEVELS. A
    whole-statement verdict's sub-row comes from DOMAIN_CENSUS (RESTRICTED -> "restricted", MATCH or MATCH_LAM ->
    "match", not listed -> "unchecked"); its `why` starts with the census verdict."""
    path, store, _, rows = level_rows(path, records)
    verdicts = [(uid, v) for uid, rec in store["specs"].items() for v in rec.get("claims", [])]
    need = {uid for (uid, v), r in zip(verdicts, rows) if r[3] == WHOLE_STATEMENT and r[1] == "consistent"}
    specs = unit_specs(need) if need else {}
    out = []
    for (uid, v), (ukind, kind, verdict, lv) in zip(verdicts, rows):
        sub, why = None, ""
        if lv == WHOLE_DOMAIN:
            sub, why = whole_domain_class(store, uid, v)
        elif lv == REPLAYED:
            sub, why = refutation_class(v)
        elif lv == WHOLE_STATEMENT:
            case = census_case(kind, specs.get(uid))
            e = census_entry(kind, case)
            sub = "unchecked" if e is None else ("restricted" if e[0] == RESTRICTED else "match")
            why = ("unchecked" if e is None else e[0]) + f": {kind}" + (f", {case}" if case else "")
        out.append((uid, ukind, kind, verdict, lv, sub, why))
    return path, store, out


def split_counts(rows: list) -> dict:
    """{level: {sub-row id: count}} over SUBLEVELS (every id listed, zeros included), plus {"lam": n}: the
    whole-statement verdicts the census matches only if lam = dt/dx > 0 (MATCH_LAM; part of "match")."""
    out = {lv: {s: 0 for s, _ in subs} for lv, subs in SUBLEVELS.items()}
    for r in rows:
        if r[4] in out:
            out[r[4]][r[5]] += 1
    out["lam"] = sum(1 for r in rows if r[4] == WHOLE_STATEMENT and r[6].startswith(MATCH_LAM + ":"))
    return out


def _split_section(rows: list) -> list:
    """The table section: each split level's sub-rows with their counts, the census table with its counts per entry,
    and the rules."""
    counts = split_counts(rows)
    per_level = Counter(r[4] for r in rows)
    out = ["", "## What the Lean levels prove (sub-rows)", "",
           "Generated by `split_rows`: three levels hold verdicts whose Lean theorems prove different targets, so their "
           "counts must not be added up as Lean-proved claims. Each is split by what the theorem behind the verdict "
           "concludes, derived from the verdict's claim kind, its deciding check (`lean_check`) and that check's "
           "relation in `physverify/schemes/claims.py`. The sub-rows of a level sum to its count above.", "",
           "| level | sub-row | verdicts |", "|---|---|---:|"]
    for lv, subs in SUBLEVELS.items():
        for s, label in subs:
            if s != "other" or counts[lv][s]:
                out.append(f"| {lv} | {label} | {counts[lv][s]} |")
        out.append(f"| {lv} | total | {per_level[lv]} |")
    out += ["", f"Of the whole-statement verdicts the census matches, {counts['lam']} match only if lam = dt/dx > 0 "
            "(`match if lam > 0`): their statements assume `0 < lam`, and against the conservation check's printed side "
            "condition \"lam = dt/dx != 0\" they are narrower by lam < 0 (where the identity holds too; "
            f"`{CENSUS_NOTE}`).", "",
            "Refutations: a verdict whose deciding row is SUFFICIENT is never counted (`refutation_class` raises): a "
            "sufficient test's failure gives UNKNOWN in `claims.judge_one`, never REFUTED.", "",
            "### The domain census (`DOMAIN_CENSUS`)", "",
            "| claim kind | sub-case | verdict | census | writer | claim's domain | verdicts here |",
            "|---|---|---|---|---|---|---:|"]
    here = Counter(r[6].split(": ", 1)[1] for r in rows if r[4] == WHOLE_STATEMENT)
    for (kind, case), (verdict, line, writer, domain) in DOMAIN_CENSUS.items():
        out.append(f"| {kind} | {case or ''} | {verdict} | `{line}` | {writer} | {domain} | "
                   f"{here[kind + (f', {case}' if case else '')]} |")
    unchecked = sorted({r[6] for r in rows if r[4] == WHOLE_STATEMENT and r[5] == "unchecked"})
    out += ["", "Unchecked whole-statement kinds here: " + ("; ".join(unchecked) or "none") + "."]
    return out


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
           f"- **Lean, whole domain (new)**: `{LEAN_WHOLE}`. For a verdict decided by monotonicity: one Lean theorem over "
           "lam > 0 and the CFL region: at every point some sign cell holds (the split tree and `SignCover.cover`), H with "
           "its square roots equals that cell's polynomial there, and every partial of the polynomial is >= 0 there (the "
           "check's per-cell certificate). Not in Lean for these: that this makes H non-decreasing (H is continuous and "
           "piecewise polynomial; the same step as for the per-cell label). For a verdict of a claim in `CLAIM_LIFTS` ("
           + ", ".join(sorted(CLAIM_LIFTS)) + "): the accepted Lean theorem, last in its unit's file, is the claim itself "
           "(the sections below).",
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
    out += _split_section(split_rows(path)[2])
    out += ["", "## The whole-domain theorems (monotonicity, per unit)", "",
            "| unit | cells | Lean | wall s |", "|---|---:|---|---:|"]
    for uid, (ok, secs, note) in sorted(whole.items()):
        ncells = _cells_of(uid)
        out.append(f"| {uid} | {ncells} | {note} | {'' if secs is None else secs} |")
    host = results.get("host")
    if host:
        out += ["", f"Wall time: `lake env lean` on one file per unit (the generic lemmas, the per-cell facts and the "
                f"whole-domain theorem), import included, on {host.get('name', '?')} ({host.get('cpus', '?')} CPUs)."]
    out += _gluing_section(store)
    hlines, hst = _harten_section(store)
    dlines, dst = _depth_section(store)
    out += hlines + dlines
    open_ = [f"{uid} ({kind}: {w['status']})" for kind, st in (("tvd_harten", hst), ("depth_positivity_exact", dst))
             for uid, w in sorted(st.items()) if w["status"] != "accepted"]
    up, stay = _claim_levels(store, whole)
    out += ["", "Lifted by a theorem of the claim itself (`CLAIM_LIFTS`: an accepted record for the unit's current text, "
            "whose file ends in the claim): " + ("; ".join(f"{c}: {n} verdict(s) on {', '.join(us)}"
                                                         for c, (n, us) in sorted(up.items())) or "none") + ".",
            "", "Not covered: these per-cell verdicts stay `Lean, per cell + cover in Python` in the counts above: "
            + ("; ".join(f"{uid} ({c} {vd}: {why})" for uid, c, vd, why in stay) or "none") + "."
            + "".join(why for c, why in _STAY_WHY.items() if any(s[1] == c for s in stay))
            + (" Without an accepted whole-domain theorem: " + "; ".join(open_) + "." if open_ else ""), ""]
    return "\n".join(out)


_STAY_WHY = {  # why a claim's per-cell verdicts stay, printed when some do
    "tvd_under_cfl": " The tvd_under_cfl ones stay because TV non-increase is not proved per unit: the tvd_harten "
                     "theorems state the local maximum principle only (Harten's lemma, lean/PhysVerify/Harten.lean, is "
                     "not composed with them per unit).",
    "positive_depth_under_cfl": " A positive_depth_under_cfl verdict is lifted only by an accepted "
                                "`<tag>_positive_depth_all_n` (the claim over every step n), never by the one step "
                                "`<tag>_positive_depth`.",
}


def _claim_levels(store: dict, whole: dict) -> tuple[dict, list]:
    """({claim: (verdicts lifted, [unit ids])} by CLAIM_LIFTS, [(unit id, claim, verdict, why)] of the decided per-cell
    verdicts lifted by nothing), as `level_rows` decides."""
    ct, up, stay = claim_theorems(store), {}, []
    for uid, rec in sorted(store["specs"].items()):
        for v in rec.get("claims", []):
            if v["verdict"] == "UNKNOWN" or not v["guarantee"].startswith(lean_cert.LEAN_CELLS):
                continue
            ck = claim_lift(store, uid, v)
            if lifted(store, uid, v):
                if not whole.get(uid, (False,))[0]:
                    stay.append((uid, v["claim"], v["verdict"], "monotonicity theorem " + whole.get(uid, (0, 0, "none"))[2]))
            elif ck is not None:
                w = ct[ck].get(uid, {"status": "not stated", "note": "no theorem stated"})
                if w["status"] == "accepted":
                    n, us = up.get(ck, (0, []))
                    up[ck] = (n + 1, us + ([uid] if uid not in us else []))
                else:
                    stay.append((uid, v["claim"], v["verdict"], f"{CLAIM_LIFTS[ck][1].name}: {w['note']}"))
            else:
                stay.append((uid, v["claim"], v["verdict"], f"no theorem of the claim per unit, decided by {v.get('lean_check')}"))
    return up, stay


# The supplement of the workshop paper prints the pinned run's levels per claim kind and verdict from this file.
PIN_TEX = ROOT / "papers" / "workshop-exact-checker-supplement" / "assurance_by_kind.tex"


def _tex(s: str) -> str:
    return s.replace("_", r"\_\allowbreak{}")


# The short form of each sub-row in the supplement's table (tex_table), after its level.
TEX_SUB = {"monotone": "monotonicity certificate", "conditional": "CONDITIONAL on an unformalised implication",
           "claim": "the claim itself", "restricted": "known restricted", "unchecked": "domain unchecked",
           "direct": "the negated claim at a witness", "necessary": "a necessary condition fails (implication cited)"}


def _tex_level(lv: str, sub: str | None, why: str) -> str:
    if sub is None:
        return lv
    if sub == "match":
        return lv + (r": domain matched if $\lambda > 0$" if why.startswith(MATCH_LAM + ":") else ": domain matched")
    return f"{lv}: {TEX_SUB.get(sub, sub)}"


def tex_table(path: Path) -> str:
    """The store's verdicts per (claim kind, verdict, level and sub-row), as a longtable for the workshop paper's
    supplement: the rows of table_text's "Counts per claim and verdict", split by `split_rows`."""
    path, store, rows = split_rows(path)
    per_claim = Counter((r[2], r[3], _tex_level(r[4], r[5], r[6])) for r in rows)
    out = [f"% generated by `uv run python tools/sign_cover.py table --store {path.relative_to(ROOT)}` (sign_cover.tex_table);",
           f"% do not edit. {len(store['specs'])} units, {len(rows)} verdicts; tests/test_sign_cover.py regenerates it.",
           r"\begin{longtable}{@{}p{0.31\linewidth}p{0.2\linewidth}p{0.33\linewidth}r@{}}",
           r"\toprule claim kind & verdict & level & verdicts \\ \midrule \endhead",
           r"\bottomrule \endfoot"]
    out += [rf"\code{{{_tex(c)}}} & {_tex(vd)} & {lv} & {n} \\" for (c, vd, lv), n in sorted(per_claim.items())]
    out += [rf"\midrule total & & & {len(rows)} \\", r"\end{longtable}", ""]
    return "\n".join(out)


def _gluing_section(store: dict) -> list:
    """The units whose monotonicity conclusion (H non-decreasing in each argument) is a Lean theorem: the gluing
    file of each unit and its Lean record (GLUE_RESULTS, timed on its own host). It changes no level above."""
    results = json.loads(GLUE_RESULTS.read_text()) if GLUE_RESULTS.exists() else {"theorems": {}}
    st = gluing_status(store, results)
    out = ["", "## Lean-proved monotonicity of H (the gluing step)", "",
           f"Generated from `{GLUE_RESULTS.relative_to(ROOT)}`. The step the levels above leave out, from the per-cell "
           "facts to H non-decreasing, is a Lean theorem here: the generic lemmas `SignCover.monotoneOn_of_local_deriv` "
           "(a function continuous on [a, b] that equals, to the right of every point, a differentiable function with "
           "derivative >= 0 is monotone on [a, b]) and `SignCover.SplitTree.right_cell` (a split tree whose nodes are "
           "polynomials along a line has, at every t, one cell containing all of [t, t + eps)), joined in "
           "`SignCover.monotoneOn_of_cells`, applied to each unit's split tree restricted to the axis of each stencil "
           "argument, with each leaf's facts from the leaf theorems the whole-domain theorem cites. For fixed lam the "
           "CFL region is a box, so a segment of an axis inside it is any part of that axis's slice of it. Where that "
           "box is C x C x C for one per-value condition C (the CFL atoms of one stencil value), "
           "`SignCover.monotoneOn3_of_axes` (C order-convex and H monotone on every axis segment inside the box give "
           "H a b c <= H a' b c <= H a' b' c <= H a' b' c') turns the three axes into `<tag>_monotone3`: H monotone in "
           "the componentwise order on the box, `MonotoneOn3` of PhysVerify.Scheme. An independent review found the "
           "`<tag>_monotone3` statements to match their specs, reading the CFL bound as one on a positive time step "
           "(they assume lam > 0, so none covers lam = 0): "
           "`benchmark/sign_cover/referee/monotone3-superbee-statements-review.json`. The levels and counts above are "
           "not changed by this section.", "",
           "| unit | theorem | Lean | wall s |", "|---|---|---|---:|"]
    for uid, w in sorted(st.items()):
        out.append(f"| {uid} | {w['name'] or '-'} | {w['status']} | {'' if w['seconds'] is None else w['seconds']} |")
    host = results.get("host")
    if host:
        out += ["", f"Wall time: `lake env lean` on one file per unit (the generic lemmas, the leaf and whole-domain "
                f"theorems again, and the gluing theorems), import included, on {host.get('name', '?')} "
                f"({host.get('cpus', '?')} CPUs), not the host of the table above."]
    done = [(uid, w) for uid, w in sorted(st.items()) if w["status"] == "accepted"]
    if done:
        out += ["", "Statements of the accepted theorems (`#print axioms`: propext, Classical.choice, Quot.sound only):"]
        for uid, w in done:
            out += ["", f"{uid}:", "", "```lean"]
            out += [f"theorem {n} : {s}" for n, s in w["conclusions"]]
            out += ["```"]
    return out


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
    elif cmd == "emit-gluing":
        emit_gluing(Path(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else None)
    elif cmd == "ingest-gluing":
        ingest_gluing(Path(sys.argv[2]))
    elif cmd == "emit-harten":
        emit_harten(Path(sys.argv[2]))
    elif cmd == "ingest-harten":
        ingest_harten(Path(sys.argv[2]))
    elif cmd == "emit-depth":
        emit_depth(Path(sys.argv[2]))
    elif cmd == "ingest-depth":
        ingest_depth(Path(sys.argv[2]))
    elif cmd == "table":
        st = Path(sys.argv[sys.argv.index("--store") + 1]) if "--store" in sys.argv else None
        sys.exit(table("--check" in sys.argv, (ROOT / st) if st and not st.is_absolute() else st))
    else:
        print(__doc__)
        sys.exit(2)
