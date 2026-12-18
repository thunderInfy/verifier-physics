namespace NumSpec.Pick

open Sectors (coefficients)
open Center (candidate)

/-- Every signed triangle on both interfaces resolves with nonnegative slopes. -/
def Good (f : Flux) : Prop :=
  ∀ rev i j first : Bool, ∃ u v : ℚ,
    coefficients f rev i j first = some (u, v) ∧ 0 ≤ u ∧ 0 ≤ v

structure Vertex where
  j : Bool
  first : Bool
  diag : Bool
  slope : ℚ
  deriving Repr, DecidableEq

/-- Both interfaces use the same center sign and magnitude. -/
structure Selection where
  i : Bool
  e : Bool
  forward : Vertex
  reverse : Vertex
  deriving Repr, DecidableEq

def Selection.vertex (s : Selection) (rev : Bool) : Vertex :=
  if rev then s.reverse else s.forward

def Selection.M (s : Selection) : ℚ := s.forward.slope + s.reverse.slope

private def winner {α : Type} (score : α → ℚ) (a b : α) : α :=
  if score b ≤ score a then a else b

private theorem winner_score {α : Type} (score : α → ℚ) (a b : α) :
    score (winner score a b) = max (score a) (score b) := by
  unfold winner
  split
  · exact (max_eq_left ‹_›).symm
  · exact (max_eq_right (le_of_not_ge ‹_›)).symm

private theorem winner_preserves {α : Type} {P : α → Prop} (score : α → ℚ) {a b : α}
    (ha : P a) (hb : P b) : P (winner score a b) := by
  unfold winner
  split <;> assumption

/-- The fallback makes selection total. Under Good it is never used. -/
private def pair (f : Flux) (rev i j first : Bool) : Rays.Line :=
  (coefficients f rev i j first).getD (0, 0)

private def atSign (f : Flux) (rev i e j : Bool) : Vertex :=
  let b := pair f rev i j false
  if e then
    let a := pair f rev i j true
    winner Vertex.slope ⟨j, false, true, b.2⟩
      (winner Vertex.slope ⟨j, true, false, a.1⟩ ⟨j, true, true, a.2⟩)
  else ⟨j, false, false, b.1⟩

def best (f : Flux) (rev i e : Bool) : Vertex :=
  winner Vertex.slope (atSign f rev i e false) (atSign f rev i e true)

def atCenter (f : Flux) (i e : Bool) : Selection :=
  ⟨i, e, best f false i e, best f true i e⟩

/-- Compare sums only after fixing a common center. Ties favor the first argument. -/
def select (f : Flux) : Selection :=
  winner Selection.M
    (winner Selection.M (atCenter f false false) (atCenter f false true))
    (winner Selection.M (atCenter f true false) (atCenter f true true))

variable {f : Flux}

private theorem resolved (h : Good f) (rev i j first : Bool) :
    coefficients f rev i j first = some (pair f rev i j first) ∧
    0 ≤ (pair f rev i j first).1 ∧ 0 ≤ (pair f rev i j first).2 := by
  obtain ⟨u, v, hc, hu, hv⟩ := h rev i j first
  simp [pair, hc, hu, hv]

/-- Vertex evidence in terms of the original sector evaluator. -/
structure Valid (f : Flux) (rev i e : Bool) (w : Vertex) : Prop where
  endpoint : (w.first || w.diag) = e
  resolved : ∃ u v : ℚ, coefficients f rev i w.j w.first = some (u, v) ∧
    0 ≤ u ∧ 0 ≤ v ∧ w.slope = if w.diag then v else u

private theorem atSign_valid (h : Good f) (rev i e j : Bool) :
    Valid f rev i e (atSign f rev i e j) := by
  have leaf (first diag : Bool) :
      Valid f rev i (first || diag)
        ⟨j, first, diag, if diag then (pair f rev i j first).2 else (pair f rev i j first).1⟩ := by
    obtain ⟨hc, hu, hv⟩ := resolved h rev i j first
    exact ⟨rfl, _, _, hc, hu, hv, rfl⟩
  cases e
  · exact leaf false false
  · exact winner_preserves Vertex.slope (leaf false true)
      (winner_preserves Vertex.slope (leaf true false) (leaf true true))

theorem best_valid (h : Good f) (rev i e : Bool) :
    Valid f rev i e (best f rev i e) :=
  winner_preserves Vertex.slope (atSign_valid h rev i e false) (atSign_valid h rev i e true)

