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

theorem d1_depth_pos : ∀ a b c x y z : ℝ, 0 ≤ a → 0 ≤ b → 0 ≤ c → 0 < x → 0 < y → 0 < z → 0 < a + b + c → 0 < a * x + b * y + c * z := by
  intro a b c x y z ha hb hc hx hy hz h
  rcases lt_or_eq_of_le ha with ha' | ha'
  · linarith [mul_pos ha' hx, mul_nonneg hb hy.le, mul_nonneg hc hz.le]
  · rcases lt_or_eq_of_le hb with hb' | hb'
    · linarith [mul_nonneg ha hx.le, mul_pos hb' hy, mul_nonneg hc hz.le]
    · have hc' : 0 < c := by linarith
      linarith [mul_nonneg ha hx.le, mul_nonneg hb hy.le, mul_pos hc' hz]

#print axioms d1_depth_pos

theorem d1_depth_leaf0 : ∀ lam g hm1 h0 hp1 um1 u0 up1 : ℝ, 0 < lam → 0 < g → 0 < hm1 → 0 < h0 → 0 < hp1 → lam * (|um1| + Real.sqrt (g * hm1)) ≤ ((9 : ℝ) / 10) → lam * (|u0| + Real.sqrt (g * h0)) ≤ ((9 : ℝ) / 10) → lam * (|up1| + Real.sqrt (g * hp1)) ≤ ((9 : ℝ) / 10) → ((h0 - (lam * (((((h0 * u0) + (hp1 * up1)) / (2 : ℝ)) - ((hp1 - h0) / ((2 : ℝ) * lam))) - ((((hm1 * um1) + (h0 * u0)) / (2 : ℝ)) - ((h0 - hm1) / ((2 : ℝ) * lam)))))) = ((((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2)) : ℝ) * hm1 + ((0) : ℝ) * h0 + ((((-1 : ℝ) / 2) * lam * up1 + ((1 : ℝ) / 2)) : ℝ) * hp1 ∧ 0 ≤ ((((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2)) : ℝ) ∧ 0 ≤ ((0) : ℝ) ∧ 0 ≤ ((((-1 : ℝ) / 2) * lam * up1 + ((1 : ℝ) / 2)) : ℝ) ∧ 0 < ((((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2)) : ℝ) + ((0) : ℝ) + ((((-1 : ℝ) / 2) * lam * up1 + ((1 : ℝ) / 2)) : ℝ)) := by
  intro lam g hm1 h0 hp1 um1 u0 up1 hlam hg hhm1 hh0 hhp1 hcm1 hc0 hcp1
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have hnm1 : hm1 ≠ 0 := ne_of_gt hhm1
  have hsm1 : 0 < Real.sqrt (g * hm1) := Real.sqrt_pos.mpr (mul_pos hg hhm1)
  have hzm1 : 0 < lam * Real.sqrt (g * hm1) := mul_pos hlam hsm1
  have hpm1 : lam * um1 ≤ lam * |um1| := mul_le_mul_of_nonneg_left (le_abs_self um1) hlam.le
  have hqm1 : lam * (-um1) ≤ lam * |um1| := mul_le_mul_of_nonneg_left (neg_le_abs um1) hlam.le
  have hn0 : h0 ≠ 0 := ne_of_gt hh0
  have hs0 : 0 < Real.sqrt (g * h0) := Real.sqrt_pos.mpr (mul_pos hg hh0)
  have hz0 : 0 < lam * Real.sqrt (g * h0) := mul_pos hlam hs0
  have hp0 : lam * u0 ≤ lam * |u0| := mul_le_mul_of_nonneg_left (le_abs_self u0) hlam.le
  have hq0 : lam * (-u0) ≤ lam * |u0| := mul_le_mul_of_nonneg_left (neg_le_abs u0) hlam.le
  have hnp1 : hp1 ≠ 0 := ne_of_gt hhp1
  have hsp1 : 0 < Real.sqrt (g * hp1) := Real.sqrt_pos.mpr (mul_pos hg hhp1)
  have hzp1 : 0 < lam * Real.sqrt (g * hp1) := mul_pos hlam hsp1
  have hpp1 : lam * up1 ≤ lam * |up1| := mul_le_mul_of_nonneg_left (le_abs_self up1) hlam.le
  have hqp1 : lam * (-up1) ≤ lam * |up1| := mul_le_mul_of_nonneg_left (neg_le_abs up1) hlam.le
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 v_z_0 v_z_m1 v_z_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_m1 + (-1 : ℝ) * v_z_m1 + ((9 : ℝ) / 10)) → 0 ≤ (v_w_m1 + (-1 : ℝ) * v_z_m1 + ((9 : ℝ) / 10)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_z_0 + ((9 : ℝ) / 10)) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_z_0 + ((9 : ℝ) / 10)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (-1 : ℝ) * v_z_p1 + ((9 : ℝ) / 10)) → 0 ≤ (v_w_p1 + (-1 : ℝ) * v_z_p1 + ((9 : ℝ) / 10)) → 0 ≤ (v_z_m1) → 0 ≤ (v_z_0) → 0 ≤ (v_z_p1) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 v_z_0 v_z_m1 v_z_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9
    exact farkas ((1 : ℝ) / 20) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![(v_w_m1 + (-1 : ℝ) * v_z_m1 + ((9 : ℝ) / 10)), (v_z_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h1, h6]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (lam * Real.sqrt (g * h0)) (lam * Real.sqrt (g * hm1)) (lam * Real.sqrt (g * hp1)) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1])
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 v_z_0 v_z_m1 v_z_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_m1 + (-1 : ℝ) * v_z_m1 + ((9 : ℝ) / 10)) → 0 ≤ (v_w_m1 + (-1 : ℝ) * v_z_m1 + ((9 : ℝ) / 10)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_z_0 + ((9 : ℝ) / 10)) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_z_0 + ((9 : ℝ) / 10)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (-1 : ℝ) * v_z_p1 + ((9 : ℝ) / 10)) → 0 ≤ (v_w_p1 + (-1 : ℝ) * v_z_p1 + ((9 : ℝ) / 10)) → 0 ≤ (v_z_m1) → 0 ≤ (v_z_0) → 0 ≤ (v_z_p1) → 0 ≤ (v_lam) → 0 ≤ (0) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 v_z_0 v_z_m1 v_z_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9
    positivity
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (lam * Real.sqrt (g * h0)) (lam * Real.sqrt (g * hm1)) (lam * Real.sqrt (g * hp1)) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1])
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 v_z_0 v_z_m1 v_z_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_m1 + (-1 : ℝ) * v_z_m1 + ((9 : ℝ) / 10)) → 0 ≤ (v_w_m1 + (-1 : ℝ) * v_z_m1 + ((9 : ℝ) / 10)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_z_0 + ((9 : ℝ) / 10)) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_z_0 + ((9 : ℝ) / 10)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (-1 : ℝ) * v_z_p1 + ((9 : ℝ) / 10)) → 0 ≤ (v_w_p1 + (-1 : ℝ) * v_z_p1 + ((9 : ℝ) / 10)) → 0 ≤ (v_z_m1) → 0 ≤ (v_z_0) → 0 ≤ (v_z_p1) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_p1 + ((1 : ℝ) / 2)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 v_z_0 v_z_m1 v_z_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9
    exact farkas ((1 : ℝ) / 20) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_p1 + (-1 : ℝ) * v_z_p1 + ((9 : ℝ) / 10)), (v_z_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h4, h8]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (lam * Real.sqrt (g * h0)) (lam * Real.sqrt (g * hm1)) (lam * Real.sqrt (g * hp1)) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1])
  have f3 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 v_z_0 v_z_m1 v_z_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_m1 + (-1 : ℝ) * v_z_m1 + ((9 : ℝ) / 10)) → 0 ≤ (v_w_m1 + (-1 : ℝ) * v_z_m1 + ((9 : ℝ) / 10)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_z_0 + ((9 : ℝ) / 10)) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_z_0 + ((9 : ℝ) / 10)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (-1 : ℝ) * v_z_p1 + ((9 : ℝ) / 10)) → 0 ≤ (v_w_p1 + (-1 : ℝ) * v_z_p1 + ((9 : ℝ) / 10)) → 0 ≤ (v_z_m1) → 0 ≤ (v_z_0) → 0 ≤ (v_z_p1) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 1024) * v_z_m1 + ((1 : ℝ) / 2)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 v_z_0 v_z_m1 v_z_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9
    exact farkas ((1 : ℝ) / 20) ![((1 : ℝ) / 2), ((511 : ℝ) / 1024)] ![(v_w_m1 + (-1 : ℝ) * v_z_m1 + ((9 : ℝ) / 10)), (v_z_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h1, h6]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g3 := f3 lam (lam * u0) (lam * um1) (lam * up1) (lam * Real.sqrt (g * h0)) (lam * Real.sqrt (g * hm1)) (lam * Real.sqrt (g * hp1)) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1]) (by linarith [hlam, hcm1, hpm1, hqm1, hzm1, hsm1, hc0, hp0, hq0, hz0, hs0, hcp1, hpp1, hqp1, hzp1, hsp1])
  have heq : (h0 - (lam * (((((h0 * u0) + (hp1 * up1)) / (2 : ℝ)) - ((hp1 - h0) / ((2 : ℝ) * lam))) - ((((hm1 * um1) + (h0 * u0)) / (2 : ℝ)) - ((h0 - hm1) / ((2 : ℝ) * lam)))))) = (((1 : ℝ) / 2) * hm1 * lam * um1 + ((1 : ℝ) / 2) * hm1 + ((-1 : ℝ) / 2) * hp1 * lam * up1 + ((1 : ℝ) / 2) * hp1) := by
    first | ring1 | (field_simp; ring1)
  have hdec : (h0 - (lam * (((((h0 * u0) + (hp1 * up1)) / (2 : ℝ)) - ((hp1 - h0) / ((2 : ℝ) * lam))) - ((((hm1 * um1) + (h0 * u0)) / (2 : ℝ)) - ((h0 - hm1) / ((2 : ℝ) * lam)))))) = ((((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2)) : ℝ) * hm1 + ((0) : ℝ) * h0 + ((((-1 : ℝ) / 2) * lam * up1 + ((1 : ℝ) / 2)) : ℝ) * hp1 := by
    rw [heq]
    ring1
  have k0 : 0 ≤ ((((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2)) : ℝ) := by linarith [g0]
  have k1 : 0 ≤ ((0) : ℝ) := by linarith [g1]
  have k2 : 0 ≤ ((((-1 : ℝ) / 2) * lam * up1 + ((1 : ℝ) / 2)) : ℝ) := by linarith [g2]
  have hsum : 0 < ((((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2)) : ℝ) + ((0) : ℝ) + ((((-1 : ℝ) / 2) * lam * up1 + ((1 : ℝ) / 2)) : ℝ) := by linarith [g3, k0, k1, k2, hzm1]
  exact ⟨hdec, k0, k1, k2, hsum⟩

#print axioms d1_depth_leaf0

theorem d1_depth_whole : ∀ lam g hm1 h0 hp1 um1 u0 up1 : ℝ, 0 < lam → 0 < g → 0 < hm1 → 0 < h0 → 0 < hp1 → lam * (|um1| + Real.sqrt (g * hm1)) ≤ ((9 : ℝ) / 10) → lam * (|u0| + Real.sqrt (g * h0)) ≤ ((9 : ℝ) / 10) → lam * (|up1| + Real.sqrt (g * hp1)) ≤ ((9 : ℝ) / 10) → ((h0 - (lam * (((((h0 * u0) + (hp1 * up1)) / (2 : ℝ)) - ((hp1 - h0) / ((2 : ℝ) * lam))) - ((((hm1 * um1) + (h0 * u0)) / (2 : ℝ)) - ((h0 - hm1) / ((2 : ℝ) * lam)))))) = ((((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2)) : ℝ) * hm1 + ((0) : ℝ) * h0 + ((((-1 : ℝ) / 2) * lam * up1 + ((1 : ℝ) / 2)) : ℝ) * hp1 ∧ 0 ≤ ((((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2)) : ℝ) ∧ 0 ≤ ((0) : ℝ) ∧ 0 ≤ ((((-1 : ℝ) / 2) * lam * up1 + ((1 : ℝ) / 2)) : ℝ) ∧ 0 < ((((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2)) : ℝ) + ((0) : ℝ) + ((((-1 : ℝ) / 2) * lam * up1 + ((1 : ℝ) / 2)) : ℝ)) := by
  intro lam g hm1 h0 hp1 um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 hc6
  refine SignCover.whole (V := ℝ × ℝ × ℝ × ℝ × ℝ × ℝ × ℝ × ℝ) (SignCover.SplitTree.leaf 0)
    (fun p : ℝ × ℝ × ℝ × ℝ × ℝ × ℝ × ℝ × ℝ => ((p.2.2.2.1 - (p.1 * (((((p.2.2.2.1 * p.2.2.2.2.2.2.1) + (p.2.2.2.2.1 * p.2.2.2.2.2.2.2)) / (2 : ℝ)) - ((p.2.2.2.2.1 - p.2.2.2.1) / ((2 : ℝ) * p.1))) - ((((p.2.2.1 * p.2.2.2.2.2.1) + (p.2.2.2.1 * p.2.2.2.2.2.2.1)) / (2 : ℝ)) - ((p.2.2.2.1 - p.2.2.1) / ((2 : ℝ) * p.1)))))) = ((((1 : ℝ) / 2) * p.1 * p.2.2.2.2.2.1 + ((1 : ℝ) / 2)) : ℝ) * p.2.2.1 + ((0) : ℝ) * p.2.2.2.1 + ((((-1 : ℝ) / 2) * p.1 * p.2.2.2.2.2.2.2 + ((1 : ℝ) / 2)) : ℝ) * p.2.2.2.2.1 ∧ 0 ≤ ((((1 : ℝ) / 2) * p.1 * p.2.2.2.2.2.1 + ((1 : ℝ) / 2)) : ℝ) ∧ 0 ≤ ((0) : ℝ) ∧ 0 ≤ ((((-1 : ℝ) / 2) * p.1 * p.2.2.2.2.2.2.2 + ((1 : ℝ) / 2)) : ℝ) ∧ 0 < ((((1 : ℝ) / 2) * p.1 * p.2.2.2.2.2.1 + ((1 : ℝ) / 2)) : ℝ) + ((0) : ℝ) + ((((-1 : ℝ) / 2) * p.1 * p.2.2.2.2.2.2.2 + ((1 : ℝ) / 2)) : ℝ)))
    (fun p : ℝ × ℝ × ℝ × ℝ × ℝ × ℝ × ℝ × ℝ => 0 < p.1 ∧ 0 < p.2.1 ∧ 0 < p.2.2.1 ∧ 0 < p.2.2.2.1 ∧ 0 < p.2.2.2.2.1 ∧ p.1 * (|p.2.2.2.2.2.1| + Real.sqrt (p.2.1 * p.2.2.1)) ≤ ((9 : ℝ) / 10) ∧ p.1 * (|p.2.2.2.2.2.2.1| + Real.sqrt (p.2.1 * p.2.2.2.1)) ≤ ((9 : ℝ) / 10) ∧ p.1 * (|p.2.2.2.2.2.2.2| + Real.sqrt (p.2.1 * p.2.2.2.2.1)) ≤ ((9 : ℝ) / 10)) ?_ (lam, g, hm1, h0, hp1, um1, u0, up1) ⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5, hc6⟩
  rintro ⟨lam, g, hm1, h0, hp1, um1, u0, up1⟩ ⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5, hc6⟩
  try dsimp only at *
  exact (d1_depth_leaf0 lam g hm1 h0 hp1 um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 hc6)

#print axioms d1_depth_whole

theorem d1_positive_depth : ∀ lam g hm1 h0 hp1 mm1 m0 mp1 : ℝ, 0 < lam → 0 < g → 0 < hm1 → 0 < h0 → 0 < hp1 → lam * (|mm1 / hm1| + Real.sqrt (g * hm1)) ≤ ((9 : ℝ) / 10) → lam * (|m0 / h0| + Real.sqrt (g * h0)) ≤ ((9 : ℝ) / 10) → lam * (|mp1 / hp1| + Real.sqrt (g * hp1)) ≤ ((9 : ℝ) / 10) → 0 < (h0 - (lam * ((((m0 + mp1) / (2 : ℝ)) - ((hp1 - h0) / ((2 : ℝ) * lam))) - (((mm1 + m0) / (2 : ℝ)) - ((h0 - hm1) / ((2 : ℝ) * lam)))))) := by
  intro lam g hm1 h0 hp1 mm1 m0 mp1 hlam hg hhm1 hh0 hhp1 hcm1 hc0 hcp1
  have h := d1_depth_whole lam g hm1 h0 hp1 (mm1 / hm1) (m0 / h0) (mp1 / hp1) hlam hg hhm1 hh0 hhp1 hcm1 hc0 hcp1
  have hnm1 : hm1 ≠ 0 := ne_of_gt hhm1
  have em1 : hm1 * (mm1 / hm1) = mm1 := by field_simp
  have hn0 : h0 ≠ 0 := ne_of_gt hh0
  have e0 : h0 * (m0 / h0) = m0 := by field_simp
  have hnp1 : hp1 ≠ 0 := ne_of_gt hhp1
  have ep1 : hp1 * (mp1 / hp1) = mp1 := by field_simp
  rw [em1, e0, ep1] at h
  rcases h with h
  · obtain ⟨heq, k0, k1, k2, hs⟩ := h
    rw [heq]
    exact d1_depth_pos _ _ _ _ _ _ k0 k1 k2 hhm1 hh0 hhp1 hs

#print axioms d1_positive_depth



/-!
# Positive depth at every time step: the induction over n

The shallow-water units' accepted theorems `d0/d1/d2_positive_depth` are one time step: h_j^n > 0 and the CFL
condition at j = i-1, i, i+1 give h_i^{n+1} > 0. The claim `positive_depth_under_cfl` (check
`depth_positivity_exact`) is about every step: positive initial data stay positive at every step at which the CFL
condition holds. This file is the induction.

* `step_induction`: the induction itself, on any cell set with left and right neighbour maps.
* `orbit_positive_depth`: for any update map `F` of (h, m) states on the periodic grid `ZMod N`, the one-step property
  of `F` and the CFL condition on the orbit at steps 0, ..., n-1 give h^n > 0 at every cell.
* per unit (generated by `assemble.py` between the markers below): `<tag>_positive_depth_all_n_of_step`, the claim
  over n in the spec's variables for the unit's full (h, m) update, from the unit's one-step theorem as a hypothesis
  `step` whose statement is exactly that of `<tag>_positive_depth`; and `<tag>_positive_depth_any_momentum_of_step`,
  the same for any momentum sequence at all. The files `closed_d<k>.lean` discharge `step` with the accepted one-step
  theorem.

Grid: `ZMod N` for any `N : ℕ`, with neighbours `i - 1` and `i + 1` (for `N ≥ 1` the periodic grid of N cells,
`N = 1` and `N = 2` included; `N = 0` is the integer line). The CFL premise is a hypothesis about the orbit itself,
at every cell of every step before n, as the claim states it; nothing is assumed about step n's own CFL condition.
-/

namespace DepthInduction

/-- The induction over n. Cells `ι` with left and right neighbours `L i`, `R i`; depths `h n i`; `cfl n j`: the CFL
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

/-- **Positive depth for all n, any update map.** States are pairs (h, m) of grids on the periodic grid `ZMod N`;
`F` is any update map; `cfl h_j m_j` is the CFL condition of one cell's state. If `F` has the one-step property
(positive depth and the CFL condition at i - 1, i, i + 1 give positive new depth at i, for every state), then along
the orbit `q (n + 1) = F (q n)` from positive initial depth, h^n > 0 at every cell whenever the CFL condition held
at every cell of steps 0, ..., n - 1. -/
theorem orbit_positive_depth {N : ℕ} (F : (ZMod N → ℝ) × (ZMod N → ℝ) → (ZMod N → ℝ) × (ZMod N → ℝ))
    (cfl : ℝ → ℝ → Prop)
    (step : ∀ (s : (ZMod N → ℝ) × (ZMod N → ℝ)) (i : ZMod N), 0 < s.1 (i - 1) → 0 < s.1 i → 0 < s.1 (i + 1) →
      cfl (s.1 (i - 1)) (s.2 (i - 1)) → cfl (s.1 i) (s.2 i) → cfl (s.1 (i + 1)) (s.2 (i + 1)) → 0 < (F s).1 i)
    (q : ℕ → (ZMod N → ℝ) × (ZMod N → ℝ)) (hq : ∀ n, q (n + 1) = F (q n)) (h0 : ∀ i, 0 < (q 0).1 i) :
    ∀ n, (∀ k < n, ∀ i, cfl ((q k).1 i) ((q k).2 i)) → ∀ i, 0 < (q n).1 i :=
  step_induction (fun i => i - 1) (fun i => i + 1) (fun n i => (q n).1 i) (fun n i => cfl ((q n).1 i) ((q n).2 i))
    (fun n i a b c d e f => by show 0 < (q (n + 1)).1 i; rw [hq n]; exact step (q n) i a b c d e f) h0

/-- **Positive depth for all n, any stencil update with any momentum sequence.** On `ZMod N`, if the depth
update is h^{n+1}_i = D (h^n_{i-1}, h^n_i, h^n_{i+1}, m^n_{i-1}, m^n_i, m^n_{i+1}) and D has the one-step property,
the conclusion of `orbit_positive_depth` holds whatever the momenta m^n are (they enter only through the CFL
premise, which is on the orbit). -/
theorem stencil_positive_depth {N : ℕ} (D : ℝ → ℝ → ℝ → ℝ → ℝ → ℝ → ℝ) (cfl : ℝ → ℝ → Prop)
    (step : ∀ hm1 h0 hp1 mm1 m0 mp1 : ℝ, 0 < hm1 → 0 < h0 → 0 < hp1 →
      cfl hm1 mm1 → cfl h0 m0 → cfl hp1 mp1 → 0 < D hm1 h0 hp1 mm1 m0 mp1)
    (h m : ℕ → ZMod N → ℝ)
    (hh : ∀ n i, h (n + 1) i = D (h n (i - 1)) (h n i) (h n (i + 1)) (m n (i - 1)) (m n i) (m n (i + 1)))
    (h0 : ∀ i, 0 < h 0 i) :
    ∀ n, (∀ k < n, ∀ i, cfl (h k i) (m k i)) → ∀ i, 0 < h n i :=
  step_induction (fun i => i - 1) (fun i => i + 1) h (fun n i => cfl (h n i) (m n i))
    (fun n i a b c d e f => by rw [hh n i]; exact step _ _ _ _ _ _ a b c d e f) h0

-- BEGIN units (generated by assemble.py; do not edit by hand)

/-- `schemes/systems/broken-shallow-water-nonconservative.json`: the claim over n (any momentum sequence), from the one-step theorem `d0_positive_depth`
(the hypothesis `step`, its statement verbatim). -/
theorem d0_positive_depth_any_momentum_of_step
    (step : ∀ lam g hm1 h0 hp1 mm1 m0 mp1 : ℝ, 0 < lam → 0 < g → 0 < hm1 → 0 < h0 → 0 < hp1 → lam * (|mm1 / hm1| + Real.sqrt (g * hm1)) ≤ ((9 : ℝ) / 10) → lam * (|m0 / h0| + Real.sqrt (g * h0)) ≤ ((9 : ℝ) / 10) → lam * (|mp1 / hp1| + Real.sqrt (g * hp1)) ≤ ((9 : ℝ) / 10) → 0 < (((hm1 + hp1) / (2 : ℝ)) - ((lam * (mp1 - mm1)) / (2 : ℝ)))) :
    ∀ (N : ℕ) (lam g : ℝ) (h m : ℕ → ZMod N → ℝ), 0 < lam → 0 < g → (∀ i, 0 < h 0 i) → (∀ n i, h (n + 1) i = (fun hm1 h0 hp1 mm1 m0 mp1 : ℝ => (((hm1 + hp1) / (2 : ℝ)) - ((lam * (mp1 - mm1)) / (2 : ℝ)))) (h n (i - 1)) (h n i) (h n (i + 1)) (m n (i - 1)) (m n i) (m n (i + 1))) → ∀ n, (∀ k < n, ∀ i, lam * (|m k i / h k i| + Real.sqrt (g * h k i)) ≤ ((9 : ℝ) / 10)) → ∀ i, 0 < h n i := by
  intro N lam g h m hlam hg hpos hh
  exact stencil_positive_depth (fun hm1 h0 hp1 mm1 m0 mp1 : ℝ => (((hm1 + hp1) / (2 : ℝ)) - ((lam * (mp1 - mm1)) / (2 : ℝ)))) (fun hj mj : ℝ => lam * (|mj / hj| + Real.sqrt (g * hj)) ≤ ((9 : ℝ) / 10))
    (fun hm1 h0 hp1 mm1 m0 mp1 a b c d e f => step lam g hm1 h0 hp1 mm1 m0 mp1 hlam hg a b c d e f) h m hh hpos

/-- `schemes/systems/broken-shallow-water-nonconservative.json`: the claim over n for the unit's full (h, m) update, through `orbit_positive_depth`, from the
one-step theorem `d0_positive_depth` (the hypothesis `step`, its statement verbatim). -/
theorem d0_positive_depth_all_n_of_step
    (step : ∀ lam g hm1 h0 hp1 mm1 m0 mp1 : ℝ, 0 < lam → 0 < g → 0 < hm1 → 0 < h0 → 0 < hp1 → lam * (|mm1 / hm1| + Real.sqrt (g * hm1)) ≤ ((9 : ℝ) / 10) → lam * (|m0 / h0| + Real.sqrt (g * h0)) ≤ ((9 : ℝ) / 10) → lam * (|mp1 / hp1| + Real.sqrt (g * hp1)) ≤ ((9 : ℝ) / 10) → 0 < (((hm1 + hp1) / (2 : ℝ)) - ((lam * (mp1 - mm1)) / (2 : ℝ)))) :
    ∀ (N : ℕ) (lam g : ℝ) (h m : ℕ → ZMod N → ℝ), 0 < lam → 0 < g → (∀ i, 0 < h 0 i) → (∀ n i, h (n + 1) i = (fun hm1 h0 hp1 mm1 m0 mp1 : ℝ => (((hm1 + hp1) / (2 : ℝ)) - ((lam * (mp1 - mm1)) / (2 : ℝ)))) (h n (i - 1)) (h n i) (h n (i + 1)) (m n (i - 1)) (m n i) (m n (i + 1))) → (∀ n i, m (n + 1) i = (fun hm1 h0 hp1 mm1 m0 mp1 : ℝ => (((mm1 + mp1) / (2 : ℝ)) - ((lam * (((m0 / h0) * (mp1 - mm1)) + (h0 * (((((mp1 / hp1) ^ (2 : ℕ)) - ((mm1 / hm1) ^ (2 : ℕ))) / (2 : ℝ)) + (g * (hp1 - hm1)))))) / (2 : ℝ)))) (h n (i - 1)) (h n i) (h n (i + 1)) (m n (i - 1)) (m n i) (m n (i + 1))) → ∀ n, (∀ k < n, ∀ i, lam * (|m k i / h k i| + Real.sqrt (g * h k i)) ≤ ((9 : ℝ) / 10)) → ∀ i, 0 < h n i := by
  intro N lam g h m hlam hg hpos hh hm
  let F : (ZMod N → ℝ) × (ZMod N → ℝ) → (ZMod N → ℝ) × (ZMod N → ℝ) := fun s =>
    (fun i => (fun hm1 h0 hp1 mm1 m0 mp1 : ℝ => (((hm1 + hp1) / (2 : ℝ)) - ((lam * (mp1 - mm1)) / (2 : ℝ)))) (s.1 (i - 1)) (s.1 i) (s.1 (i + 1)) (s.2 (i - 1)) (s.2 i) (s.2 (i + 1)),
     fun i => (fun hm1 h0 hp1 mm1 m0 mp1 : ℝ => (((mm1 + mp1) / (2 : ℝ)) - ((lam * (((m0 / h0) * (mp1 - mm1)) + (h0 * (((((mp1 / hp1) ^ (2 : ℕ)) - ((mm1 / hm1) ^ (2 : ℕ))) / (2 : ℝ)) + (g * (hp1 - hm1)))))) / (2 : ℝ)))) (s.1 (i - 1)) (s.1 i) (s.1 (i + 1)) (s.2 (i - 1)) (s.2 i) (s.2 (i + 1)))
  exact orbit_positive_depth F (fun hj mj : ℝ => lam * (|mj / hj| + Real.sqrt (g * hj)) ≤ ((9 : ℝ) / 10))
    (fun s i a b c d e f => step lam g (s.1 (i - 1)) (s.1 i) (s.1 (i + 1)) (s.2 (i - 1)) (s.2 i) (s.2 (i + 1)) hlam hg a b c d e f)
    (fun n => (h n, m n)) (fun n => Prod.ext (funext (hh n)) (funext (hm n))) hpos

/-- `schemes/systems/shallow-water-lax-friedrichs.json`: the claim over n (any momentum sequence), from the one-step theorem `d1_positive_depth`
(the hypothesis `step`, its statement verbatim). -/
theorem d1_positive_depth_any_momentum_of_step
    (step : ∀ lam g hm1 h0 hp1 mm1 m0 mp1 : ℝ, 0 < lam → 0 < g → 0 < hm1 → 0 < h0 → 0 < hp1 → lam * (|mm1 / hm1| + Real.sqrt (g * hm1)) ≤ ((9 : ℝ) / 10) → lam * (|m0 / h0| + Real.sqrt (g * h0)) ≤ ((9 : ℝ) / 10) → lam * (|mp1 / hp1| + Real.sqrt (g * hp1)) ≤ ((9 : ℝ) / 10) → 0 < (h0 - (lam * ((((m0 + mp1) / (2 : ℝ)) - ((hp1 - h0) / ((2 : ℝ) * lam))) - (((mm1 + m0) / (2 : ℝ)) - ((h0 - hm1) / ((2 : ℝ) * lam))))))) :
    ∀ (N : ℕ) (lam g : ℝ) (h m : ℕ → ZMod N → ℝ), 0 < lam → 0 < g → (∀ i, 0 < h 0 i) → (∀ n i, h (n + 1) i = (fun hm1 h0 hp1 mm1 m0 mp1 : ℝ => (h0 - (lam * ((((m0 + mp1) / (2 : ℝ)) - ((hp1 - h0) / ((2 : ℝ) * lam))) - (((mm1 + m0) / (2 : ℝ)) - ((h0 - hm1) / ((2 : ℝ) * lam))))))) (h n (i - 1)) (h n i) (h n (i + 1)) (m n (i - 1)) (m n i) (m n (i + 1))) → ∀ n, (∀ k < n, ∀ i, lam * (|m k i / h k i| + Real.sqrt (g * h k i)) ≤ ((9 : ℝ) / 10)) → ∀ i, 0 < h n i := by
  intro N lam g h m hlam hg hpos hh
  exact stencil_positive_depth (fun hm1 h0 hp1 mm1 m0 mp1 : ℝ => (h0 - (lam * ((((m0 + mp1) / (2 : ℝ)) - ((hp1 - h0) / ((2 : ℝ) * lam))) - (((mm1 + m0) / (2 : ℝ)) - ((h0 - hm1) / ((2 : ℝ) * lam))))))) (fun hj mj : ℝ => lam * (|mj / hj| + Real.sqrt (g * hj)) ≤ ((9 : ℝ) / 10))
    (fun hm1 h0 hp1 mm1 m0 mp1 a b c d e f => step lam g hm1 h0 hp1 mm1 m0 mp1 hlam hg a b c d e f) h m hh hpos

/-- `schemes/systems/shallow-water-lax-friedrichs.json`: the claim over n for the unit's full (h, m) update, through `orbit_positive_depth`, from the
one-step theorem `d1_positive_depth` (the hypothesis `step`, its statement verbatim). -/
theorem d1_positive_depth_all_n_of_step
    (step : ∀ lam g hm1 h0 hp1 mm1 m0 mp1 : ℝ, 0 < lam → 0 < g → 0 < hm1 → 0 < h0 → 0 < hp1 → lam * (|mm1 / hm1| + Real.sqrt (g * hm1)) ≤ ((9 : ℝ) / 10) → lam * (|m0 / h0| + Real.sqrt (g * h0)) ≤ ((9 : ℝ) / 10) → lam * (|mp1 / hp1| + Real.sqrt (g * hp1)) ≤ ((9 : ℝ) / 10) → 0 < (h0 - (lam * ((((m0 + mp1) / (2 : ℝ)) - ((hp1 - h0) / ((2 : ℝ) * lam))) - (((mm1 + m0) / (2 : ℝ)) - ((h0 - hm1) / ((2 : ℝ) * lam))))))) :
    ∀ (N : ℕ) (lam g : ℝ) (h m : ℕ → ZMod N → ℝ), 0 < lam → 0 < g → (∀ i, 0 < h 0 i) → (∀ n i, h (n + 1) i = (fun hm1 h0 hp1 mm1 m0 mp1 : ℝ => (h0 - (lam * ((((m0 + mp1) / (2 : ℝ)) - ((hp1 - h0) / ((2 : ℝ) * lam))) - (((mm1 + m0) / (2 : ℝ)) - ((h0 - hm1) / ((2 : ℝ) * lam))))))) (h n (i - 1)) (h n i) (h n (i + 1)) (m n (i - 1)) (m n i) (m n (i + 1))) → (∀ n i, m (n + 1) i = (fun hm1 h0 hp1 mm1 m0 mp1 : ℝ => (m0 - (lam * ((((((((m0 ^ (2 : ℕ)) / h0) + ((g * (h0 ^ (2 : ℕ))) / (2 : ℝ))) + ((mp1 ^ (2 : ℕ)) / hp1)) + ((g * (hp1 ^ (2 : ℕ))) / (2 : ℝ))) / (2 : ℝ)) - ((mp1 - m0) / ((2 : ℝ) * lam))) - (((((((mm1 ^ (2 : ℕ)) / hm1) + ((g * (hm1 ^ (2 : ℕ))) / (2 : ℝ))) + ((m0 ^ (2 : ℕ)) / h0)) + ((g * (h0 ^ (2 : ℕ))) / (2 : ℝ))) / (2 : ℝ)) - ((m0 - mm1) / ((2 : ℝ) * lam))))))) (h n (i - 1)) (h n i) (h n (i + 1)) (m n (i - 1)) (m n i) (m n (i + 1))) → ∀ n, (∀ k < n, ∀ i, lam * (|m k i / h k i| + Real.sqrt (g * h k i)) ≤ ((9 : ℝ) / 10)) → ∀ i, 0 < h n i := by
  intro N lam g h m hlam hg hpos hh hm
  let F : (ZMod N → ℝ) × (ZMod N → ℝ) → (ZMod N → ℝ) × (ZMod N → ℝ) := fun s =>
    (fun i => (fun hm1 h0 hp1 mm1 m0 mp1 : ℝ => (h0 - (lam * ((((m0 + mp1) / (2 : ℝ)) - ((hp1 - h0) / ((2 : ℝ) * lam))) - (((mm1 + m0) / (2 : ℝ)) - ((h0 - hm1) / ((2 : ℝ) * lam))))))) (s.1 (i - 1)) (s.1 i) (s.1 (i + 1)) (s.2 (i - 1)) (s.2 i) (s.2 (i + 1)),
     fun i => (fun hm1 h0 hp1 mm1 m0 mp1 : ℝ => (m0 - (lam * ((((((((m0 ^ (2 : ℕ)) / h0) + ((g * (h0 ^ (2 : ℕ))) / (2 : ℝ))) + ((mp1 ^ (2 : ℕ)) / hp1)) + ((g * (hp1 ^ (2 : ℕ))) / (2 : ℝ))) / (2 : ℝ)) - ((mp1 - m0) / ((2 : ℝ) * lam))) - (((((((mm1 ^ (2 : ℕ)) / hm1) + ((g * (hm1 ^ (2 : ℕ))) / (2 : ℝ))) + ((m0 ^ (2 : ℕ)) / h0)) + ((g * (h0 ^ (2 : ℕ))) / (2 : ℝ))) / (2 : ℝ)) - ((m0 - mm1) / ((2 : ℝ) * lam))))))) (s.1 (i - 1)) (s.1 i) (s.1 (i + 1)) (s.2 (i - 1)) (s.2 i) (s.2 (i + 1)))
  exact orbit_positive_depth F (fun hj mj : ℝ => lam * (|mj / hj| + Real.sqrt (g * hj)) ≤ ((9 : ℝ) / 10))
    (fun s i a b c d e f => step lam g (s.1 (i - 1)) (s.1 i) (s.1 (i + 1)) (s.2 (i - 1)) (s.2 i) (s.2 (i + 1)) hlam hg a b c d e f)
    (fun n => (h n, m n)) (fun n => Prod.ext (funext (hh n)) (funext (hm n))) hpos

/-- `schemes/systems/shallow-water-rusanov.json`: the claim over n (any momentum sequence), from the one-step theorem `d2_positive_depth`
(the hypothesis `step`, its statement verbatim). -/
theorem d2_positive_depth_any_momentum_of_step
    (step : ∀ lam g hm1 h0 hp1 mm1 m0 mp1 : ℝ, 0 < lam → 0 < g → 0 < hm1 → 0 < h0 → 0 < hp1 → lam * (|mm1 / hm1| + Real.sqrt (g * hm1)) ≤ ((9 : ℝ) / 10) → lam * (|m0 / h0| + Real.sqrt (g * h0)) ≤ ((9 : ℝ) / 10) → lam * (|mp1 / hp1| + Real.sqrt (g * hp1)) ≤ ((9 : ℝ) / 10) → 0 < (h0 - (lam * ((((m0 + mp1) / (2 : ℝ)) - (((((((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0))) + ((Real.sqrt ((mp1 ^ (2 : ℕ)) / (hp1 ^ (2 : ℕ)))) + (Real.sqrt (g * hp1)))) + (Real.sqrt ((((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0))) - ((Real.sqrt ((mp1 ^ (2 : ℕ)) / (hp1 ^ (2 : ℕ)))) + (Real.sqrt (g * hp1)))) ^ (2 : ℕ)))) / (2 : ℝ)) * (hp1 - h0)) / (2 : ℝ))) - (((mm1 + m0) / (2 : ℝ)) - (((((((Real.sqrt ((mm1 ^ (2 : ℕ)) / (hm1 ^ (2 : ℕ)))) + (Real.sqrt (g * hm1))) + ((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0)))) + (Real.sqrt ((((Real.sqrt ((mm1 ^ (2 : ℕ)) / (hm1 ^ (2 : ℕ)))) + (Real.sqrt (g * hm1))) - ((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0)))) ^ (2 : ℕ)))) / (2 : ℝ)) * (h0 - hm1)) / (2 : ℝ))))))) :
    ∀ (N : ℕ) (lam g : ℝ) (h m : ℕ → ZMod N → ℝ), 0 < lam → 0 < g → (∀ i, 0 < h 0 i) → (∀ n i, h (n + 1) i = (fun hm1 h0 hp1 mm1 m0 mp1 : ℝ => (h0 - (lam * ((((m0 + mp1) / (2 : ℝ)) - (((((((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0))) + ((Real.sqrt ((mp1 ^ (2 : ℕ)) / (hp1 ^ (2 : ℕ)))) + (Real.sqrt (g * hp1)))) + (Real.sqrt ((((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0))) - ((Real.sqrt ((mp1 ^ (2 : ℕ)) / (hp1 ^ (2 : ℕ)))) + (Real.sqrt (g * hp1)))) ^ (2 : ℕ)))) / (2 : ℝ)) * (hp1 - h0)) / (2 : ℝ))) - (((mm1 + m0) / (2 : ℝ)) - (((((((Real.sqrt ((mm1 ^ (2 : ℕ)) / (hm1 ^ (2 : ℕ)))) + (Real.sqrt (g * hm1))) + ((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0)))) + (Real.sqrt ((((Real.sqrt ((mm1 ^ (2 : ℕ)) / (hm1 ^ (2 : ℕ)))) + (Real.sqrt (g * hm1))) - ((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0)))) ^ (2 : ℕ)))) / (2 : ℝ)) * (h0 - hm1)) / (2 : ℝ))))))) (h n (i - 1)) (h n i) (h n (i + 1)) (m n (i - 1)) (m n i) (m n (i + 1))) → ∀ n, (∀ k < n, ∀ i, lam * (|m k i / h k i| + Real.sqrt (g * h k i)) ≤ ((9 : ℝ) / 10)) → ∀ i, 0 < h n i := by
  intro N lam g h m hlam hg hpos hh
  exact stencil_positive_depth (fun hm1 h0 hp1 mm1 m0 mp1 : ℝ => (h0 - (lam * ((((m0 + mp1) / (2 : ℝ)) - (((((((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0))) + ((Real.sqrt ((mp1 ^ (2 : ℕ)) / (hp1 ^ (2 : ℕ)))) + (Real.sqrt (g * hp1)))) + (Real.sqrt ((((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0))) - ((Real.sqrt ((mp1 ^ (2 : ℕ)) / (hp1 ^ (2 : ℕ)))) + (Real.sqrt (g * hp1)))) ^ (2 : ℕ)))) / (2 : ℝ)) * (hp1 - h0)) / (2 : ℝ))) - (((mm1 + m0) / (2 : ℝ)) - (((((((Real.sqrt ((mm1 ^ (2 : ℕ)) / (hm1 ^ (2 : ℕ)))) + (Real.sqrt (g * hm1))) + ((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0)))) + (Real.sqrt ((((Real.sqrt ((mm1 ^ (2 : ℕ)) / (hm1 ^ (2 : ℕ)))) + (Real.sqrt (g * hm1))) - ((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0)))) ^ (2 : ℕ)))) / (2 : ℝ)) * (h0 - hm1)) / (2 : ℝ))))))) (fun hj mj : ℝ => lam * (|mj / hj| + Real.sqrt (g * hj)) ≤ ((9 : ℝ) / 10))
    (fun hm1 h0 hp1 mm1 m0 mp1 a b c d e f => step lam g hm1 h0 hp1 mm1 m0 mp1 hlam hg a b c d e f) h m hh hpos

