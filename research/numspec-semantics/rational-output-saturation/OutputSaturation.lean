namespace NumSpec.Edge

open Paper

private theorem saturation_step_bound {r : ℚ} {u v : Triple ℚ} (hr : 0 < r)
    (bu : inBox r heightProposal u) (bv : inBox r heightProposal v) (ho : ordered u v)
    (wide : 1 < 2^108 * (H localFlux r u - H localFlux r v)) :
    r * refutationLimit ≤ 41/100 := by
  have env := local_drop_bound (c := heightProposal) (by decide +kernel) (by decide +kernel)
    hr ho bu bv
  calc
    _ ≤ refutationLimit * (2^108 * (3 * heightProposal - 1)^2 / 8) := by
      rw [mul_comm r]
      apply mul_le_mul_of_nonneg_left _ (by decide +kernel)
      linarith only [env, mul_lt_mul_of_pos_left wide hr]
    _ ≤ 41/100 := by decide +kernel

-- No single side can supply twice the required mean.
private theorem saturation_side_bound {r i j z : ℚ} (hr : 0 < r)
    (lower : 1/3 < r * refutationLimit) (ord : i ≤ j)
    (bi : r * |i| ≤ heightProposal) (bj : r * |j| ≤ heightProposal)
    (bz : r * |z| ≤ heightProposal) :
    2^108 * (r * (threeG j z - threeG i z) - (j - i)) < 2 := by
  have env := neighbor_drop_bound hr (by decide +kernel : heightProposal ≤ 1) ord bi bj bz
  apply lt_of_mul_lt_mul_left _ hr.le
  have bound : 2^108 * (3 * heightProposal - 1)^2 / 8 < 2 / (3 * refutationLimit) := by
    decide +kernel
  have small : 2 / (3 * refutationLimit) < 2 * r := by
    rw [div_lt_iff₀ (by decide +kernel)]
    linarith only [lower]
  linarith only [env, bound.trans small]

private theorem saturation_center_bound {y : ℚ} (hn : y.num.natAbs < 10^32) :
    |y| ≤ refutationLimit := by
  have den : (1 : ℚ) ≤ y.den := by exact_mod_cast y.pos
  exact (le_mul_of_one_le_right (abs_nonneg y) den).trans (rigidSide_num_bound hn)

