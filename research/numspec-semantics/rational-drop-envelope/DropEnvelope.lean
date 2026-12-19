namespace NumSpec.Edge

open Paper

-- Orient by speed. The distance at the slower endpoint costs at most twice its speed.
private theorem speed_drop_bound {r c x y z : ℚ} (hr : 0 < r) (hc : c ≤ 1)
    (hs : speed x z ≤ speed y z) (box : r * speed y z ≤ c) :
    8 * r * (r * |g z y - g z x| - |y - x|) ≤ (3 * c - 1)^2 := by
  let D := speed y z - speed x z
  have hd : 0 ≤ D := sub_nonneg.mpr hs
  have diff : D ≤ |y - x| :=
    (max_sub_max_le_max |y| |z| |x| |z|).trans
      (max_le (abs_sub_abs_le_abs_sub y x) ((sub_self _).le.trans (abs_nonneg _)))
  have dist : |x - z| ≤ 2 * speed x z := by
    rw [two_mul]
    exact (abs_sub x z).trans (add_le_add (le_max_left _ _) (le_max_right _ _))
  have inc : |g z y - g z x| ≤ speed y z * |y - x| + D * (2 * speed x z) := by
    have ht : 0 ≤ speed y z := (abs_nonneg y).trans (le_max_left _ _)
    rw [show g z y - g z x = speed y z * (y - x) + D * (x - z) by
      unfold g D
      ring]
    refine (abs_add_le _ _).trans ?_
    rw [abs_mul, abs_mul, abs_of_nonneg ht, abs_of_nonneg hd]
    exact add_le_add le_rfl (mul_le_mul_of_nonneg_left dist hd)
  have quad : r * |g z y - g z x| - |y - x| ≤ (3 * c - 1) * D - 2 * r * D^2 := by
    have slack := mul_nonneg (sub_nonneg.mpr (box.trans hc)) (sub_nonneg.mpr diff)
    have cap := mul_le_mul_of_nonneg_right box hd
    unfold D at slack cap inc ⊢
    linarith only [mul_le_mul_of_nonneg_left inc hr.le, slack, cap]
  apply (mul_le_mul_of_nonneg_left quad (by positivity : 0 ≤ 8 * r)).trans
  linarith only [sq_nonneg (4 * r * D - (3 * c - 1))]

private theorem neighbor_drop_bound {r c p q z : ℚ} (hr : 0 < r) (hc : c ≤ 1)
    (hpq : p ≤ q) (bp : r * |p| ≤ c) (bq : r * |q| ≤ c) (bz : r * |z| ≤ c) :
    8 * r * (r * (threeG q z - threeG p z) - (q - p)) ≤ (3 * c - 1)^2 := by
  have box {t : ℚ} (bt : r * |t| ≤ c) : r * speed t z ≤ c := by
    rw [speed, mul_max_of_nonneg _ _ hr.le]
    exact max_le bt bz
  have bound : 8 * r * (r * |g z q - g z p| - |q - p|) ≤ (3 * c - 1)^2 := by
    rcases le_total (speed p z) (speed q z) with hs | hs
    · exact speed_drop_bound hr hc hs (box bq)
    rw [abs_sub_comm, abs_sub_comm q p]
    exact speed_drop_bound hr hc hs (box bp)
  rw [abs_of_nonneg (sub_nonneg.mpr hpq)] at bound
  apply le_trans _ bound
  exact mul_le_mul_of_nonneg_left (sub_le_sub
    (mul_le_mul_of_nonneg_left (le_abs_self (g z q - g z p)) hr.le) le_rfl) (by positivity)

/-- The sharp scaled drop for ordered triples in the local Rusanov box. -/
theorem local_drop_bound {r c : ℚ} {u v : Triple ℚ} (_lo : 1/3 ≤ c) (hi : c ≤ 1)
    (hr : 0 < r) (ho : ordered u v) (bu : inBox r c u) (bv : inBox r c v) :
    8 * r * (H localFlux r u - H localFlux r v) ≤ (3 * c - 1)^2 := by
  obtain ⟨a, p, b⟩ := u
  obtain ⟨A, q, B⟩ := v
  have move : H localFlux r (a, q, b) ≤ H localFlux r (A, q, B) :=
    sub_le_sub_left (mul_le_mul_of_nonneg_left
      (sub_le_sub (local_anti _ ho.2.2) (local_mono _ ho.1)) hr.le) _
  have side {z : ℚ} (bz : r * |z| ≤ c) :=
    neighbor_drop_bound hr hi ho.2.1 bu.2.1 bv.2.1 bz
  apply (mul_le_mul_of_nonneg_left (sub_le_sub le_rfl move) (by positivity : 0 ≤ 8 * r)).trans
  rw [← neg_sub, center_change]
  linarith only [side bu.1, side bu.2.2]

