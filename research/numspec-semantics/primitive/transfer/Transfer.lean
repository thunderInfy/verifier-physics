/-! From one Burgers flux at all ratios to primitive bounds at each fixed ratio. -/

namespace NumSpec.Primitive.Transfer

variable {F : ℝ → ℝ → ℝ} {lam r : ℝ} {P : ℤ → ℝ}

theorem consistent (hf : Rigidity.Consistent F) : Consistent F := hf

theorem monoAt (h : Rigidity.UnderCFL F 1) (hl : 0 < lam) : MonoAt F lam := h lam hl

section FixedFlux

variable (hf : Rigidity.Consistent F) (h : Rigidity.UnderCFL F 1) (hl : 0 < lam)
include hf h hl

private theorem box_bounds {p q : ℝ} (hp : lam * |p| ≤ 1) (hq : lam * |q| ≤ 1) :
    let M := max (max p 0) (max (-q) 0)
    0 ≤ F p q ∧ F p q ≤ M ^ 2 ∧ lam * M ≤ 1 ∧ lam * M ^ 2 ≤ M := by
  let X := max p 0
  let Y := max (-q) 0
  let M := max X Y
  have hx : 0 ≤ X := le_max_right _ _
  have hy : 0 ≤ Y := le_max_right _ _
  have hm : 0 ≤ M := hx.trans (le_max_left _ _)
  have hb : M ≤ 1 / lam := max_le
    ((max_le (le_abs_self p) (abs_nonneg p)).trans ((le_div_iff₀' hl).mpr hp))
    ((max_le (neg_le_abs q) (abs_nonneg q)).trans ((le_div_iff₀' hl).mpr hq))
  have hc := (le_div_iff₀' hl).mp hb
  obtain ⟨lo, hi⟩ := Shock.bounds hf h p q
  refine ⟨(div_nonneg (sq_nonneg M) zero_le_two).trans lo, hi.trans ?_, hc, ?_⟩
  · have x := (sq_le_sq₀ hx hm).mpr (le_max_left X Y)
    have y := (sq_le_sq₀ hy hm).mpr (le_max_right X Y)
    change (X ^ 2 + Y ^ 2) / 2 ≤ M ^ 2
    linarith only [x, y]
  · rw [sq, ← mul_assoc]
    exact (mul_le_mul_of_nonneg_right hc hm).trans_eq (one_mul _)

theorem cost : Cost F lam := by
  intro p q hp hq
  obtain ⟨lo, hi, _, cap⟩ := box_bounds hf h hl hp hq
  rw [max_assoc p 0, max_eq_right (le_max_right (-q) 0), ← max_assoc] at cap
  rw [max_assoc p 0, max_eq_right (le_max_right (-q) 0), ← max_assoc] at hi
  exact ⟨mul_nonneg hl.le lo, (mul_le_mul_of_nonneg_left hi hl.le).trans cap⟩

/-- Condition (2.13a) of Ignat, Pozo and Zuazua. -/
theorem flux_zero {u v : ℝ} (hu : -(1 / lam) ≤ u) (hu' : u ≤ 0)
    (hv : 0 ≤ v) (hv' : v ≤ 1 / lam) : F u v = 0 := by
  have bu := (le_div_iff₀' hl).mp (abs_le.mpr ⟨hu, hu'.trans (hv.trans hv')⟩)
  have bv := (le_div_iff₀' hl).mp (abs_le.mpr ⟨(hu.trans hu').trans hv, hv'⟩)
  obtain ⟨lo, hi⟩ := cost hf h hl u v bu bv
  rw [max_eq_right (max_le hu' (neg_nonpos.mpr hv))] at hi
  exact (mul_eq_zero.mp (le_antisymm hi lo)).resolve_left hl.ne'

/-- Condition (2.13b) on the shock diagonal, including the CFL endpoint. -/
theorem shock_nonneg {ξ : ℝ} (hx : 0 ≤ ξ) (hx' : ξ ≤ 1 / lam) :
    0 ≤ ξ - lam * F ξ (-ξ) := by
  have b : lam * |ξ| ≤ 1 := by rw [abs_of_nonneg hx]; exact (le_div_iff₀' hl).mp hx'
  have hi := (cost hf h hl ξ (-ξ) b (by rwa [abs_neg])).2
  rwa [neg_neg, max_self, max_eq_left hx, ← sub_nonneg] at hi

variable (hp : Admissible lam P)
include hp

theorem lower_iterate (n : ℕ) (r : ℝ) :
    (∀ j, r ≤ (T F lam)^[n] P j) ↔ ∀ j, r ≤ P j :=
  Primitive.lower_iterate hl (consistent hf) (monoAt h hl) (cost hf h hl) hp n r

theorem upper_iterate (n : ℕ) (C r : ℝ) :
    (∀ j : ℤ, C - (T F lam)^[n] P (j - 1) ≤ r) ↔ ∀ j : ℤ, C - P (j - 1) ≤ r :=
  Primitive.upper_iterate hl (consistent hf) (monoAt h hl) (cost hf h hl) hp n C r

theorem minimum_fixed (i : ℤ) (hi : ∀ j, P i ≤ P j) (n : ℕ) :
    (T F lam)^[n] P i = P i :=
  Primitive.minimum_fixed hl (consistent hf) (monoAt h hl) (cost hf h hl) hp i hi n

end FixedFlux

end NumSpec.Primitive.Transfer
