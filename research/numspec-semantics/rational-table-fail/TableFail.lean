namespace NumSpec.Edge

open Paper

-- Both speeds are set by the center. The lower center saturates the box.
private theorem tableFail {xs : List ℚ} {c cut : ℚ} (p q z : ℚ) (hc : cut < c)
    (row : p ∈ xs ∧ q ∈ xs ∧ z ∈ xs ∧ p < q ∧ q ≤ 0 ∧ 0 ≤ z ∧ z ≤ -q ∧
      cut = |p| / (|p| + z - q)) : ¬ HoldsOn ⟨localFlux, c⟩ xs := by
  obtain ⟨hp, hq, hz, hpq, hq₀, hz₀, hzq, rfl⟩ := row
  have hp₀ := hpq.trans_le hq₀
  have pos : 0 < |p| := abs_pos.mpr hp₀.ne
  have hs : 0 < |p| + z - q := by linarith only [pos, hz₀, hq₀]
  have bq : |q| ≤ |p| := by
    rw [abs_of_nonpos hq₀, abs_of_neg hp₀]
    exact neg_le_neg hpq.le
  have bz : |z| ≤ |q| := by
    rwa [abs_of_nonneg hz₀, abs_of_nonpos hq₀]
  have sec : threeG q z - threeG p z = (|p| + z - q) * (q - p) := by
    unfold threeG
    rw [max_eq_left bz, max_eq_left (bz.trans bq), abs_of_nonpos hq₀, abs_of_neg hp₀]
    ring
  have hr := div_pos ((div_pos pos hs).trans hc) pos
  have box {t : ℚ} (ht : |t| ≤ |p|) : c / |p| * |t| ≤ c :=
    (mul_le_mul_of_nonneg_left ht hr.le).trans_eq (div_mul_cancel₀ _ pos.ne')
  have side := box (bz.trans bq)
  refine (not_holdsOn_iff _ _).mpr
    ⟨⟨c / |p|, (z, p, z), (z, q, z)⟩, ⟨hz, hp, hz⟩, ⟨hz, hq, hz⟩, ?_⟩
  rw [check, decide_eq_true_eq]
  refine ⟨hr, ⟨side, box (t := p) le_rfl, side⟩, ⟨side, box bq, side⟩,
    ⟨le_rfl, hpq.le, le_rfl⟩, ?_⟩
  change H localFlux (c / |p|) (z, q, z) < H localFlux (c / |p|) (z, p, z)
  rw [← sub_neg, center_change, sec]
  have hlt : 1 < c / |p| * (|p| + z - q) := by
    rw [div_mul_eq_mul_div, lt_div_iff₀ pos, one_mul]
    exact (div_lt_iff₀ hs).mp hc
  linarith only [mul_lt_mul_of_pos_right hlt (sub_pos.mpr hpq)]

theorem table_fail_4 {c : ℚ} (hc : 1 < c) : ¬ HoldsOn ⟨Paper.localFlux, c⟩ (levels 4) :=
  tableFail (-1) 0 0 hc (by decide +kernel)

theorem table_fail_6 {c : ℚ} (hc : 2/3 < c) : ¬ HoldsOn ⟨Paper.localFlux, c⟩ (levels 6) :=
  tableFail (-1) (-1/2) 0 hc (by decide +kernel)

theorem table_fail_9 {c : ℚ} (hc : 1/2 < c) : ¬ HoldsOn ⟨Paper.localFlux, c⟩ (levels 9) :=
  tableFail (-1) (-1/2) (1/2) hc (by decide +kernel)

theorem table_fail_12 {c : ℚ} (hc : 3/7 < c) : ¬ HoldsOn ⟨Paper.localFlux, c⟩ (levels 12) :=
  tableFail (-1/2) (-1/3) (1/3) hc (by decide +kernel)

theorem table_fail_16 {c : ℚ} (hc : 2/5 < c) : ¬ HoldsOn ⟨Paper.localFlux, c⟩ (levels 16) :=
  tableFail (-2/3) (-1/2) (1/2) hc (by decide +kernel)

theorem table_fail_28 {c : ℚ} (hc : 5/13 < c) : ¬ HoldsOn ⟨Paper.localFlux, c⟩ (levels 28) :=
  tableFail (-1/4) (-1/5) (1/5) hc (by decide +kernel)

theorem table_fail_29 {c : ℚ} (hc : 3/8 < c) : ¬ HoldsOn ⟨Paper.localFlux, c⟩ (levels 29) :=
  tableFail (-2/5) (-1/3) (1/3) hc (by decide +kernel)

theorem table_fail_35 {c : ℚ} (hc : 9/25 < c) : ¬ HoldsOn ⟨Paper.localFlux, c⟩ (levels 35) :=
  tableFail (-3/4) (-2/3) (2/3) hc (by decide +kernel)

theorem table_fail_48 {c : ℚ} (hc : 5/14 < c) : ¬ HoldsOn ⟨Paper.localFlux, c⟩ (levels 48) :=
  tableFail (-2/3) (-3/5) (3/5) hc (by decide +kernel)

theorem table_fail_55 {c : ℚ} (hc : 15/43 < c) : ¬ HoldsOn ⟨Paper.localFlux, c⟩ (levels 55) :=
  tableFail (-3/7) (-2/5) (2/5) hc (by decide +kernel)

theorem table_fail_62 {c : ℚ} (hc : 8/23 < c) : ¬ HoldsOn ⟨Paper.localFlux, c⟩ (levels 62) :=
  tableFail (-4/5) (-3/4) (3/4) hc (by decide +kernel)

end NumSpec.Edge