/-- The maximizing centers coincide at the lower endpoint. -/
theorem local_drop_attained {c : ℚ} (lo : 1/3 ≤ c) (_hi : c ≤ 1) :
    let r : ℚ := 1
    let x := (c + 1) / 4
    let u := (-x, x, -x)
    let v := (-x, c, -x)
    0 < r ∧ ordered u v ∧ inBox r c u ∧ inBox r c v ∧
      8 * r * (H localFlux r u - H localFlux r v) = (3 * c - 1)^2 := by
  have hx : 0 < (c + 1) / 4 := by linarith
  have hxc : (c + 1) / 4 ≤ c := by linarith
  have hc := hx.trans_le hxc
  dsimp only
  refine ⟨zero_lt_one, ⟨le_rfl, hxc, le_rfl⟩, ?_, ?_, ?_⟩
  · simp [inBox, abs_of_pos hx, hxc]
  · simp [inBox, abs_of_pos hx, abs_of_pos hc, hxc]
  rw [← neg_sub, center_change]
  simp only [threeG, abs_neg, abs_of_pos hx, abs_of_pos hc, max_eq_left hxc, max_self]
  ring

private theorem compact_third_box {r : ℚ} {t : Triple ℚ} (hr : 0 < r)
    (small : r * refutationLimit ≤ 1/3) (ht : CompactStates t) : inBox r (1/3) t := by
  have bound (q : ℚ) (mem : q ∈ [t.1, t.2.1, t.2.2]) : r * |q| ≤ 1/3 := by
    have hn := (ht q mem).1
    have hd : (1 : ℚ) ≤ q.den := by exact_mod_cast q.pos
    apply le_trans _ small
    apply mul_le_mul_of_nonneg_left _ hr.le
    rw [abs_fraction]
    calc
      _ ≤ (q.num.natAbs : ℚ) := div_le_self (by positivity) hd
      _ ≤ ((10^32 - 1 : ℕ) : ℚ) := by
        exact_mod_cast (show q.num.natAbs ≤ 10^32 - 1 by omega)
      _ = refutationLimit := by decide +kernel
  exact ⟨bound _ (by simp), bound _ (by simp), bound _ (by simp)⟩

/-- Only the state fields need to fit the compact limits. -/
theorem compact_heightProposal_drop {w : Witness} (hu : CompactStates w.u)
    (hv : CompactStates w.v) (ok : check ⟨localFlux, heightProposal⟩ w = true) :
    2^107 * (H localFlux w.lam w.u - H localFlux w.lam w.v) < 1 := by
  rw [check, decide_eq_true_eq] at ok
  obtain ⟨hr, bu, bv, ho, drop⟩ := ok
  have lower : 1/3 < w.lam * refutationLimit := by
    by_contra! small
    have hit : check ⟨localFlux, 1/3⟩ w = true := by
      rw [check, decide_eq_true_eq]
      exact ⟨hr, compact_third_box hr small hu, compact_third_box hr small hv, ho, drop⟩
    exact sound _ _ hit ((local_holds_iff _).mpr le_rfl)
  have env := local_drop_bound (c := heightProposal) (by decide +kernel) (by decide +kernel)
    hr ho bu bv
  have scaled := mul_le_mul_of_nonneg_left env (by decide +kernel : 0 ≤ refutationLimit)
  calc
    _ < 2^107 * (3 * refutationLimit * (3 * heightProposal - 1)^2 / 8) := by
      apply mul_lt_mul_of_pos_left _ (by positivity)
      linarith only [scaled, mul_lt_mul_of_pos_right lower (sub_pos.mpr drop)]
    _ < 1 := by decide +kernel

end NumSpec.Edge
