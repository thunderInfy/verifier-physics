namespace NumSpec.Adaptive

/-- Burgers consistency and positive homogeneity of degree two. -/
def Admissible (f : Flux) : Prop :=
  (∀ x : ℝ, eval x x f = x^2/2) ∧
  (∀ t p q : ℝ, 0 ≤ t → eval (t*p) (t*q) f = t^2 * eval p q f)

theorem local_admissible : Admissible Paper.localFlux := by
  constructor
  · intro x
    norm_num [Paper.localFlux, Paper.rusanov, eval]
    ring
  · intro t p q ht
    simp only [Paper.localFlux, Paper.rusanov, eval, abs_mul, abs_of_nonneg ht,
      ← mul_max_of_nonneg _ _ ht]
    ring

/-- The two sides of the tent sum to e*p, so their minimum is at most e*p/2. -/
theorem perturbation_bound {e : ℚ} (he : 0 < (e : ℝ)) (p q : ℝ) :
    |eval p q (Invisible.flux e) - eval p q Paper.localFlux| ≤ e*p^2/4 := by
  rw [Invisible.perturbation, add_sub_cancel_left,
    abs_of_nonneg (div_nonneg (sq_nonneg _) he.le)]
  let m := min q (e*p - q)
  rcases le_total m 0 with hm | hm
  · rw [max_eq_left hm, zero_pow (by decide : 2 ≠ 0), zero_div]
    exact div_nonneg (mul_nonneg he.le (sq_nonneg p)) (by norm_num)
  have half : m ≤ e*p/2 := by
    unfold m
    linarith only [min_le_left q (e*p - q), min_le_right q (e*p - q)]
  rw [max_eq_right hm, div_le_iff₀ he]
  calc
    m^2 ≤ (e*p/2)^2 := pow_le_pow_left₀ hm half 2
    _ = e*p^2/4 * e := by ring

/-- The bound holds on the entire strip, independently of the right state. -/
theorem unit_box_bound {e : ℚ} (he : 0 < (e : ℝ)) {p : ℝ} (hp : |p| ≤ 1) (q : ℝ) :
    |eval p q (Invisible.flux e) - eval p q Paper.localFlux| ≤ (e : ℝ)/4 := by
  have hp2 : p^2 ≤ 1 := by
    simpa only [sq_abs, one_pow] using pow_le_pow_left₀ (abs_nonneg p) hp 2
  exact (perturbation_bound he p q).trans
    (div_le_div_of_nonneg_right (mul_le_of_le_one_right he.le hp2) (by norm_num))

def CloseOnUnitBox (g f : Flux) (ε : ℝ) : Prop :=
  ∀ p q : ℝ, |p| ≤ 1 → |q| ≤ 1 → |eval p q g - eval p q f| < ε

/-- An extra constraint at (1, ε) bounds the cut without changing the given samples. -/
theorem close_sample (S : List (ℝ × ℝ)) {ε : ℝ} (hε : 0 < ε) :
    ∃ g : Flux, Admissible g ∧ Join.Sharp g 0 ∧ CloseOnUnitBox g Paper.localFlux ε ∧
      ∀ z ∈ S, eval z.1 z.2 g = eval z.1 z.2 Paper.localFlux := by
  obtain ⟨e, he, hb, cut⟩ := Invisible.small_cut ((1, ε) :: S)
  have small : (e : ℝ) ≤ ε := by
    simpa only [mul_one] using cut (1, ε) List.mem_cons_self zero_lt_one hε
  refine ⟨Invisible.flux e, ⟨Invisible.consistent hb, Invisible.homogeneous e⟩,
    Invisible.sharp_zero he hb, ?_, ?_⟩
  · intro p q hp _
    exact (unit_box_bound he hp q).trans_lt (by linarith only [small, hε])
  · intro z hz
    apply Invisible.outside
    rcases le_or_gt z.2 0 with hq | hq
    · exact Or.inl hq
    right
    rcases le_or_gt z.1 0 with hp | hp
    · exact (mul_nonpos_of_nonneg_of_nonpos he.le hp).trans hq.le
    · exact cut z (List.mem_cons_of_mem _ hz) hp hq

#print axioms local_admissible
#print axioms perturbation_bound
#print axioms unit_box_bound
#print axioms close_sample

end NumSpec.Adaptive
