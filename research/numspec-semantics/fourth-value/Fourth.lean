/-! Sharp fourth value for three Burgers observations. See replay.py for the module header. -/

namespace NumSpec.Rigidity.Fourth

open Sharp Joint

noncomputable section

variable {F : ℝ → ℝ → ℝ} {c d a b z θ p q t : ℝ}

/-- The two axis values suffice, even without consistency. -/
theorem lower_bound (hc : 0 < c) (ht : 0 ≤ t) (h : UnderCFL F c) (hv : Values F t a b z) :
    max ((1 + a) * t ^ 2 / 2) ((1 + b) * t ^ 2 / 2) ≤ F t (-t) := by
  have left : F 0 (-t) ≤ F t (-t) := h.left_mono hc (-t) ht
  have right := h.right_anti hc t (neg_nonpos.mpr ht)
  exact max_le (by linarith only [hv.1, right]) (by linarith only [hv.2.1, left])

def U (a p : ℝ) := (1 + a) * P p ^ 2 / 2

def correction (a b p q : ℝ) := min (U a p) (U b (-q))

def T (d a b z θ p q : ℝ) := flux d a b z p q - θ * correction a b p q

private theorem U_nonneg (ha : 0 ≤ a) (p : ℝ) : 0 ≤ U a p :=
  div_nonneg (mul_nonneg (add_nonneg zero_le_one ha) (sq_nonneg _)) (by norm_num)

private theorem U_zero (a : ℝ) (hp : p ≤ 0) : U a p = 0 := by
  simp [U, P, max_eq_right hp]

private theorem unchanged (ha : 0 ≤ a) (hb : 0 ≤ b) (h : p ≤ 0 ∨ 0 ≤ q) :
    T d a b z θ p q = flux d a b z p q := by
  unfold T correction
  rcases h with hp | hq
  · rw [U_zero a hp, min_eq_left (U_nonneg hb _), mul_zero, sub_zero]
  · rw [U_zero b (neg_nonpos.mpr hq), min_eq_right (U_nonneg ha _), mul_zero, sub_zero]

theorem T_consistent (ha : 0 ≤ a) (hb : 0 ≤ b) : Consistent (T d a b z θ) := by
  intro x
  rw [unchanged ha hb (le_total x 0), flux_consistent d a b z x]

theorem T_values (ha : 0 ≤ a) (hb : 0 ≤ b) (ht : 0 ≤ t) : Values (T d a b z θ) t a b z := by
  unfold Values
  rw [unchanged ha hb (.inr le_rfl), unchanged ha hb (.inl le_rfl), unchanged ha hb (.inr ht)]
  exact flux_values d a b z ht

private theorem shock (hp : 0 ≤ p) (hq : q ≤ 0) :
    flux d a b z p q = U a p + U b (-q) := by
  have zero {x : ℝ} (hx : x ≤ 0) (y : ℝ) : G x y = 0 := by
    have h : P (x - P y) = 0 := max_eq_right (sub_nonpos.mpr (hx.trans (P_nonneg y)))
    simp [G, h]
  simp only [flux, Joint.H, zero hq, zero (neg_nonpos.mpr hp)]
  simp only [G, E, U, P,
    max_eq_right hq, max_eq_right (neg_nonpos.mpr hp), sub_zero]
  ring

theorem T_fourth (d a b z θ : ℝ) (ht : 0 ≤ t) :
    T d a b z θ t (-t) =
      (1 + a) * t ^ 2 / 2 + (1 + b) * t ^ 2 / 2 -
        θ * min ((1 + a) * t ^ 2 / 2) ((1 + b) * t ^ 2 / 2) := by
  unfold T correction
  rw [shock ht (neg_nonpos.mpr ht), neg_neg]
  simp only [U, P, max_eq_left ht]

private theorem sum_sub_min (x y : ℝ) : x + y - min x y = max x y := by
  rcases le_total x y with h | h
  · rw [min_eq_left h, max_eq_right h, add_sub_cancel_left]
  · rw [min_eq_right h, max_eq_left h, add_sub_cancel_right]

/-- At full correction take the larger of two evaluations clipped to the axes. -/
theorem T_one (hc : 0 < c) (h : Feasible (1 / c - 1) a b z) (p q : ℝ) :
    let S := flux (1 / c - 1) a b z
    T (1 / c - 1) a b z 1 p q = max (S p (max q 0)) (S (min p 0) q) := by
  dsimp only
  have hs := flux_underCFL hc h
  rcases le_total p 0 with hp | hp
  · rw [unchanged h.1 h.2.1 (.inl hp), min_eq_left hp,
      max_eq_right (hs.right_anti hc p (le_max_left q 0))]
  rcases le_total 0 q with hq | hq
  · have cmp : flux (1 / c - 1) a b z (min p 0) q ≤ flux (1 / c - 1) a b z p q :=
      hs.left_mono hc q (min_le_left _ _)
    rw [unchanged h.1 h.2.1 (.inr hq), max_eq_left hq, max_eq_left cmp]
  unfold T correction
  rw [max_eq_right hq, min_eq_right hp, shock hp hq, shock hp le_rfl, shock le_rfl hq,
    neg_zero, U_zero b le_rfl, U_zero a le_rfl, add_zero, zero_add, one_mul, sum_sub_min]

