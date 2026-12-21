namespace NumSpec.Edge

private theorem r57A {u : Triple ℚ} (hu : CompactDyadicStates u)
    {x : ℚ} (mem : x ∈ [u.1, u.2.1, u.2.2]) : MarginState x :=
  ⟨(hu.1 x mem).1, (hu.1 x mem).2, hu.2 x mem⟩

private theorem r57B {k : ℤ} {b R : ℚ} (step : k = 5 ∨ k = 7)
    (near : |(k : ℚ)*(b-R)| ≤ 3090000) : |b-R| ≤ 20000000 := by
  rw [abs_mul] at near
  rcases step with rfl | rfl <;> norm_num at near <;> linarith only [near]

private theorem r57C {y R : ℚ} (near : |(-y)-R| ≤ 20000000) :
    R-20000000 ≤ |y| := by
  linarith only [(abs_le.mp near).1, neg_le_abs y]

-- Split the side information once. Both endpoint roundings retain the same sign e.
private theorem r57D {u : Triple ℚ} {x y : ℚ} {e : ℤ}
    (hu : CompactDyadicStates u) (speed : |u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1)
    (side : (e = -1 ∧ u.1 = x ∧ u.2.2 = y) ∨ (e = 1 ∧ u.1 = y ∧ u.2.2 = x)) :
    MarginState y ∧ |y| ≤ u.2.1 := by
  rcases side with ⟨_, _, rfl⟩ | ⟨_, rfl, _⟩
  · exact ⟨r57A hu (by simp), speed.2⟩
  · exact ⟨r57A hu (by simp), speed.1⟩

private theorem r57Wide {r c : ℚ} {u v : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (nine : r ≠ 9/2^109)
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ))
    (lo : 4/2^109 ≤ r) (bu : inBox r c u) (bv : inBox r c v)
    (ord : ordered u v) (lt : u.2.1 < v.2.1) :
    HRounded 427 Paper.localFlux r v < HRounded 427 Paper.localFlux r u ↔
    H Paper.localFlux r v < H Paper.localFlux r u := by
  by_contra bad
  obtain ⟨k, U, V, step, scale, hU, hV, bU, bV, order, pos, inc, small, gap, miss⟩ :=
    compactDyadic_57_reduction hr hu hv nine hi lo bu bv ord lt bad
  let R : ℚ := 16*2^106/(5*(k : ℚ))
  let T : ℚ := R+3081006/(k : ℚ)
  have bound {z : ℚ} (b : r*|z| ≤ c) : |z| ≤ T :=
    compactDyadic_57_box (R := R) step scale rfl rfl hi b
  have steps : (k : ℚ) = 5 ∨ (k : ℚ) = 7 := by
    rcases step with rfl | rfl <;> decide +kernel
  have hs : MarginState U.2.1 := r57A hU (by simp)
  have ht : MarginState V.2.1 := r57A hV (by simp)
  obtain ⟨bs, bt, su, sv, C, y, Y, X, n, e, nn, quad, cost, fy, fY, bx, bz, fixed, side⟩ :=
    (compactDyadic_57_bridge (a := U.1) (d := U.2.2) (A := V.1) (D := V.2.2)
      (R := R) (T := T) steps scale rfl rfl
      (r57A hU (by simp)) (r57A hU (by simp)) (r57A hV (by simp)) (r57A hV (by simp))
      hs ht (bound bU.1) (bound bU.2.2) (bound bV.1) (bound bV.2.2)
      (bound bU.2.1) (bound bV.2.1) inc order.1 order.2.2 small gap).2 pos
  let x := (X : ℚ)/2^106
  let z := ((X : ℚ)+n)/2^106
  have sides :
      (e = -1 ∨ e = 1) ∧
      ((e = -1 ∧ U.1 = x ∧ U.2.2 = y) ∨ (e = 1 ∧ U.1 = y ∧ U.2.2 = x)) ∧
      ((e = -1 ∧ V.1 = z ∧ V.2.2 = Y) ∨ (e = 1 ∧ V.1 = Y ∧ V.2.2 = z)) := by
    rcases side with ⟨he, a, d, A, D⟩ | ⟨he, a, d, A, D⟩
    · exact ⟨.inl he, .inl ⟨he, a, d⟩, .inl ⟨he, A, D⟩⟩
    · exact ⟨.inr he, .inr ⟨he, a, d⟩, .inr ⟨he, A, D⟩⟩
  obtain ⟨sign, left, right⟩ := sides
  obtain ⟨hy, sy⟩ := r57D hU su left
  obtain ⟨hY, sY⟩ := r57D hV sv right
  obtain ⟨M, P, mesh, unit⟩ :
      ∃ M P : ℤ, ((k = 5 ∧ M = 1) ∨ (k = 7 ∧ M = 2)) ∧ M*P = 2^106 := by
    rcases step with rfl | rfl
    · exact ⟨1, 2^106, by decide +kernel⟩
    · exact ⟨2, 2^105, by decide +kernel⟩
  obtain ⟨ds, dt, h, j, Z, A, β, G, hp, bot, top, tiny, price, ha, hb, poly, dvd, exactGap⟩ :=
    compactDyadic_57_data (u := U) (v := V) (R := R) mesh unit scale rfl hs ht hy hY inc
      bs bt (r57C fy) (r57C fY) su sv bx quad cost fixed side
  have cap : c ≤ 13/32 := hi.le.trans (by decide +kernel)
  have first := compactDyadic_57_end (a := U.1) (b := U.2.1) (d := U.2.2) (e := e)
    step scale (R := R) rfl hU (guard_widen bU cap) (r57B step bs) fy bx sy ds left
  have last := compactDyadic_57_end (a := V.1) (b := V.2.1) (d := V.2.2) (e := e)
    step scale (R := R) rfl hV (guard_widen bV cap) (r57B step bt) fY bz sY dt right
  exact miss (compactDyadic_57_localized
    (w := if k = 7 ∧ e = 1 then 1/2^323 else 1/2^322)
    mesh unit sign hp nn bot top tiny price ha hb poly dvd exactGap first last)

