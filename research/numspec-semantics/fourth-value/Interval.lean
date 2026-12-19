/-! Fourth values of optimal Burgers matches. See replay.py for the module header. -/

namespace NumSpec.Rigidity.Fourth

open Joint

noncomputable section

variable {F : ℝ → ℝ → ℝ} {c a b z t w : ℝ}

def W (F : ℝ → ℝ → ℝ) (t : ℝ) := F t (-t) - F (-t) t

/-- The two center moves cancel both mixed evaluations. -/
theorem W_step (h : UnderCFL F c) (hc : 0 < c) {x y : ℝ} (hx : 0 ≤ x) (hxy : x ≤ y) :
    c * (W F y - W F x) ≤ 2 * y * (y - x) := by
  rcases (hx.trans hxy).eq_or_lt with hy | hy
  · have : x = y := le_antisymm hxy (hy.symm.le.trans hx)
    simp [this]
  have bx : |x| ≤ y := (abs_of_nonneg hx).le.trans hxy
  have by' : |y| ≤ y := (abs_of_pos hy).le
  have bn : |-y| ≤ y := by rwa [abs_neg]
  have pos := h.center hc hy bn bn bx by' hxy
  have neg := h.center hc hy bx bx bn (show |-x| ≤ y by rwa [abs_neg]) (neg_le_neg hxy)
  unfold W
  linarith only [pos, neg]

/-- No consistency hypothesis is needed since W vanishes at zero for every F. -/
theorem W_upper (h : UnderCFL F c) (hc : 0 < c) (ht : 0 ≤ t) : c * W F t ≤ t ^ 2 := by
  have bound := quadratic_increment (g := fun x => c * W F x - x ^ 2) (K := 1) ht
    (fun x y hx hxy _ => by linarith only [W_step h hc hx hxy])
  simpa [W, sub_nonpos] using bound