/-- At `j = false`, the second-dominant triangle already supplies a nonnegative
    value for each column, so the initial zero can be dropped. -/
theorem best_slope (h : Good f) (rev i e : Bool) :
    (best f rev i e).slope = candidate f rev i e := by
  have hc (j first : Bool) := (resolved h rev i j first).1
  obtain ⟨hu, hv⟩ := (resolved h rev i false false).2
  cases e <;>
    simp only [best, atSign, winner_score, candidate, Center.endpoints,
      List.foldl_cons, List.foldl_nil, hc, Bool.false_eq_true, if_false, if_true,
      max_eq_right hu, max_eq_right hv]
  simp only [max_assoc]

private theorem atSign_le (h : Good f) (rev i e j : Bool) :
    (atSign f rev i e j).slope ≤ candidate f rev i e := by
  rw [← best_slope h, best, winner_score Vertex.slope]
  cases j
  · exact le_max_left _ _
  · exact le_max_right _ _

/-- The axis uses column `first` and the diagonal always uses column one. -/
theorem coefficient_bounds (h : Good f) (rev i j first : Bool) {u v : ℚ}
    (hc : coefficients f rev i j first = some (u, v)) :
    0 ≤ u ∧ u ≤ candidate f rev i first ∧ 0 ≤ v ∧ v ≤ candidate f rev i true := by
  obtain ⟨hp, hu, hv⟩ := resolved h rev i j first
  have eq := Option.some.inj (hp.symm.trans hc)
  rw [eq] at hu hv
  refine ⟨hu, ?_, hv, ?_⟩
  · apply le_trans _ (atSign_le h rev i first j)
    cases first <;> simp [atSign, winner_score, eq]
  · apply le_trans _ (atSign_le h rev i true j)
    cases first <;> simp [atSign, winner_score, eq]

theorem check (h : Good f) (rev : Bool) :
    Center.check f rev (candidate f rev) = true := by
  simp only [Center.check, Bool.and_eq_true, decide_eq_true_eq]
  constructor
  · intro i e
    obtain ⟨u, v, hc, hu, _⟩ := h rev i false e
    exact hu.trans (coefficient_bounds h rev i false e hc).2.1
  · intro i j first
    obtain ⟨u, v, hc, _⟩ := h rev i j first
    rw [hc]
    exact decide_eq_true (coefficient_bounds h rev i j first hc)

theorem select_vertex (f : Flux) (rev : Bool) :
    (select f).vertex rev = best f rev (select f).i (select f).e := by
  let P := fun s : Selection => s.vertex rev = best f rev s.i s.e
  have atEach (i e : Bool) : P (atCenter f i e) := by
    cases rev <;> rfl
  change P (select f)
  unfold select
  exact winner_preserves (P := P) Selection.M
    (winner_preserves Selection.M (atEach false false) (atEach false true))
    (winner_preserves Selection.M (atEach true false) (atEach true true))

theorem select_valid (h : Good f) (rev : Bool) :
    Valid f rev (select f).i (select f).e ((select f).vertex rev) := by
  rw [select_vertex]
  exact best_valid h rev _ _

theorem select_slope (h : Good f) (rev : Bool) :
    ((select f).vertex rev).slope = candidate f rev (select f).i (select f).e := by
  rw [select_vertex, best_slope h]

theorem dominates (h : Good f) (i e : Bool) :
    candidate f false i e + candidate f true i e ≤ (select f).M := by
  have score (a b : Bool) : (atCenter f a b).M =
      candidate f false a b + candidate f true a b := by
    simp only [atCenter, Selection.M, best_slope h]
  simp only [select, winner_score, score]
  cases i <;> cases e <;> simp

theorem lower (h : Good f) (pos : 0 < (select f).M) :
    Center.lower f (1 / (select f).M) = true := by
  have hr := one_div_pos.mpr pos
  simp only [Center.lower, if_neg hr.ne', Bool.and_eq_true, decide_eq_true_eq]
  refine ⟨⟨⟨hr, check h false⟩, check h true⟩, ?_⟩
  intro i e
  rw [← mul_div_assoc, mul_one, div_le_iff₀ pos, one_mul]
  exact dominates h i e

#print axioms best_valid
#print axioms best_slope
#print axioms coefficient_bounds
#print axioms check
#print axioms select_vertex
#print axioms select_valid
#print axioms select_slope
#print axioms dominates
#print axioms lower

end NumSpec.Pick