theorem compactDyadic_427_through_range {p : ℕ} (hp : 427 ≤ p) {c : ℚ}
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ)) :
    compactDyadicAgrees p c := by
  rcases hp.lt_or_eq with high | rfl
  · exact compactDyadic_428_through_range (Nat.succ_le_of_lt high) hi
  intro w hw
  by_cases three : w.lam = first428Step
  · exact compactDyadic_three427_verdict le_rfl hi hw three
  by_cases nine : w.lam = 9/2^109
  · exact compactDyadic_next_nine_verdict (hi.le.trans (by decide +kernel)) hw nine
  apply Bool.eq_iff_iff.mpr
  simp only [checkRounded, check, decide_eq_true_iff]
  refine and_congr_right fun pos => and_congr_right fun bu =>
    and_congr_right fun bv => and_congr_right fun ord => ?_
  rcases le_or_gt w.lam (2/2^109) with small | large
  · have boxU := highVerdict_box hw.2.1 pos small
    have boxV := highVerdict_box hw.2.2 pos small
    obtain ⟨_, roundedFalse, exactFalse⟩ :=
      compactDyadic_true_verdict_214 (p := 427) (w := w) (by decide) le_rfl hw.2.1 hw.2.2
    rw [checkRounded, decide_eq_false_iff_not] at roundedFalse
    rw [check, decide_eq_false_iff_not] at exactFalse
    exact iff_of_false
      (fun drop => roundedFalse ⟨pos, boxU, boxV, ord, drop⟩)
      (fun drop => exactFalse ⟨pos, boxU, boxV, ord, drop⟩)
  rcases ord.2.1.eq_or_lt with same | lt
  · exact iff_of_false
      (not_lt_of_ge (compactDyadic_outer_mono (p := 427) (by decide) hw.2.1 hw.2.2 pos ord same))
      (not_lt_of_ge (exact_outer_mono pos ord same))
  exact r57Wide hw.1 hw.2.1 hw.2.2 nine hi ((highArithStep hw.1 large).resolve_left three)
    bu bv ord lt

theorem compactDyadic_427_range_seven {p : ℕ} (hp : 427 ≤ p) :
    compactDyadicAgrees p (first428E + 15/2^110) :=
  compactDyadic_427_through_range hp (by decide +kernel)

theorem compactDyadic_427_range_five {p : ℕ} (hp : 427 ≤ p) :
    compactDyadicAgrees p (first428E + 8/2^109) :=
  compactDyadic_427_through_range hp (by decide +kernel)

theorem compactDyadic_427_range_last {p : ℕ} (hp : 427 ≤ p) :
    compactDyadicAgrees p (first428Step * (↑(first428Lower + 1027000 : ℕ) : ℚ)) :=
  compactDyadic_427_through_range hp (by decide +kernel)

theorem compactDyadic_427_range_cutoff {c : ℚ}
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ)) :
    427 ∈ compactDyadicCutoffs c :=
  ⟨by decide, fun _ hp => compactDyadic_427_through_range hp hi⟩

theorem compactDyadic_427_range_mem {c : ℚ}
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ)) :
    427 ∈ compactDyadicPrecisions c :=
  ⟨by decide, compactDyadic_427_through_range le_rfl hi⟩

theorem compactDyadic_427_range_bracket {c : ℚ} (lo : compactMissB ≤ c)
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ)) :
    ∃ p : ℕ, IsLeast (compactDyadicPrecisions c) p ∧ 235 ≤ p ∧ p ≤ 427 := by
  have half : first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ) ≤ 1/2 := by decide +kernel
  obtain ⟨p, least, lower, _⟩ := compactDyadic_high_bracket lo (hi.le.trans half)
  exact ⟨p, least, lower, least.2 (compactDyadic_427_range_mem hi)⟩

theorem compactDyadic_427_range_asym_bracket {c : ℚ} (lo : asymmetricGuard ≤ c)
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ)) :
    ∃ p : ℕ, IsLeast (compactDyadicPrecisions c) p ∧ 320 ≤ p ∧ p ≤ 427 := by
  have half : first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ) ≤ 1/2 := by decide +kernel
  obtain ⟨p, least, lower, _⟩ := compactDyadic_asymmetric_bracket lo (hi.le.trans half)
  exact ⟨p, least, lower, least.2 (compactDyadic_427_range_mem hi)⟩

end NumSpec.Edge
