import PhysVerify.Scheme
open PhysVerify PhysVerify.Scheme

set_option linter.all false
set_option maxHeartbeats 4000000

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

theorem t0_tvd_harten_leaf0 : ∀ lam um2 um1 u0 up1 up2 : ℝ, 0 < lam → 0 ≤ (lam) → 0 ≤ ((-1 : ℝ) * lam + (1 : ℝ)) → 0 ≤ (u0 + (-1 : ℝ) * um1) → (0 ≤ (u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * ((((((1 : ℝ) * u0) + ((1 : ℝ) * up1)) / (2 : ℝ)) - (((1 : ℝ) * (up1 - u0)) / (2 : ℝ))) - (((((1 : ℝ) * um1) + ((1 : ℝ) * u0)) / (2 : ℝ)) - (((1 : ℝ) * (u0 - um1)) / (2 : ℝ)))))) = ((-1 : ℝ) * lam * u0 + lam * um1 + u0) ∧ 0 ≤ (lam * u0 + (-1 : ℝ) * lam * um1) ∧ 0 ≤ ((-1 : ℝ) * lam * u0 + lam * um1 + u0 + (-1 : ℝ) * um1)) := by
  intro lam um2 um1 u0 up1 up2 hlam hc0 hc1 b0
  have f0 : ∀ v_nu v_u0 v_um1 : ℝ, 0 ≤ (v_u0 + (-1 : ℝ) * v_um1) → 0 ≤ (v_nu) → 0 ≤ ((-1 : ℝ) * v_nu + (1 : ℝ)) → 0 ≤ (v_nu * v_u0 + (-1 : ℝ) * v_nu * v_um1) := by
    intro v_nu v_u0 v_um1 h0 h1 h2
    have hA : (0 : ℝ) ≤ v_nu := by linarith [h1]
    have hB : v_nu ≤ (1 : ℝ) := by linarith [h2]
    have hm0 : 0 ≤ (v_nu) := by linarith
    exact farkas 0 ![(v_nu)] ![(v_u0 + (-1 : ℝ) * v_um1)] (by norm_num) (fun j => by fin_cases j; exacts [hm0]) (fun j => by fin_cases j; exacts [h0]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 ((1 : ℝ) * lam) u0 um1 b0 (by linarith [hc0]) (by linarith [hc1])
  have d0 : 0 ≤ (lam * u0 + (-1 : ℝ) * lam * um1) := by first | linarith [g0] | nlinarith [g0]
  have f1 : ∀ v_nu v_u0 v_um1 : ℝ, 0 ≤ (v_u0 + (-1 : ℝ) * v_um1) → 0 ≤ (v_nu) → 0 ≤ ((-1 : ℝ) * v_nu + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_nu * v_u0 + v_nu * v_um1 + v_u0 + (-1 : ℝ) * v_um1) := by
    intro v_nu v_u0 v_um1 h0 h1 h2
    have hA : (0 : ℝ) ≤ v_nu := by linarith [h1]
    have hB : v_nu ≤ (1 : ℝ) := by linarith [h2]
    have hm0 : 0 ≤ ((-1 : ℝ) * v_nu + (1 : ℝ)) := by linarith
    exact farkas 0 ![((-1 : ℝ) * v_nu + (1 : ℝ))] ![(v_u0 + (-1 : ℝ) * v_um1)] (by norm_num) (fun j => by fin_cases j; exacts [hm0]) (fun j => by fin_cases j; exacts [h0]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 ((1 : ℝ) * lam) u0 um1 b0 (by linarith [hc0]) (by linarith [hc1])
  have d1 : 0 ≤ ((-1 : ℝ) * lam * u0 + lam * um1 + u0 + (-1 : ℝ) * um1) := by first | linarith [g1] | nlinarith [g1]
  have heq : (u0 - (lam * ((((((1 : ℝ) * u0) + ((1 : ℝ) * up1)) / (2 : ℝ)) - (((1 : ℝ) * (up1 - u0)) / (2 : ℝ))) - (((((1 : ℝ) * um1) + ((1 : ℝ) * u0)) / (2 : ℝ)) - (((1 : ℝ) * (u0 - um1)) / (2 : ℝ)))))) = ((-1 : ℝ) * lam * u0 + lam * um1 + u0) := by
    first | ring1 | (field_simp; ring1)
  exact ⟨b0, heq, d0, d1⟩

#print axioms t0_tvd_harten_leaf0

theorem t0_tvd_harten_leaf1 : ∀ lam um2 um1 u0 up1 up2 : ℝ, 0 < lam → 0 ≤ (lam) → 0 ≤ ((-1 : ℝ) * lam + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * u0 + um1) → (0 ≤ ((-1 : ℝ) * u0 + um1) ∧ (u0 - (lam * ((((((1 : ℝ) * u0) + ((1 : ℝ) * up1)) / (2 : ℝ)) - (((1 : ℝ) * (up1 - u0)) / (2 : ℝ))) - (((((1 : ℝ) * um1) + ((1 : ℝ) * u0)) / (2 : ℝ)) - (((1 : ℝ) * (u0 - um1)) / (2 : ℝ)))))) = ((-1 : ℝ) * lam * u0 + lam * um1 + u0) ∧ 0 ≤ ((-1 : ℝ) * lam * u0 + lam * um1) ∧ 0 ≤ (lam * u0 + (-1 : ℝ) * lam * um1 + (-1 : ℝ) * u0 + um1)) := by
  intro lam um2 um1 u0 up1 up2 hlam hc0 hc1 b0
  have f0 : ∀ v_nu v_u0 v_um1 : ℝ, 0 ≤ ((-1 : ℝ) * v_u0 + v_um1) → 0 ≤ (v_nu) → 0 ≤ ((-1 : ℝ) * v_nu + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_nu * v_u0 + v_nu * v_um1) := by
    intro v_nu v_u0 v_um1 h0 h1 h2
    have hA : (0 : ℝ) ≤ v_nu := by linarith [h1]
    have hB : v_nu ≤ (1 : ℝ) := by linarith [h2]
    have hm0 : 0 ≤ (v_nu) := by linarith
    exact farkas 0 ![(v_nu)] ![((-1 : ℝ) * v_u0 + v_um1)] (by norm_num) (fun j => by fin_cases j; exacts [hm0]) (fun j => by fin_cases j; exacts [h0]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 ((1 : ℝ) * lam) u0 um1 b0 (by linarith [hc0]) (by linarith [hc1])
  have d0 : 0 ≤ ((-1 : ℝ) * lam * u0 + lam * um1) := by first | linarith [g0] | nlinarith [g0]
  have f1 : ∀ v_nu v_u0 v_um1 : ℝ, 0 ≤ ((-1 : ℝ) * v_u0 + v_um1) → 0 ≤ (v_nu) → 0 ≤ ((-1 : ℝ) * v_nu + (1 : ℝ)) → 0 ≤ (v_nu * v_u0 + (-1 : ℝ) * v_nu * v_um1 + (-1 : ℝ) * v_u0 + v_um1) := by
    intro v_nu v_u0 v_um1 h0 h1 h2
    have hA : (0 : ℝ) ≤ v_nu := by linarith [h1]
    have hB : v_nu ≤ (1 : ℝ) := by linarith [h2]
    have hm0 : 0 ≤ ((-1 : ℝ) * v_nu + (1 : ℝ)) := by linarith
    exact farkas 0 ![((-1 : ℝ) * v_nu + (1 : ℝ))] ![((-1 : ℝ) * v_u0 + v_um1)] (by norm_num) (fun j => by fin_cases j; exacts [hm0]) (fun j => by fin_cases j; exacts [h0]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 ((1 : ℝ) * lam) u0 um1 b0 (by linarith [hc0]) (by linarith [hc1])
  have d1 : 0 ≤ (lam * u0 + (-1 : ℝ) * lam * um1 + (-1 : ℝ) * u0 + um1) := by first | linarith [g1] | nlinarith [g1]
  have heq : (u0 - (lam * ((((((1 : ℝ) * u0) + ((1 : ℝ) * up1)) / (2 : ℝ)) - (((1 : ℝ) * (up1 - u0)) / (2 : ℝ))) - (((((1 : ℝ) * um1) + ((1 : ℝ) * u0)) / (2 : ℝ)) - (((1 : ℝ) * (u0 - um1)) / (2 : ℝ)))))) = ((-1 : ℝ) * lam * u0 + lam * um1 + u0) := by
    first | ring1 | (field_simp; ring1)
  exact ⟨b0, heq, d0, d1⟩

#print axioms t0_tvd_harten_leaf1

theorem t0_tvd_harten_whole : ∀ lam um2 um1 u0 up1 up2 : ℝ, 0 < lam → 0 ≤ (lam) → 0 ≤ ((-1 : ℝ) * lam + (1 : ℝ)) → (0 ≤ (u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * ((((((1 : ℝ) * u0) + ((1 : ℝ) * up1)) / (2 : ℝ)) - (((1 : ℝ) * (up1 - u0)) / (2 : ℝ))) - (((((1 : ℝ) * um1) + ((1 : ℝ) * u0)) / (2 : ℝ)) - (((1 : ℝ) * (u0 - um1)) / (2 : ℝ)))))) = ((-1 : ℝ) * lam * u0 + lam * um1 + u0) ∧ 0 ≤ (lam * u0 + (-1 : ℝ) * lam * um1) ∧ 0 ≤ ((-1 : ℝ) * lam * u0 + lam * um1 + u0 + (-1 : ℝ) * um1)) ∨ (0 ≤ ((-1 : ℝ) * u0 + um1) ∧ (u0 - (lam * ((((((1 : ℝ) * u0) + ((1 : ℝ) * up1)) / (2 : ℝ)) - (((1 : ℝ) * (up1 - u0)) / (2 : ℝ))) - (((((1 : ℝ) * um1) + ((1 : ℝ) * u0)) / (2 : ℝ)) - (((1 : ℝ) * (u0 - um1)) / (2 : ℝ)))))) = ((-1 : ℝ) * lam * u0 + lam * um1 + u0) ∧ 0 ≤ ((-1 : ℝ) * lam * u0 + lam * um1) ∧ 0 ≤ (lam * u0 + (-1 : ℝ) * lam * um1 + (-1 : ℝ) * u0 + um1)) := by
  intro lam um2 um1 u0 up1 up2 hlam hc0 hc1
  refine SignCover.whole (V := ℝ × ℝ × ℝ × ℝ × ℝ × ℝ) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ × ℝ × ℝ => (p.2.2.2.1 + (-1 : ℝ) * p.2.2.1)) (SignCover.SplitTree.leaf 0) (SignCover.SplitTree.leaf 1))
    (fun p : ℝ × ℝ × ℝ × ℝ × ℝ × ℝ => (0 ≤ (p.2.2.2.1 + (-1 : ℝ) * p.2.2.1) ∧ (p.2.2.2.1 - (p.1 * ((((((1 : ℝ) * p.2.2.2.1) + ((1 : ℝ) * p.2.2.2.2.1)) / (2 : ℝ)) - (((1 : ℝ) * (p.2.2.2.2.1 - p.2.2.2.1)) / (2 : ℝ))) - (((((1 : ℝ) * p.2.2.1) + ((1 : ℝ) * p.2.2.2.1)) / (2 : ℝ)) - (((1 : ℝ) * (p.2.2.2.1 - p.2.2.1)) / (2 : ℝ)))))) = ((-1 : ℝ) * p.1 * p.2.2.2.1 + p.1 * p.2.2.1 + p.2.2.2.1) ∧ 0 ≤ (p.1 * p.2.2.2.1 + (-1 : ℝ) * p.1 * p.2.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.1 * p.2.2.2.1 + p.1 * p.2.2.1 + p.2.2.2.1 + (-1 : ℝ) * p.2.2.1)) ∨ (0 ≤ ((-1 : ℝ) * p.2.2.2.1 + p.2.2.1) ∧ (p.2.2.2.1 - (p.1 * ((((((1 : ℝ) * p.2.2.2.1) + ((1 : ℝ) * p.2.2.2.2.1)) / (2 : ℝ)) - (((1 : ℝ) * (p.2.2.2.2.1 - p.2.2.2.1)) / (2 : ℝ))) - (((((1 : ℝ) * p.2.2.1) + ((1 : ℝ) * p.2.2.2.1)) / (2 : ℝ)) - (((1 : ℝ) * (p.2.2.2.1 - p.2.2.1)) / (2 : ℝ)))))) = ((-1 : ℝ) * p.1 * p.2.2.2.1 + p.1 * p.2.2.1 + p.2.2.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.1 * p.2.2.2.1 + p.1 * p.2.2.1) ∧ 0 ≤ (p.1 * p.2.2.2.1 + (-1 : ℝ) * p.1 * p.2.2.1 + (-1 : ℝ) * p.2.2.2.1 + p.2.2.1)))
    (fun p : ℝ × ℝ × ℝ × ℝ × ℝ × ℝ => 0 < p.1 ∧ 0 ≤ (p.1) ∧ 0 ≤ ((-1 : ℝ) * p.1 + (1 : ℝ))) ?_ (lam, um2, um1, u0, up1, up2) ⟨hlam, hc0, hc1⟩
  refine ⟨?_, ?_⟩
  · rintro ⟨lam, um2, um1, u0, up1, up2⟩ ⟨⟨hlam, hc0, hc1⟩, ha0⟩
    try dsimp only at *
    exact Or.inl (t0_tvd_harten_leaf0 lam um2 um1 u0 up1 up2 hlam hc0 hc1 (by linarith [ha0]))
  · rintro ⟨lam, um2, um1, u0, up1, up2⟩ ⟨⟨hlam, hc0, hc1⟩, ha0⟩
    try dsimp only at *
    exact Or.inr ((t0_tvd_harten_leaf1 lam um2 um1 u0 up1 up2 hlam hc0 hc1 (by linarith [ha0])))

#print axioms t0_tvd_harten_whole

theorem t0_local_max_principle : ∀ lam : ℝ, (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * lam) ≤ (1 : ℝ) → PhysVerify.Scheme.LocalMaxPrinciple (fun w : Fin 5 → ℝ => ((w 2) - (lam * ((((((1 : ℝ) * (w 2)) + ((1 : ℝ) * (w 3))) / (2 : ℝ)) - (((1 : ℝ) * ((w 3) - (w 2))) / (2 : ℝ))) - (((((1 : ℝ) * (w 1)) + ((1 : ℝ) * (w 2))) / (2 : ℝ)) - (((1 : ℝ) * ((w 2) - (w 1))) / (2 : ℝ))))))) := by
  intro lam hlo hhi w m M hw
  obtain ⟨hu0, hU0⟩ := hw 2
  rcases eq_or_lt_of_le (show (0 : ℝ) ≤ lam by linarith) with hz | hlam
  · subst hz
    beta_reduce
    simp only [zero_mul, sub_zero]
    constructor <;> linarith
  · have h := t0_tvd_harten_whole lam (w 0) (w 1) (w 2) (w 3) (w 4) hlam (by linarith) (by linarith)
    obtain ⟨hu1, hU1⟩ := hw 1
    beta_reduce
    rcases h with h | h
    · obtain ⟨hs, heq, d0, d1⟩ := h
      constructor <;> linarith
    · obtain ⟨hs, heq, d0, d1⟩ := h
      constructor <;> linarith

#print axioms t0_local_max_principle

