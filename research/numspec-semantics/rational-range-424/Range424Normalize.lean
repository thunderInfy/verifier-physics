namespace NumSpec.Edge

private theorem r424NormSign {k : ℤ} {r c : ℚ} {u v : Triple ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 102) (scale : r = (k : ℚ)/2^109)
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ))
    (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (bu : inBox r c u) (bv : inBox r c v) (ord : ordered u v) (lt : u.2.1 < v.2.1)
    (small : |u.1| < 5 ∨ |u.2.1| < 5 ∨ |u.2.2| < 5 ∨
      |v.1| < 5 ∨ |v.2.1| < 5 ∨ |v.2.2| < 5)
    (gap : H Paper.localFlux r v - H Paper.localFlux r u ≤ 1/2^299) :
    0 < u.2.1 ∨ v.2.1 < 0 := by
  let R : ℚ := 16*2^106/(5*(k : ℚ))
  let T : ℚ := R+3081006/(k : ℚ)
  have bound {x : ℚ} (b : r*|x| ≤ c) : |x| ≤ T :=
    compactDyadic_424_box (R := R) kl scale rfl rfl hi b
  exact (compactDyadic_424_bridge (a := u.1) (d := u.2.2) (A := v.1) (D := v.2.2)
    (s := u.2.1) (t := v.2.1) (k := (k : ℚ)) (R := R) (T := T)
    (by exact_mod_cast kl) (by exact_mod_cast ku) scale rfl rfl
    (r57A hu (by simp)) (r57A hu (by simp)) (r57A hv (by simp)) (r57A hv (by simp))
    (r57A hu (by simp)) (r57A hv (by simp))
    (bound bu.1) (bound bu.2.2) (bound bv.1) (bound bv.2.2) (bound bu.2.1) (bound bv.2.1)
    lt ord.1 ord.2.2 small gap).1

private theorem r424NormFlip {r c : ℚ} {z : Triple ℚ}
    (hz : CompactDyadicStates z) (bz : inBox r c z) :
    CompactDyadicStates (-z.2.2,-z.2.1,-z.1) ∧ inBox r c (-z.2.2,-z.2.1,-z.1) := by
  obtain ⟨hc, hd⟩ := hz
  simp [CompactDyadicStates, CompactStates, DyadicField, inBox] at hc hd bz ⊢
  exact ⟨⟨⟨hc.2.2, hc.2.1, hc.1⟩, hd.2.2, hd.2.1, hd.1⟩, bz.2.2, bz.2.1, bz.1⟩

/-- Normalize a disagreement to increasing positive centers, preserving both signed gaps. -/
theorem compactDyadic_424_normalize {p : ℕ} (hp : 424 ≤ p) {c : ℚ}
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ))
    {w : Witness} (hw : CompactDyadicWitness w)
    (bad : checkRounded p ⟨Paper.localFlux,c⟩ w ≠ check ⟨Paper.localFlux,c⟩ w) :
    ∃ (k : ℤ) (u v : Triple ℚ),
      3 ≤ k ∧ k ≤ 102 ∧ w.lam = (k : ℚ)/2^109 ∧
      CompactDyadicStates u ∧ CompactDyadicStates v ∧
      inBox w.lam c u ∧ inBox w.lam c v ∧ ordered u v ∧
      0 < u.2.1 ∧ u.2.1 < v.2.1 ∧
      (|u.1| < 5 ∨ |u.2.1| < 5 ∨ |u.2.2| < 5 ∨
       |v.1| < 5 ∨ |v.2.1| < 5 ∨ |v.2.2| < 5) ∧
      |H Paper.localFlux w.lam v - H Paper.localFlux w.lam u| ≤ 1/2^299 ∧
      (HRounded p Paper.localFlux w.lam v - HRounded p Paper.localFlux w.lam u =
        HRounded p Paper.localFlux w.lam w.v - HRounded p Paper.localFlux w.lam w.u) ∧
      (H Paper.localFlux w.lam v - H Paper.localFlux w.lam u =
        H Paper.localFlux w.lam w.v - H Paper.localFlux w.lam w.u) ∧
      ¬ (HRounded p Paper.localFlux w.lam v < HRounded p Paper.localFlux w.lam u ↔
        H Paper.localFlux w.lam v < H Paper.localFlux w.lam u) := by
  rw [ne_eq, Bool.eq_iff_iff] at bad
  simp only [checkRounded, check, decide_eq_true_iff] at bad
  obtain ⟨pos, h⟩ := threeLocAnd bad
  obtain ⟨bu, h⟩ := threeLocAnd h
  obtain ⟨bv, h⟩ := threeLocAnd h
  obtain ⟨ord, diff⟩ := threeLocAnd h
  obtain ⟨hr, hu, hv⟩ := hw
  have bits : 214 ≤ p := by omega
  have lo : 2/2^109 < w.lam := by
    apply lt_of_not_ge
    intro low
    have boxU := highVerdict_box hu pos low
    have boxV := highVerdict_box hv pos low
    obtain ⟨_, roundedFalse, exactFalse⟩ :=
      compactDyadic_true_verdict_214 (w := w) bits le_rfl hu hv
    rw [checkRounded, decide_eq_false_iff_not] at roundedFalse
    rw [check, decide_eq_false_iff_not] at exactFalse
    exact diff (iff_of_false
      (fun drop => roundedFalse ⟨pos, boxU, boxV, ord, drop⟩)
      (fun drop => exactFalse ⟨pos, boxU, boxV, ord, drop⟩))
  rcases ord.2.1.eq_or_lt with same | lt
  · exact (diff (iff_of_false
      (not_lt_of_ge (compactDyadic_outer_mono bits hu hv pos ord same))
      (not_lt_of_ge (exact_outer_mono pos ord same)))).elim
  have half : c ≤ 1/2 := hi.le.trans (by decide +kernel)
  have gap : |H Paper.localFlux w.lam w.v - H Paper.localFlux w.lam w.u| ≤ 1/2^299 := by
    rw [abs_sub_comm]
    exact (threeLocGap (compactDyadic_424_error hp hu pos (guard_widen bu half))
      (compactDyadic_424_error hp hv pos (guard_widen bv half)) diff).trans (by decide +kernel)
  obtain ⟨⟨k, kl, ku, scale⟩, small⟩ :
      (∃ k : ℤ, 3 ≤ k ∧ k ≤ 102 ∧ w.lam = (k : ℚ)/2^109) ∧
      (|w.u.1| < 5 ∨ |w.u.2.1| < 5 ∨ |w.u.2.2| < 5 ∨
       |w.v.1| < 5 ∨ |w.v.2.1| < 5 ∨ |w.v.2.2| < 5) := by
    by_cases eq : HRounded p Paper.localFlux w.lam w.u = H Paper.localFlux w.lam w.u
    · have ne : HRounded p Paper.localFlux w.lam w.v ≠ H Paper.localFlux w.lam w.v :=
        fun e => diff (by rw [eq, e])
      obtain ⟨steps, field⟩ := compactDyadic_424_localize hp hr hv lo hi bv ne
      exact ⟨steps, .inr (.inr (.inr field))⟩
    · obtain ⟨steps, field⟩ := compactDyadic_424_localize hp hr hu lo hi bu eq
      exact ⟨steps, field.imp_right (Or.imp_right Or.inl)⟩
  rcases r424NormSign kl ku scale hi hu hv bu bv ord lt small (abs_le.mp gap).2 with up | down
  · exact ⟨k, w.u, w.v, kl, ku, scale, hu, hv, bu, bv, ord, up, lt, small, gap, rfl, rfl, diff⟩
  -- Reflection negates both updates. Swapping the endpoints restores each gap's sign.
  obtain ⟨hu', bu'⟩ := r424NormFlip hu bu
  obtain ⟨hv', bv'⟩ := r424NormFlip hv bv
  refine ⟨k, (-w.v.2.2,-w.v.2.1,-w.v.1), (-w.u.2.2,-w.u.2.1,-w.u.1), kl, ku, scale,
    hv', hu', bv', bu', ⟨neg_le_neg ord.2.2, neg_le_neg ord.2.1, neg_le_neg ord.1⟩,
    neg_pos.mpr down, neg_lt_neg lt, ?_, ?_, ?_, ?_, ?_⟩
  · simpa only [abs_neg, or_assoc, or_left_comm, or_comm] using small
  · rwa [highGeom_reflect w.lam w.u, highGeom_reflect w.lam w.v, neg_sub_neg]
  · rw [compactDyadic_424_reflect hp w.lam w.u, compactDyadic_424_reflect hp w.lam w.v,
      neg_sub_neg]
  · rw [highGeom_reflect w.lam w.u, highGeom_reflect w.lam w.v, neg_sub_neg]
  · rw [compactDyadic_424_reflect hp w.lam w.u, compactDyadic_424_reflect hp w.lam w.v,
      highGeom_reflect w.lam w.u, highGeom_reflect w.lam w.v, neg_lt_neg_iff, neg_lt_neg_iff]
    exact diff

end NumSpec.Edge