private theorem outer (hc : 0 < c) (h : Feasible (1 / c - 1) a b z)
    (hθ : 0 ≤ θ) (h1 : θ ≤ 1) {p' q' : ℝ} (hp : p ≤ p') (hq : q' ≤ q) :
    T (1 / c - 1) a b z θ p q ≤ T (1 / c - 1) a b z θ p' q' := by
  let S := flux (1 / c - 1) a b z
  have hs := flux_underCFL hc h
  have mono {x y u v : ℝ} (hx : x ≤ y) (hu : v ≤ u) : S x u ≤ S y v :=
    (hs.right_anti hc x hu).trans (hs.left_mono hc v hx)
  have blend (x y : ℝ) : T (1 / c - 1) a b z θ x y =
      (1 - θ) * S x y + θ * max (S x (max y 0)) (S (min x 0) y) := by
    rw [← T_one hc h x y]
    unfold T S
    ring
  rw [blend, blend]
  exact add_le_add (mul_le_mul_of_nonneg_left (mono hp hq) (sub_nonneg.mpr h1))
    (mul_le_mul_of_nonneg_left (max_le_max (mono hp (max_le_max hq le_rfl))
      (mono (min_le_min hp le_rfl) hq)) hθ)

private theorem correction_mono (ha : 0 ≤ a) (hb : 0 ≤ b) {p' q' : ℝ}
    (hp : p ≤ p') (hq : q' ≤ q) : correction a b p q ≤ correction a b p' q' := by
  have mono {w : ℝ} (hw : 0 ≤ w) : Monotone (U w) := by
    intro x y hxy
    exact div_le_div_of_nonneg_right
      (mul_le_mul_of_nonneg_left (P_sq_mono hxy) (add_nonneg zero_le_one hw)) (by norm_num)
  exact min_le_min (mono ha hp) (mono hb (neg_le_neg hq))

theorem T_underCFL (hc : 0 < c) (h : Feasible (1 / c - 1) a b z)
    (hθ : 0 ≤ θ) (h1 : θ ≤ 1) : UnderCFL (T (1 / c - 1) a b z θ) c := by
  rintro lam hlam ⟨l, x, r⟩ ⟨l', y, r'⟩ ⟨hl, hx, hr⟩ ⟨_, hy, _⟩ ⟨hll, hxy, hrr⟩
  let f := T (1 / c - 1) a b z θ
  -- First move only the center. The subtracted correction reduces the flux increment.
  have center := flux_underCFL hc h lam hlam (l, x, r) (l, y, r)
    ⟨hl, hx, hr⟩ ⟨hl, hy, hr⟩ ⟨le_rfl, hxy, le_rfl⟩
  have step : update f lam (l, x, r) ≤ update f lam (l, y, r) := by
    have cmp := sub_le_sub (correction_mono h.1 h.2.1 hxy (le_refl r))
      (correction_mono h.1 h.2.1 (le_refl l) hxy)
    simp only [update, f, T] at center ⊢
    linarith only [center, mul_le_mul_of_nonneg_left cmp (mul_nonneg hlam.le hθ)]
  apply step.trans
  exact sub_le_sub_left (mul_le_mul_of_nonneg_left (sub_le_sub
    (outer hc h hθ h1 (le_refl y) hrr) (outer hc h hθ h1 hll (le_refl y))) hlam.le) y

def radius (a b z : ℝ) := 1 / (1 + max (max a b) ((a + b + z) / 2))

def optimalFlux (a b z θ : ℝ) := T (1 / radius a b z - 1) a b z θ

/-- The flux realizes the greatest CFL number among all matches at scale t. -/
def Optimal (F : ℝ → ℝ → ℝ) (c t a b z : ℝ) : Prop :=
  Consistent F ∧ UnderCFL F c ∧ Values F t a b z ∧
    IsGreatest {r : ℝ | ∃ G, Consistent G ∧ UnderCFL G r ∧ Values G t a b z} c

private theorem radius_pos (ha : 0 ≤ a) : 0 < radius a b z :=
  one_div_pos.mpr (add_pos_of_pos_of_nonneg zero_lt_one
    (ha.trans ((le_max_left _ _).trans (le_max_left _ _))))