/-- `schemes/systems/shallow-water-rusanov.json`: the claim over n for the unit's full (h, m) update, through `orbit_positive_depth`, from the
one-step theorem `d2_positive_depth` (the hypothesis `step`, its statement verbatim). -/
theorem d2_positive_depth_all_n_of_step
    (step : ∀ lam g hm1 h0 hp1 mm1 m0 mp1 : ℝ, 0 < lam → 0 < g → 0 < hm1 → 0 < h0 → 0 < hp1 → lam * (|mm1 / hm1| + Real.sqrt (g * hm1)) ≤ ((9 : ℝ) / 10) → lam * (|m0 / h0| + Real.sqrt (g * h0)) ≤ ((9 : ℝ) / 10) → lam * (|mp1 / hp1| + Real.sqrt (g * hp1)) ≤ ((9 : ℝ) / 10) → 0 < (h0 - (lam * ((((m0 + mp1) / (2 : ℝ)) - (((((((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0))) + ((Real.sqrt ((mp1 ^ (2 : ℕ)) / (hp1 ^ (2 : ℕ)))) + (Real.sqrt (g * hp1)))) + (Real.sqrt ((((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0))) - ((Real.sqrt ((mp1 ^ (2 : ℕ)) / (hp1 ^ (2 : ℕ)))) + (Real.sqrt (g * hp1)))) ^ (2 : ℕ)))) / (2 : ℝ)) * (hp1 - h0)) / (2 : ℝ))) - (((mm1 + m0) / (2 : ℝ)) - (((((((Real.sqrt ((mm1 ^ (2 : ℕ)) / (hm1 ^ (2 : ℕ)))) + (Real.sqrt (g * hm1))) + ((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0)))) + (Real.sqrt ((((Real.sqrt ((mm1 ^ (2 : ℕ)) / (hm1 ^ (2 : ℕ)))) + (Real.sqrt (g * hm1))) - ((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0)))) ^ (2 : ℕ)))) / (2 : ℝ)) * (h0 - hm1)) / (2 : ℝ))))))) :
    ∀ (N : ℕ) (lam g : ℝ) (h m : ℕ → ZMod N → ℝ), 0 < lam → 0 < g → (∀ i, 0 < h 0 i) → (∀ n i, h (n + 1) i = (fun hm1 h0 hp1 mm1 m0 mp1 : ℝ => (h0 - (lam * ((((m0 + mp1) / (2 : ℝ)) - (((((((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0))) + ((Real.sqrt ((mp1 ^ (2 : ℕ)) / (hp1 ^ (2 : ℕ)))) + (Real.sqrt (g * hp1)))) + (Real.sqrt ((((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0))) - ((Real.sqrt ((mp1 ^ (2 : ℕ)) / (hp1 ^ (2 : ℕ)))) + (Real.sqrt (g * hp1)))) ^ (2 : ℕ)))) / (2 : ℝ)) * (hp1 - h0)) / (2 : ℝ))) - (((mm1 + m0) / (2 : ℝ)) - (((((((Real.sqrt ((mm1 ^ (2 : ℕ)) / (hm1 ^ (2 : ℕ)))) + (Real.sqrt (g * hm1))) + ((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0)))) + (Real.sqrt ((((Real.sqrt ((mm1 ^ (2 : ℕ)) / (hm1 ^ (2 : ℕ)))) + (Real.sqrt (g * hm1))) - ((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0)))) ^ (2 : ℕ)))) / (2 : ℝ)) * (h0 - hm1)) / (2 : ℝ))))))) (h n (i - 1)) (h n i) (h n (i + 1)) (m n (i - 1)) (m n i) (m n (i + 1))) → (∀ n i, m (n + 1) i = (fun hm1 h0 hp1 mm1 m0 mp1 : ℝ => (m0 - (lam * ((((((((m0 ^ (2 : ℕ)) / h0) + ((g * (h0 ^ (2 : ℕ))) / (2 : ℝ))) + ((mp1 ^ (2 : ℕ)) / hp1)) + ((g * (hp1 ^ (2 : ℕ))) / (2 : ℝ))) / (2 : ℝ)) - (((((((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0))) + ((Real.sqrt ((mp1 ^ (2 : ℕ)) / (hp1 ^ (2 : ℕ)))) + (Real.sqrt (g * hp1)))) + (Real.sqrt ((((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0))) - ((Real.sqrt ((mp1 ^ (2 : ℕ)) / (hp1 ^ (2 : ℕ)))) + (Real.sqrt (g * hp1)))) ^ (2 : ℕ)))) / (2 : ℝ)) * (mp1 - m0)) / (2 : ℝ))) - (((((((mm1 ^ (2 : ℕ)) / hm1) + ((g * (hm1 ^ (2 : ℕ))) / (2 : ℝ))) + ((m0 ^ (2 : ℕ)) / h0)) + ((g * (h0 ^ (2 : ℕ))) / (2 : ℝ))) / (2 : ℝ)) - (((((((Real.sqrt ((mm1 ^ (2 : ℕ)) / (hm1 ^ (2 : ℕ)))) + (Real.sqrt (g * hm1))) + ((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0)))) + (Real.sqrt ((((Real.sqrt ((mm1 ^ (2 : ℕ)) / (hm1 ^ (2 : ℕ)))) + (Real.sqrt (g * hm1))) - ((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0)))) ^ (2 : ℕ)))) / (2 : ℝ)) * (m0 - mm1)) / (2 : ℝ))))))) (h n (i - 1)) (h n i) (h n (i + 1)) (m n (i - 1)) (m n i) (m n (i + 1))) → ∀ n, (∀ k < n, ∀ i, lam * (|m k i / h k i| + Real.sqrt (g * h k i)) ≤ ((9 : ℝ) / 10)) → ∀ i, 0 < h n i := by
  intro N lam g h m hlam hg hpos hh hm
  let F : (ZMod N → ℝ) × (ZMod N → ℝ) → (ZMod N → ℝ) × (ZMod N → ℝ) := fun s =>
    (fun i => (fun hm1 h0 hp1 mm1 m0 mp1 : ℝ => (h0 - (lam * ((((m0 + mp1) / (2 : ℝ)) - (((((((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0))) + ((Real.sqrt ((mp1 ^ (2 : ℕ)) / (hp1 ^ (2 : ℕ)))) + (Real.sqrt (g * hp1)))) + (Real.sqrt ((((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0))) - ((Real.sqrt ((mp1 ^ (2 : ℕ)) / (hp1 ^ (2 : ℕ)))) + (Real.sqrt (g * hp1)))) ^ (2 : ℕ)))) / (2 : ℝ)) * (hp1 - h0)) / (2 : ℝ))) - (((mm1 + m0) / (2 : ℝ)) - (((((((Real.sqrt ((mm1 ^ (2 : ℕ)) / (hm1 ^ (2 : ℕ)))) + (Real.sqrt (g * hm1))) + ((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0)))) + (Real.sqrt ((((Real.sqrt ((mm1 ^ (2 : ℕ)) / (hm1 ^ (2 : ℕ)))) + (Real.sqrt (g * hm1))) - ((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0)))) ^ (2 : ℕ)))) / (2 : ℝ)) * (h0 - hm1)) / (2 : ℝ))))))) (s.1 (i - 1)) (s.1 i) (s.1 (i + 1)) (s.2 (i - 1)) (s.2 i) (s.2 (i + 1)),
     fun i => (fun hm1 h0 hp1 mm1 m0 mp1 : ℝ => (m0 - (lam * ((((((((m0 ^ (2 : ℕ)) / h0) + ((g * (h0 ^ (2 : ℕ))) / (2 : ℝ))) + ((mp1 ^ (2 : ℕ)) / hp1)) + ((g * (hp1 ^ (2 : ℕ))) / (2 : ℝ))) / (2 : ℝ)) - (((((((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0))) + ((Real.sqrt ((mp1 ^ (2 : ℕ)) / (hp1 ^ (2 : ℕ)))) + (Real.sqrt (g * hp1)))) + (Real.sqrt ((((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0))) - ((Real.sqrt ((mp1 ^ (2 : ℕ)) / (hp1 ^ (2 : ℕ)))) + (Real.sqrt (g * hp1)))) ^ (2 : ℕ)))) / (2 : ℝ)) * (mp1 - m0)) / (2 : ℝ))) - (((((((mm1 ^ (2 : ℕ)) / hm1) + ((g * (hm1 ^ (2 : ℕ))) / (2 : ℝ))) + ((m0 ^ (2 : ℕ)) / h0)) + ((g * (h0 ^ (2 : ℕ))) / (2 : ℝ))) / (2 : ℝ)) - (((((((Real.sqrt ((mm1 ^ (2 : ℕ)) / (hm1 ^ (2 : ℕ)))) + (Real.sqrt (g * hm1))) + ((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0)))) + (Real.sqrt ((((Real.sqrt ((mm1 ^ (2 : ℕ)) / (hm1 ^ (2 : ℕ)))) + (Real.sqrt (g * hm1))) - ((Real.sqrt ((m0 ^ (2 : ℕ)) / (h0 ^ (2 : ℕ)))) + (Real.sqrt (g * h0)))) ^ (2 : ℕ)))) / (2 : ℝ)) * (m0 - mm1)) / (2 : ℝ))))))) (s.1 (i - 1)) (s.1 i) (s.1 (i + 1)) (s.2 (i - 1)) (s.2 i) (s.2 (i + 1)))
  exact orbit_positive_depth F (fun hj mj : ℝ => lam * (|mj / hj| + Real.sqrt (g * hj)) ≤ ((9 : ℝ) / 10))
    (fun s i a b c d e f => step lam g (s.1 (i - 1)) (s.1 i) (s.1 (i + 1)) (s.2 (i - 1)) (s.2 i) (s.2 (i + 1)) hlam hg a b c d e f)
    (fun n => (h n, m n)) (fun n => Prod.ext (funext (hh n)) (funext (hm n))) hpos