/-- Preserve both strict comparisons in a single orientation, without any step field cap. -/
theorem compact_heightProposal_reduction {w : Witness} {p : ℕ}
    (hu : CompactStates w.u) (hv : CompactStates w.v) (hp : p < 106)
    (hitP : checkOutput p ⟨localFlux, heightProposal⟩ w = true)
    (hit106 : checkOutput 106 ⟨localFlux, heightProposal⟩ w = true) :
    let r := w.lam
    let drops := fun u v : Triple ℚ =>
      proposalIndex p (H localFlux r v) < proposalIndex p (H localFlux r u) ∧
      proposalIndex 106 (H localFlux r v) < proposalIndex 106 (H localFlux r u)
    ∃ x : ℚ, 0 < x ∧ x.num.natAbs < 10^32 ∧ x+1 ≤ refutationLimit ∧
      0 < r ∧ r * refutationLimit ≤ 41/100 ∧ r * (x+1) ≤ heightProposal ∧
      1 < 2^108 * (r * (3*x+1) - 1) ∧
      (drops (-x, x, -x) (-x, x+1, -x) ∨ drops (x, -x-1, x) (x, -x, x)) := by
  rw [checkOutput_iff_boundary, ← proposalIndex_lt_iff_boundary] at hitP hit106
  have ok := hitP.1
  rw [check, decide_eq_true_eq] at ok
  obtain ⟨hr, bu, bv, ho, drop⟩ := ok
  have lower : 1/3 < w.lam * refutationLimit := by
    by_contra! small
    have hit : check ⟨localFlux, 1/3⟩ w = true := by
      rw [check, decide_eq_true_eq]
      exact ⟨hr, compact_third_box hr small hu, compact_third_box hr small hv, ho, drop⟩
    exact sound _ _ hit ((local_holds_iff _).mpr le_rfl)
  have wide := proposalIndex_two_drops hp hitP.2 hit106.2
  have cap := saturation_step_bound hr bu bv ho wide
  obtain ⟨r, ⟨a, i, b⟩, A, j, B⟩ := w
  dsimp only at *
  have move : H localFlux r (a, j, b) ≤ H localFlux r (A, j, B) :=
    sub_le_sub_left (mul_le_mul_of_nonneg_left
      (sub_le_sub (local_anti _ ho.2.2) (local_mono _ ho.1)) hr.le) _
  have first := (proposalIndex_mono p move).trans_lt hitP.2
  have last := (proposalIndex_mono 106 move).trans_lt hit106.2
  have gap : 1 < 2^108 * (H localFlux r (a, i, b) - H localFlux r (a, j, b)) :=
    proposalIndex_two_drops hp first last
  have sum := gap
  rw [← neg_sub, center_change] at sum
  have ni := (hu i (by simp)).1
  have nj := (hv j (by simp)).1
  have side {z : ℚ} (bz : r * |z| ≤ heightProposal) :=
    saturation_side_bound hr lower ho.2.1 bu.2.1 bv.2.1 bz
  have left := rigid_side hr cap ho.2.1 bu.2.1 bv.2.1 bu.1 ni nj (hu a (by simp)).1
    (by linarith only [sum, side bu.2.2])
  have right := rigid_side hr cap ho.2.1 bu.2.1 bv.2.1 bu.2.2 ni nj (hu b (by simp)).1
    (by linarith only [sum, side bu.1])
  dsimp only at left right
  have ord : i ≤ j := ho.2.1
  rcases left with ⟨hi, hj, ha⟩ | ⟨hj, hi, ha⟩
  · rcases right with ⟨_, _, hb⟩ | ⟨neg, _⟩
    · have upper := saturation_center_bound nj
      have box : r * |j| ≤ heightProposal := bv.2.1
      rw [hj, abs_of_pos (by positivity : 0 < i + 1)] at upper box
      rw [ha, hb, hj] at first last gap
      rw [quantized_step_drop_pos r i hi] at gap
      exact ⟨i, hi, ni, upper, hr, cap, box, gap, .inl ⟨first, last⟩⟩
    · linarith only [hi, neg, ord]
  · rcases right with ⟨pos, _⟩ | ⟨_, _, hb⟩
    · linarith only [hj, pos, ord]
    · have upper := saturation_center_bound ni
      have box : r * |i| ≤ heightProposal := bu.2.1
      have mag : |i| = -j + 1 := by
        rw [hi, abs_of_neg (by linarith only [hj] : j - 1 < 0)]
        ring
      rw [mag] at upper box
      have hx := neg_pos.mpr hj
      refine ⟨-j, hx, by simpa using nj, upper, hr, cap, box, ?_, .inr ?_⟩
      · rw [← quantized_step_drop_neg r (-j) hx, neg_neg]
        rw [ha, hb, hi] at gap
        exact gap
      · rw [ha, hb, hi] at first last
        simp only [neg_neg]
        exact ⟨first, last⟩

private theorem heightProposal_exclude_106 {w : Witness} {p : ℕ}
    (hu : CompactStates w.u) (hv : CompactStates w.v) (den : w.lam.den < 10^33)
    (hp : p < 106) (hitP : checkOutput p ⟨localFlux, heightProposal⟩ w = true)
    (hit106 : checkOutput 106 ⟨localFlux, heightProposal⟩ w = true) : False := by
  obtain ⟨x, hx, num, upper, hr, cap, box, gap, hits⟩ :=
    compact_heightProposal_reduction hu hv hp hitP hit106
  obtain ⟨top, rate⟩ := quantized_step hr cap den hx num upper box gap
  rcases hits with ⟨_, h⟩ | ⟨_, h⟩ <;> rw [top, rate] at h
  · exact h.ne quantized_step_106.1.symm
  · exact h.ne quantized_step_106.2.symm

