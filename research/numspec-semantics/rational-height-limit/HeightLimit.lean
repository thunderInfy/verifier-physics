namespace NumSpec.Edge

/-- The scaled minimum height approaches two ninths from above. -/
theorem localMinHeight_scaled {δ : ℚ} (hδ : 0 < δ) (small : δ ≤ 1/6) :
    ∃ h : ℕ, localMinHeight (1/3 + δ) = some h ∧
      0 < (δ : ℝ) * (h : ℝ)^2 - 2/9 ∧ ((δ : ℝ) * (h : ℝ)^2 - 2/9)^2 ≤ 27 * δ := by
  let c := 1/3 + δ
  let k := localHeightRoot c
  have hc : 1/3 < c := lt_add_of_pos_right _ hδ
  have half : c ≤ 1/2 := by unfold c; linarith
  refine ⟨k + 2, ?_, ?_⟩
  · change localMinHeight c = _
    rw [localMinHeight, if_neg hc.not_ge, if_neg (by linarith : ¬ 1 < c), if_neg half.not_gt]
  have hd : 0 < 3 * c - 1 := by linarith
  have ht : 0 ≤ 2 * c / (3 * c - 1) := div_nonneg (by linarith) hd.le
  have step (n : ℕ) : k < n ↔ 2/9 + 2*δ/3 < δ * (n : ℚ)^2 := by
    unfold k localHeightRoot
    rw [Nat.sqrt_lt, Nat.floor_lt ht, Nat.cast_mul, div_lt_iff₀ hd]
    unfold c
    constructor <;> intro h <;> linarith only [h]
  have lo := le_of_not_gt (mt (step k).mpr (lt_irrefl k))
  have hi := (step (k + 1)).mp (Nat.lt_succ_self k)
  push_cast at hi ⊢
  have hk : (1 : ℚ) ≤ k := by exact_mod_cast (show 1 ≤ k from localHeightRoot_pos hc half)
  have hdk := mul_le_mul_of_nonneg_left hk hδ.le
  have pos : 0 < δ * ((k : ℚ) + 2)^2 - 2/9 := by linarith only [hi, hdk, hδ]
  have upper : δ * ((k : ℚ) + 2)^2 - 2/9 ≤ 9 * δ * k := by linarith only [lo, hdk, hδ]
  have bound : (δ * ((k : ℚ) + 2)^2 - 2/9)^2 ≤ 27 * δ := by
    calc
      _ ≤ (9 * δ * k)^2 := pow_le_pow_left₀ pos.le upper _
      _ = 81 * δ * (δ * (k : ℚ)^2) := by ring
      _ ≤ 81 * δ * (1/3) := mul_le_mul_of_nonneg_left (by linarith only [lo, small]) (by positivity)
      _ = _ := by ring
  constructor
  · simpa using (Rat.cast_pos (K := ℝ)).mpr pos
  · simpa using (Rat.cast_le (K := ℝ)).mpr bound

open scoped Topology in
theorem localMinHeight_scaled_tendsto :
    Filter.Tendsto (fun δ : ℚ => (δ : ℝ) * (((localMinHeight (1/3 + δ)).getD 0 : ℕ) : ℝ)^2)
      (nhdsWithin (0 : ℚ) (Set.Ioi 0)) (nhds (2/9 : ℝ)) := by
  refine Metric.tendsto_nhdsWithin_nhds.mpr fun ε hε =>
    ⟨min (1/6) (ε^2/27), by positivity, ?_⟩
  intro δ hδ near
  change 0 < δ at hδ
  rw [Rat.dist_eq, Rat.cast_zero, sub_zero, abs_of_pos (Rat.cast_pos.mpr hδ), lt_min_iff] at near
  have small : δ < 1/6 := by
    apply (Rat.cast_lt (K := ℝ)).mp
    simpa using near.1
  obtain ⟨h, hm, pos, bound⟩ := localMinHeight_scaled hδ small.le
  rw [hm, Option.getD_some, Real.dist_eq, abs_of_pos pos]
  exact (sq_lt_sq₀ pos.le hε.le).mp (bound.trans_lt (by linarith only [near.2]))

end NumSpec.Edge
