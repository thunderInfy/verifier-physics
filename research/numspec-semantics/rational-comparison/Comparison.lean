namespace NumSpec.Edge

open scoped Topology

/-- The least successful prefix length scaled by the positive rational gap tends to 4/9. -/
theorem localLeast_scaled_tendsto :
    Filter.Tendsto (fun δ : ℚ => (δ : ℝ) * (((localLeast (1/3 + δ)).getD 0 : ℕ) : ℝ))
      (nhdsWithin (0 : ℚ) (Set.Ioi 0)) (nhds (4/9 : ℝ)) := by
  refine Metric.tendsto_nhdsWithin_nhds.mpr fun ε hε => ?_
  obtain ⟨η, hη, bound⟩ := localLeast_scaled_limit ε hε
  refine ⟨η, hη, ?_⟩
  intro δ hδ near
  change 0 < δ at hδ
  rw [Rat.dist_eq, Rat.cast_zero, sub_zero, abs_of_pos (Rat.cast_pos.mpr hδ)] at near
  obtain ⟨N, hit, err⟩ := bound δ hδ near
  rw [hit, Option.getD_some, Real.dist_eq, mul_comm]
  exact err

/-- The least prefix length divided by the square of the least failing height tends to two. -/
theorem localLeast_div_height_sq_tendsto :
    Filter.Tendsto (fun δ : ℚ => (((localLeast (1/3 + δ)).getD 0 : ℕ) : ℝ) /
      (((localMinHeight (1/3 + δ)).getD 0 : ℕ) : ℝ)^2)
      (nhdsWithin (0 : ℚ) (Set.Ioi 0)) (nhds (2 : ℝ)) := by
  have ratio := localLeast_scaled_tendsto.div localMinHeight_scaled_tendsto (by norm_num)
  rw [show (4/9 : ℝ) / (2/9) = 2 by norm_num] at ratio
  refine ratio.congr' ?_
  filter_upwards [self_mem_nhdsWithin] with δ hδ
  change 0 < δ at hδ
  exact mul_div_mul_left _ _ (Rat.cast_pos.mpr hδ).ne'

/-- Both minima exist and satisfy the ratio estimate for all sufficiently small positive gaps. -/
theorem localLeast_div_height_sq_eventually (ε : ℝ) (hε : 0 < ε) :
    ∀ᶠ δ in nhdsWithin (0 : ℚ) (Set.Ioi 0),
      ∃ N h : ℕ, localLeast (1/3 + δ) = some N ∧ localMinHeight (1/3 + δ) = some h ∧
        |(N : ℝ) / (h : ℝ)^2 - 2| < ε := by
  have near := Metric.tendsto_nhds.mp localLeast_div_height_sq_tendsto ε hε
  filter_upwards [self_mem_nhdsWithin, near] with δ hδ err
  have hc : 1/3 < (1/3 + δ : ℚ) := lt_add_of_pos_right _ hδ
  obtain ⟨N, hit, _⟩ := localLeast_spec hc
  obtain ⟨h, height⟩ := Option.ne_none_iff_exists'.mp (mt (localMinHeight_none_iff _).mp hc.not_ge)
  refine ⟨N, h, hit, height, ?_⟩
  simpa only [hit, height, Option.getD_some, Real.dist_eq] using err

end NumSpec.Edge