/-- Fix θ once. The same flux is an optimizer at every positive scale. -/
theorem optimal (ha : 0 ≤ a) (hb : 0 ≤ b) (hz : 0 ≤ z) (hθ : 0 ≤ θ) (h1 : θ ≤ 1) :
    ∀ t : ℝ, 0 < t → Optimal (optimalFlux a b z θ) (radius a b z) t a b z := by
  intro t ht
  have best := radius_isGreatest ht ha hb hz
  have hc : 0 < radius a b z := radius_pos ha
  have feasible := (Joint.exists_iff hc ht).mp best.1
  exact ⟨T_consistent ha hb, T_underCFL hc feasible hθ h1, T_values ha hb ht.le, best⟩

/-- One fixed flux attains all the lower bounds at the optimal CFL number. -/
theorem simultaneous_minimum (ha : 0 ≤ a) (hb : 0 ≤ b) (hz : 0 ≤ z) :
    ∀ t : ℝ, 0 < t → Optimal (optimalFlux a b z 1) (radius a b z) t a b z ∧
      optimalFlux a b z 1 t (-t) = max ((1 + a) * t ^ 2 / 2) ((1 + b) * t ^ 2 / 2) := by
  intro t ht
  refine ⟨optimal ha hb hz zero_le_one le_rfl t ht, ?_⟩
  unfold optimalFlux
  rw [T_fourth _ _ _ _ _ ht.le, one_mul, sum_sub_min]

theorem minimum (ha : 0 ≤ a) (hb : 0 ≤ b) (hz : 0 ≤ z) (ht : 0 < t) :
    IsLeast {v : ℝ | ∃ F, Optimal F (radius a b z) t a b z ∧ F t (-t) = v}
      (max ((1 + a) * t ^ 2 / 2) ((1 + b) * t ^ 2 / 2)) := by
  refine ⟨⟨optimalFlux a b z 1, simultaneous_minimum ha hb hz t ht⟩, ?_⟩
  rintro _ ⟨F, h, rfl⟩
  exact lower_bound (radius_pos ha) ht.le h.2.1 h.2.2.1

/-- The original local Rusanov expression supplies the comparison data. -/
theorem rusanov_data (ht : 0 ≤ t) :
    Values (fun p q => eval p q Paper.localFlux) t (1/2) (1/2) 1 ∧
    eval t (-t) Paper.localFlux = 3 * t ^ 2 / 2 := by
  simp [Values, Paper.localFlux, Paper.rusanov, eval, abs_of_nonneg ht, max_eq_left ht,
    max_eq_right ht]
  repeat' constructor
  all_goals ring

def rusanovMatch (θ : ℝ) := T 1 (1/2) (1/2) 1 θ

theorem rusanov_optimal (hθ : 0 ≤ θ) (h1 : θ ≤ 1) (ht : 0 < t) :
    Optimal (rusanovMatch θ) (1/2) t (1/2) (1/2) 1 ∧
    rusanovMatch θ t (-t) = 3 * t ^ 2 / 2 - θ * (3 * t ^ 2 / 4) := by
  have half : (0 : ℝ) ≤ 1/2 := by norm_num
  have best := optimal half half zero_le_one hθ h1 t ht
  unfold optimalFlux at best
  rw [show radius (1/2) (1/2) 1 = 1/2 by norm_num [radius, max_def],
    show 1 / ((1 : ℝ) / 2) - 1 = 1 by norm_num] at best
  refine ⟨best, ?_⟩
  unfold rusanovMatch
  rw [T_fourth _ _ _ _ _ ht.le, min_self]
  ring

theorem rusanov_disagreement (ht : 0 < t) :
    rusanovMatch 1 t (-t) < eval t (-t) Paper.localFlux := by
  rw [(rusanov_optimal zero_le_one le_rfl ht).2, (rusanov_data ht.le).2]
  linarith only [pow_pos ht 2]

theorem rusanov_endpoints :
    Optimal (rusanovMatch 0) (1/2) 1 (1/2) (1/2) 1 ∧ rusanovMatch 0 1 (-1) = 3/2 ∧
    Optimal (rusanovMatch 1) (1/2) 1 (1/2) (1/2) 1 ∧ rusanovMatch 1 1 (-1) = 3/4 := by
  obtain ⟨h0, v0⟩ := rusanov_optimal le_rfl zero_le_one zero_lt_one
  obtain ⟨h1, v1⟩ := rusanov_optimal zero_le_one le_rfl zero_lt_one
  exact ⟨h0, by norm_num [v0], h1, by norm_num [v1]⟩

end

end NumSpec.Rigidity.Fourth