-- END units

end DepthInduction

namespace DepthInduction

/-- `schemes/systems/shallow-water-lax-friedrichs.json`: positive depth at every step n, any momentum sequence. -/
theorem d1_positive_depth_any_momentum :
    ∀ (N : ℕ) (lam g : ℝ) (h m : ℕ → ZMod N → ℝ), 0 < lam → 0 < g → (∀ i, 0 < h 0 i) → (∀ n i, h (n + 1) i = (fun hm1 h0 hp1 mm1 m0 mp1 : ℝ => (h0 - (lam * ((((m0 + mp1) / (2 : ℝ)) - ((hp1 - h0) / ((2 : ℝ) * lam))) - (((mm1 + m0) / (2 : ℝ)) - ((h0 - hm1) / ((2 : ℝ) * lam))))))) (h n (i - 1)) (h n i) (h n (i + 1)) (m n (i - 1)) (m n i) (m n (i + 1))) → ∀ n, (∀ k < n, ∀ i, lam * (|m k i / h k i| + Real.sqrt (g * h k i)) ≤ ((9 : ℝ) / 10)) → ∀ i, 0 < h n i :=
  d1_positive_depth_any_momentum_of_step _root_.d1_positive_depth

/-- `schemes/systems/shallow-water-lax-friedrichs.json`: positive depth at every step n, the unit's full (h, m) update. -/
theorem d1_positive_depth_all_n :
    ∀ (N : ℕ) (lam g : ℝ) (h m : ℕ → ZMod N → ℝ), 0 < lam → 0 < g → (∀ i, 0 < h 0 i) → (∀ n i, h (n + 1) i = (fun hm1 h0 hp1 mm1 m0 mp1 : ℝ => (h0 - (lam * ((((m0 + mp1) / (2 : ℝ)) - ((hp1 - h0) / ((2 : ℝ) * lam))) - (((mm1 + m0) / (2 : ℝ)) - ((h0 - hm1) / ((2 : ℝ) * lam))))))) (h n (i - 1)) (h n i) (h n (i + 1)) (m n (i - 1)) (m n i) (m n (i + 1))) → (∀ n i, m (n + 1) i = (fun hm1 h0 hp1 mm1 m0 mp1 : ℝ => (m0 - (lam * ((((((((m0 ^ (2 : ℕ)) / h0) + ((g * (h0 ^ (2 : ℕ))) / (2 : ℝ))) + ((mp1 ^ (2 : ℕ)) / hp1)) + ((g * (hp1 ^ (2 : ℕ))) / (2 : ℝ))) / (2 : ℝ)) - ((mp1 - m0) / ((2 : ℝ) * lam))) - (((((((mm1 ^ (2 : ℕ)) / hm1) + ((g * (hm1 ^ (2 : ℕ))) / (2 : ℝ))) + ((m0 ^ (2 : ℕ)) / h0)) + ((g * (h0 ^ (2 : ℕ))) / (2 : ℝ))) / (2 : ℝ)) - ((m0 - mm1) / ((2 : ℝ) * lam))))))) (h n (i - 1)) (h n i) (h n (i + 1)) (m n (i - 1)) (m n i) (m n (i + 1))) → ∀ n, (∀ k < n, ∀ i, lam * (|m k i / h k i| + Real.sqrt (g * h k i)) ≤ ((9 : ℝ) / 10)) → ∀ i, 0 < h n i :=
  d1_positive_depth_all_n_of_step _root_.d1_positive_depth

end DepthInduction

#print axioms DepthInduction.d1_positive_depth_any_momentum
#print axioms DepthInduction.d1_positive_depth_all_n