/-- The denominator bound suffices for uniqueness through 106. -/
theorem compact_heightProposal_unique_106 {w : Witness} {p q : ℕ}
    (hu : CompactStates w.u) (hv : CompactStates w.v) (den : w.lam.den < 10^33)
    (hp : p ≤ 106) (hq : q ≤ 106)
    (hitP : checkOutput p ⟨localFlux, heightProposal⟩ w = true)
    (hitQ : checkOutput q ⟨localFlux, heightProposal⟩ w = true) : p = q := by
  rcases hp.eq_or_lt with rfl | ltP <;> rcases hq.eq_or_lt with rfl | ltQ
  · rfl
  · exact (heightProposal_exclude_106 hu hv den ltQ hitQ hitP).elim
  · exact (heightProposal_exclude_106 hu hv den ltP hitP hitQ).elim
  · exact compact_heightProposal_unique hu hv (by omega) (by omega) hitP hitQ

/-- Even just the height claim needs 106 positions. -/
theorem compact_heightProposal_cover_length_106 (ws : List Witness)
    (fields : ∀ w ∈ ws, CompactStates w.u ∧ CompactStates w.v ∧ w.lam.den < 10^33)
    (cover : ∀ p : ℕ, 1 ≤ p → p ≤ 106 →
      ∃ w ∈ ws, checkOutput p ⟨localFlux, heightProposal⟩ w = true) :
    106 ≤ ws.length := by
  have position (p : Fin 106) : ∃ i : Fin ws.length,
      checkOutput (p.val + 1) ⟨localFlux, heightProposal⟩ (ws.get i) = true := by
    obtain ⟨w, mem, hit⟩ := cover (p.val + 1) (by omega) p.isLt
    obtain ⟨i, rfl⟩ := List.mem_iff_get.mp mem
    exact ⟨i, hit⟩
  obtain ⟨f, hit⟩ := Classical.axiomOfChoice position
  have inj : Function.Injective f := by
    intro p q eq
    have hp := hit p
    rw [eq] at hp
    obtain ⟨hu, hv, den⟩ := fields _ (ws.get_mem (f q))
    exact Fin.ext (Nat.succ.inj
      (compact_heightProposal_unique_106 hu hv den p.isLt q.isLt hp (hit q)))
  simpa only [Fintype.card_fin] using Fintype.card_le_of_injective f inj

/-- Exact length for a fixed list at a positive precision ceiling. -/
theorem output_minimum_saturation {N : ℕ} (lo : 1 ≤ N) :
    IsLeast {n | ∃ ws : List Witness, ws.length = n ∧ CompactOutputCover N ws} (min N 106) := by
  rcases lt_or_ge N 106 with hi | hi
  · rw [min_eq_left hi.le]
    exact output_minimum lo (by omega)
  rw [min_eq_right hi]
  refine ⟨⟨outputList106, outputList106_length, outputList106_cover N⟩, ?_⟩
  rintro _ ⟨ws, rfl, fields, covers⟩
  obtain ⟨decoded, _, fail⟩ := heightProposal_missed (xs := []) (by simp [HeightBound])
  apply compact_heightProposal_cover_length_106 ws
  · intro w mem
    obtain ⟨hu, hv, _, den⟩ := fields w mem
    exact ⟨hu, hv, den⟩
  · exact fun p hp cap => (covers p hp (cap.trans hi) _ _ decoded).mpr fail

/-- A single list chosen before every ceiling and every decoded proposal. -/
theorem output_minimum_all :
    IsLeast {n | ∃ ws : List Witness, ws.length = n ∧ ∀ N, CompactOutputCover N ws} 106 := by
  refine ⟨⟨outputList106, outputList106_length, outputList106_cover⟩, ?_⟩
  rintro _ ⟨ws, rfl, covers⟩
  exact (output_minimum_saturation (N := 106) (by decide)).2 ⟨ws, rfl, covers 106⟩

end NumSpec.Edge