theorem upper_bound (hc : 0 < c) (ht : 0 ≤ t) (h : UnderCFL F c) (hv : Values F t a b z) :
    F t (-t) ≤ t ^ 2 / c - z * t ^ 2 / 2 := by
  have bound : W F t ≤ t ^ 2 / c := (le_div_iff₀' hc).mpr (W_upper h hc ht)
  unfold W at bound
  linarith only [bound, hv.2.2]

theorem upper_bound_of_binding (hc : 0 < c) (ht : 0 ≤ t) (h : UnderCFL F c)
    (hv : Values F t a b z) (hsum : a + b + z = 2 * (1 / c - 1)) :
    F t (-t) ≤ (1 + a) * t ^ 2 / 2 + (1 + b) * t ^ 2 / 2 := by
  have eq := congrArg (fun r : ℝ => r * t ^ 2) hsum
  dsimp only at eq
  rw [mul_assoc, sub_mul, div_mul_eq_mul_div, one_mul] at eq
  linarith only [upper_bound hc ht h hv, eq]

private theorem fourth_scale (a b z θ : ℝ) {s : ℝ} (hs : 0 ≤ s) (ht : 0 ≤ t) :
    optimalFlux a b z θ s (-s) * t ^ 2 = optimalFlux a b z θ t (-t) * s ^ 2 := by
  unfold optimalFlux
  rw [T_fourth _ _ _ _ _ hs, T_fourth _ _ _ _ _ ht, sub_mul, sub_mul, mul_assoc θ,
    mul_assoc θ, min_mul_of_nonneg _ _ (sq_nonneg t), min_mul_of_nonneg _ _ (sq_nonneg s)]
  ring_nf

/-- Even with slack in the sum constraint, the entire constructed interval is attained.
Choose the correction at t once and use the same flux at every positive scale. -/
theorem simultaneous_interval (ha : 0 ≤ a) (hb : 0 ≤ b) (hz : 0 ≤ z) (ht : 0 < t)
    (hl : max ((1 + a) * t ^ 2 / 2) ((1 + b) * t ^ 2 / 2) ≤ w)
    (hu : w ≤ (1 + a) * t ^ 2 / 2 + (1 + b) * t ^ 2 / 2) :
    ∃ F, ∀ s : ℝ, 0 < s → Optimal F (radius a b z) s a b z ∧ F s (-s) = w / t ^ 2 * s ^ 2 := by
  let A := (1 + a) * t ^ 2 / 2
  let B := (1 + b) * t ^ 2 / 2
  let θ := (A + B - w) / min A B
  have pos {r : ℝ} (hr : 0 ≤ r) : 0 < (1 + r) * t ^ 2 / 2 :=
    div_pos (mul_pos (add_pos_of_pos_of_nonneg zero_lt_one hr) (pow_pos ht 2)) (by norm_num)
  have hm : 0 < min A B := lt_min (pos ha) (pos hb)
  have hθ : 0 ≤ θ := div_nonneg (sub_nonneg.mpr hu) hm.le
  have h1 : θ ≤ 1 := by
    apply (div_le_iff₀ hm).mpr
    change max A B ≤ w at hl
    linarith only [hl, min_add_max A B]
  have at_t : optimalFlux a b z θ t (-t) = w := by
    unfold optimalFlux
    rw [T_fourth _ _ _ _ _ ht.le]
    change A + B - (A + B - w) / min A B * min A B = w
    rw [div_mul_cancel₀ _ hm.ne', sub_sub_cancel]
  refine ⟨optimalFlux a b z θ, fun s hs => ⟨optimal ha hb hz hθ h1 s hs, ?_⟩⟩
  rw [div_mul_eq_mul_div, eq_div_iff (pow_pos ht 2).ne', fourth_scale a b z θ hs.le ht.le, at_t]

/-- When the sum constraint binds at the optimal CFL number, both bounds are exact. -/
theorem interval_iff (ha : 0 ≤ a) (hb : 0 ≤ b) (hz : 0 ≤ z) (ht : 0 < t)
    (hsum : a + b + z = 2 * (1 / radius a b z - 1)) :
    (∃ F, Optimal F (radius a b z) t a b z ∧ F t (-t) = w) ↔
      max ((1 + a) * t ^ 2 / 2) ((1 + b) * t ^ 2 / 2) ≤ w ∧
      w ≤ (1 + a) * t ^ 2 / 2 + (1 + b) * t ^ 2 / 2 := by
  constructor
  · rintro ⟨F, ⟨_, h, hv, _⟩, rfl⟩
    have hc : 0 < radius a b z := radius_pos ha
    exact ⟨lower_bound hc ht.le h hv, upper_bound_of_binding hc ht.le h hv hsum⟩
  · rintro ⟨hl, hu⟩
    obtain ⟨F, hF⟩ := simultaneous_interval ha hb hz ht hl hu
    exact ⟨F, by simpa only [div_mul_cancel₀ _ (pow_pos ht 2).ne'] using hF t ht⟩

theorem rusanov_interval_iff (ht : 0 < t) :
    (∃ F, Optimal F (1/2) t (1/2) (1/2) 1 ∧ F t (-t) = w) ↔
      3 * t ^ 2 / 4 ≤ w ∧ w ≤ 3 * t ^ 2 / 2 := by
  have half : (0 : ℝ) ≤ 1/2 := by norm_num
  have best : radius (1/2) (1/2) 1 = 1/2 := by norm_num [radius, max_def]
  have result := interval_iff (w := w) half half zero_le_one ht (by rw [best]; norm_num)
  rw [best, max_self] at result
  rw [result]
  ring_nf

/-- Each admissible coefficient is realized by a single optimal match across scales. -/
theorem rusanov_simultaneous {k : ℝ} (hl : 3/4 ≤ k) (hu : k ≤ 3/2) :
    ∃ F, ∀ t : ℝ, 0 < t → Optimal F (1/2) t (1/2) (1/2) 1 ∧ F t (-t) = k * t ^ 2 := by
  let θ := (3/2 - k) / (3/4)
  have hθ : 0 ≤ θ := by unfold θ; linarith only [hu]
  have h1 : θ ≤ 1 := by unfold θ; linarith only [hl]
  refine ⟨rusanovMatch θ, fun t ht => ?_⟩
  obtain ⟨h, eq⟩ := rusanov_optimal hθ h1 ht
  refine ⟨h, ?_⟩
  rw [eq]
  unfold θ
  ring

end

end NumSpec.Rigidity.Fourth
