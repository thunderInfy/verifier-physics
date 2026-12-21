namespace NumSpec.Edge

/-- The guard leaves room below the common field bound at both steps. -/
theorem compactDyadic_57_box {k : ℤ} {r c R T x : ℚ}
    (step : k = 5 ∨ k = 7) (hr : r = (k : ℚ)/2^109)
    (hR : R = 16*2^106/(5*(k : ℚ))) (hT : T = R+3081006/(k : ℚ))
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ))
    (box : r*|x| ≤ c) : |x| ≤ T := by
  have bounds : 0 < r ∧ first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ) < r*T := by
    rw [hr, hT, hR]
    rcases step with rfl | rfl <;> decide +kernel
  exact le_of_mul_le_mul_left (box.trans (hi.trans bounds.2).le) bounds.1

-- Fix both neighbors at the endpoint with a small field. Moving the other
-- endpoint's neighbors back to these values can only decrease the signed gap.
private theorem r57RedSign {k : ℤ} {r c : ℚ} {u v : Triple ℚ}
    (step : k = 5 ∨ k = 7) (hr : r = (k : ℚ)/2^109)
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ))
    (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (lo : 4/2^109 ≤ r) (bu : inBox r c u) (bv : inBox r c v)
    (ord : ordered u v) (lt : u.2.1 < v.2.1)
    (small : (|u.1| < 5/4 ∨ |u.2.1| < 5/4 ∨ |u.2.2| < 5/4) ∨
      (|v.1| < 5/4 ∨ |v.2.1| < 5/4 ∨ |v.2.2| < 5/4))
    (gap : H Paper.localFlux r v - H Paper.localFlux r u ≤ 1/2^299) :
    0 < u.2.1 ∨ v.2.1 < 0 := by
  let R : ℚ := 16*2^106/(5*(k : ℚ))
  let T : ℚ := R+3081006/(k : ℚ)
  have pos : 0 < r := lt_of_lt_of_le (by decide +kernel) lo
  have steps : (k : ℚ) = 5 ∨ (k : ℚ) = 7 := by
    rcases step with rfl | rfl <;> decide +kernel
  have bound {x : ℚ} (b : r*|x| ≤ c) : |x| ≤ T :=
    compactDyadic_57_box (R := R) step hr rfl rfl hi b
  have center {z : Triple ℚ} (hz : CompactDyadicStates z) : MarginState z.2.1 := by
    have mem : z.2.1 ∈ [z.1, z.2.1, z.2.2] := by simp
    exact ⟨(hz.1 _ mem).1, (hz.1 _ mem).2, hz.2 _ mem⟩
  have sign {a d : ℚ} := compactDyadic_57_sign (a := a) (d := d) (R := R) (T := T)
    steps hr rfl rfl (center hu) (center hv)
  rcases small with h | h
  · apply sign (bound bu.1) (bound bu.2.2) (bound bu.2.1) (bound bv.2.1) lt
      (h.imp_right (Or.imp_right Or.inr))
    refine le_trans ?_ gap
    exact sub_le_sub (exact_outer_mono pos ⟨ord.1, le_rfl, ord.2.2⟩ rfl) le_rfl
  · apply sign (bound bv.1) (bound bv.2.2) (bound bu.2.1) (bound bv.2.1) lt
      (h.imp_right Or.inr)
    refine le_trans ?_ gap
    exact sub_le_sub le_rfl (exact_outer_mono pos ⟨ord.1, le_rfl, ord.2.2⟩ rfl)

/-- A wide disagreement away from nine reduces to positive centers at five or seven. -/
theorem compactDyadic_57_reduction {r c : ℚ} {u v : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (nine : r ≠ 9/2^109)
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ))
    (lo : 4/2^109 ≤ r) (bu : inBox r c u) (bv : inBox r c v)
    (ord : ordered u v) (lt : u.2.1 < v.2.1)
    (bad : ¬ (HRounded 427 Paper.localFlux r v < HRounded 427 Paper.localFlux r u ↔
      H Paper.localFlux r v < H Paper.localFlux r u)) :
    ∃ (k : ℤ) (U V : Triple ℚ), (k = 5 ∨ k = 7) ∧ r = (k : ℚ)/2^109 ∧
      CompactDyadicStates U ∧ CompactDyadicStates V ∧
      inBox r c U ∧ inBox r c V ∧ ordered U V ∧ 0 < U.2.1 ∧ U.2.1 < V.2.1 ∧
      (|U.1| < 5/4 ∨ |U.2.1| < 5/4 ∨ |U.2.2| < 5/4 ∨
        |V.1| < 5/4 ∨ |V.2.1| < 5/4 ∨ |V.2.2| < 5/4) ∧
      H Paper.localFlux r V - H Paper.localFlux r U ≤ 1/2^299 ∧
      ¬ (HRounded 427 Paper.localFlux r V < HRounded 427 Paper.localFlux r U ↔
        H Paper.localFlux r V < H Paper.localFlux r U) := by
  have cap : c ≤ 13/32 := hi.le.trans (by decide +kernel)
  have left := guard_widen bu cap
  have right := guard_widen bv cap
  have near : |H Paper.localFlux r v - H Paper.localFlux r u| ≤ 1/2^299 := by
    rw [abs_sub_comm]
    exact (threeLocGap (compactDyadic_427_wide_error hr hu lo left)
      (compactDyadic_427_wide_error hr hv lo right) bad).trans (by decide +kernel)
  have gap := (abs_le.mp near).2
  obtain ⟨z, hz, box, ne, endpoint⟩ :
      ∃ z : Triple ℚ, CompactDyadicStates z ∧ inBox r (13/32) z ∧
        HRounded 427 Paper.localFlux r z ≠ H Paper.localFlux r z ∧ (z = u ∨ z = v) := by
    by_cases same : HRounded 427 Paper.localFlux r u = H Paper.localFlux r u
    · exact ⟨v, hv, right, fun eq => bad (by rw [same, eq]), .inr rfl⟩
    · exact ⟨u, hu, left, same, .inl rfl⟩
  obtain ⟨steps, field⟩ := compactDyadic_427_wide_localize hr hz lo box ne
  have six : r ≠ 6/2^109 := by
    intro eq
    subst r
    exact ne (compactDyadic_427_six_exact hz box)
  have eleven : r ≠ 11/2^109 := by
    intro eq
    have high := compactDyadic_427_wide_eleven eq hz box ne
    have large := compactDyadic_427_eleven_gap eq hu hv left right ord lt (by
      rcases endpoint with rfl | rfl
      · exact .inl ⟨field, high⟩
      · exact .inr ⟨field, high⟩)
    exact (gap.trans_lt (by decide +kernel : (1/2^299 : ℚ) < 1/2^219)).not_ge large
  obtain ⟨k, step, scale⟩ : ∃ k : ℤ, (k = 5 ∨ k = 7) ∧ r = (k : ℚ)/2^109 := by
    rcases steps with five | rest
    · exact ⟨5, .inl rfl, five.trans (by decide +kernel)⟩
    have seven := (rest.resolve_left six).resolve_right (not_or.mpr ⟨nine, eleven⟩)
    exact ⟨7, .inr rfl, seven.trans (by decide +kernel)⟩
  have small : (|u.1| < 5/4 ∨ |u.2.1| < 5/4 ∨ |u.2.2| < 5/4) ∨
      (|v.1| < 5/4 ∨ |v.2.1| < 5/4 ∨ |v.2.2| < 5/4) := by
    rcases endpoint with rfl | rfl
    · exact .inl field
    · exact .inr field
  rcases r57RedSign step scale hi hu hv lo bu bv ord lt small gap with pos | neg
  · exact ⟨k, u, v, step, scale, hu, hv, bu, bv, ord, pos, lt,
      by simpa only [or_assoc] using small, gap, bad⟩
  -- Swap endpoints as well as reflecting each triple to retain both signed gaps.
  have flip {w : Triple ℚ} (hw : CompactDyadicStates w) (bw : inBox r c w) :
      CompactDyadicStates (-w.2.2,-w.2.1,-w.1) ∧ inBox r c (-w.2.2,-w.2.1,-w.1) := by
    obtain ⟨hc, hd⟩ := hw
    simp [CompactDyadicStates, CompactStates, DyadicField, inBox] at hc hd bw ⊢
    exact ⟨⟨⟨hc.2.2, hc.2.1, hc.1⟩, hd.2.2, hd.2.1, hd.1⟩, bw.2.2, bw.2.1, bw.1⟩
  obtain ⟨hu', bu'⟩ := flip hu bu
  obtain ⟨hv', bv'⟩ := flip hv bv
  refine ⟨k, (-v.2.2,-v.2.1,-v.1), (-u.2.2,-u.2.1,-u.1), step, scale,
    hv', hu', bv', bu', ⟨neg_le_neg ord.2.2, neg_le_neg ord.2.1, neg_le_neg ord.1⟩,
    neg_pos.mpr neg, neg_lt_neg lt, ?_, ?_, ?_⟩
  · simpa only [abs_neg, or_assoc, or_left_comm, or_comm] using small
  · rw [highGeom_reflect r u, highGeom_reflect r v, neg_sub_neg]
    exact gap
  · rw [compactDyadic_57_reflect hu lo left, compactDyadic_57_reflect hv lo right,
      highGeom_reflect r u, highGeom_reflect r v, neg_lt_neg_iff, neg_lt_neg_iff]
    exact bad

end NumSpec.Edge
