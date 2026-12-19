/-! Recover the sharp CFL from one equal-neighbor update. See the Burgers replay. -/

namespace NumSpec.Rigidity.Split

noncomputable def observation (a b : ℝ) : ℝ :=
  update (K a b) (1/3) (-1/2, 1, -1/2)

variable {a b a' b' lam c : ℝ}

/-- The probe can be fixed before the weights or the sharp radius are known. -/
theorem common_box (ha : 0 ≤ a) (ha' : a ≤ 1) (hb : 0 ≤ b) (hb' : b ≤ 1) :
    inBox (1/3 : ℝ) (1/3) (-1/2, 1, -1/2) ∧ UnderCFL (K a b) (1/3) := by
  constructor
  · norm_num [inBox, abs_of_neg]
  · rw [underCFL_iff ha ha' hb hb', le_div_iff₀ (by unfold cost; linarith : 0 < cost a b)]
    unfold cost
    linarith

theorem observation_eq (a b : ℝ) : observation a b = 1/2 + (a+b)/24 := by
  have base : update (K a b) (1/3) (-(1/2), 1/2, -(1/2)) = 1/3 := by
    simp only [update, agreement a b (.inr (abs_neg (1/2))),
      agreement a b (.inr (abs_neg (1/2)).symm)]
    norm_num [Blend.L, Paper.localFlux, Paper.rusanov, eval, abs_of_pos, abs_of_neg, max_def]
  have change := center_change a b (1/3) (x := 1/2) (y := 1) (by norm_num) (by norm_num)
  rw [base, cost] at change
  rw [observation, neg_div]
  linarith only [change]

/-- The left interface at (−1/2, 1) contributes the value of the probe at (−1, 1/2). -/
theorem observation_from_probes (a b : ℝ) :
    observation a b = 1 - (1/3) * (K a b 1 (-1/2) - K a b (-1) (1/2)) := by
  rw [observation_eq, (probes a b).1, (probes a b).2]
  ring

theorem sum_of_observation (a b : ℝ) : a + b = 24 * observation a b - 12 := by
  rw [observation_eq]
  ring

theorem cost_of_observation (a b : ℝ) : cost a b = 9 - 12 * observation a b := by
  rw [cost, sum_of_observation]
  ring

theorem step_iff_observation (ha : 0 ≤ a) (ha' : a ≤ 1) (hb : 0 ≤ b) (hb' : b ≤ 1)
    (hl : 0 < lam) : Step a b lam c ↔ c ≤ 1 / (9 - 12 * observation a b) := by
  rw [step_iff ha ha' hb hb' hl, cost_of_observation]

theorem underCFL_iff_observation (ha : 0 ≤ a) (ha' : a ≤ 1) (hb : 0 ≤ b) (hb' : b ≤ 1) :
    UnderCFL (K a b) c ↔ c ≤ 1 / (9 - 12 * observation a b) := by
  rw [underCFL_iff ha ha' hb hb', cost_of_observation]

theorem half_iff_observation (ha : 0 ≤ a) (ha' : a ≤ 1) (hb : 0 ≤ b) (hb' : b ≤ 1)
    (hl : 0 < lam) : Step a b lam (1/2) ↔ observation a b = 7/12 := by
  rw [step_iff ha ha' hb hb' hl, le_div_iff₀ (by unfold cost; linarith : 0 < cost a b),
    observation_eq, cost]
  constructor <;> intro h <;> linarith

/-- Identical free flux values leave different sharp thresholds even at fixed λ. -/
theorem zero_queries (hl : 0 < lam) :
    (∀ p q : ℝ, 0 ≤ p * q ∨ |p| = |q| → K 0 0 p q = K 1 1 p q) ∧
    (∀ c, Step 0 0 lam c ↔ c ≤ 1/3) ∧ (∀ c, Step 1 1 lam c ↔ c ≤ 1/2) := by
  refine ⟨fun p q h => (agreement 0 0 h).trans (agreement 1 1 h).symm, ?_, ?_⟩
  · intro c
    rw [step_iff le_rfl zero_le_one le_rfl zero_le_one hl]
    norm_num [cost]
  · intro c
    rw [step_iff zero_le_one le_rfl zero_le_one le_rfl hl]
    norm_num [cost]

theorem symmetric_of_sum_eq (h : a + b = a' + b') (lam r s : ℝ) :
    update (K a b) lam (r, s, r) = update (K a' b') lam (r, s, r) := by
  rw [symmetric_update, symmetric_update a' b', h]

theorem different_fluxes :
    observation 0 1 = 13/24 ∧ observation 1 0 = 13/24 ∧ K 0 1 ≠ K 1 0 := by
  refine ⟨by norm_num [observation_eq], by norm_num [observation_eq], fun h => ?_⟩
  have eq := congrFun (congrFun h 1) (-1/2)
  rw [(probes 0 1).1, (probes 1 0).1] at eq
  norm_num at eq

/-- Any single flux call can miss a difference detected by this fixed update. -/
theorem one_flux_ambiguous (p q : ℝ) :
    observation 1 1 = 7/12 ∧ ∃ a b : ℝ,
      ((a = 1 ∧ b = 0) ∨ (a = 0 ∧ b = 1)) ∧
      K a b p q = K 1 1 p q ∧ observation a b = 13/24 := by
  obtain ⟨_, a, b, hv, he, _⟩ := one_query p q
  refine ⟨by norm_num [observation_eq], a, b, hv, by rw [optimizer, he], ?_⟩
  rcases hv with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
  · exact different_fluxes.2.1
  · exact different_fluxes.1

theorem paper_observation (a b : ℝ) :
    cost a b = 17/4 - 25 * update (K a b) 1 Blend.v ∧ ¬ inBox 1 (1/3) Blend.v := by
  constructor
  · rw [(paper_values a b).2, cost]
    ring
  · rw [Blend.paper_inputs.2.2.2]
    norm_num [inBox, abs_of_neg]

end NumSpec.Rigidity.Split
