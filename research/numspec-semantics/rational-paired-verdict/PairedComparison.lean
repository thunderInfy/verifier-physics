namespace NumSpec.Edge

private theorem pairedCmp_field {u : Triple ℚ} {T : ℚ} (hu : CompactDyadicStates u)
    {x : ℚ} (mem : x ∈ [u.1,u.2.1,u.2.2])
    (bound : first428Step * |x| ≤ first428Step*T) :
    MarginState x ∧ |x| ≤ T :=
  ⟨⟨(hu.1 x mem).1, (hu.1 x mem).2, hu.2 x mem⟩,
    le_of_mul_le_mul_left bound (by decide +kernel : 0 < first428Step)⟩

private theorem pairedCmp_end {a b d x y T K : ℚ}
    (hk : K = 305989458170013) (htop : T = (first428Lower : ℚ)+K)
    (hu : CompactDyadicStates (a,b,d))
    (bu : inBox first428Step (first428Step*T) (a,b,d))
    (low : (first428Lower : ℚ)-K < b) (my : MarginState y)
    (small : |x| < 5/2) (far : y < -T+7*K) (speed : |y| ≤ b)
    (side : (a = x ∧ d = y) ∨ (a = y ∧ d = x)) :
    HRounded 427 Paper.localFlux first428Step (a,b,d) =
      HRounded 428 Paper.localFlux first428Step (a,b,d) := by
  subst T K
  let B : ℚ := 2^106
  obtain ⟨mb, bound⟩ := pairedCmp_field hu (x := b) (by simp) bu.2.1
  have lo : 1066*B/1000 ≤ b := le_trans (by decide +kernel) low.le
  have hi : b ≤ 1067*B/1000 := (le_abs_self b).trans (bound.trans (by decide +kernel))
  have fy : 1066*B/1000 ≤ -y := le_trans (by decide +kernel) (neg_le_neg far.le)
  have big : 10^32/2 < 1066*B/1000 := by decide +kernel
  have ib := three427Geom_int mb (big.trans_le (lo.trans (le_abs_self b)))
  have iy := three427Geom_int my (big.trans_le (fy.trans (neg_le_abs y)))
  refine compactDyadic_paired_endpoint (B := B) rfl hu ib iy ⟨lo, hi⟩
    ⟨fy, (neg_le_abs y).trans (speed.trans hi)⟩ (small.le.trans (by decide +kernel)) speed side ?_ ?_
  · obtain ⟨right, left, diff⟩ := compactDyadic_paired_faces hu bu
    rw [right, left, diff]
  · obtain ⟨right, left, diff⟩ := compactDyadic_penultimate_faces hu
    rw [right, left, diff]

-- With the neighbors frozen at either endpoint, a mismatch forces negative centers.
private theorem pairedCmp_forward {a b d s t T K : ℚ}
    (hk : K = 305989458170013) (htop : T = (first428Lower : ℚ)+K)
    (hu : CompactDyadicStates (a,b,d))
    (bu : inBox first428Step (first428Step*T) (a,b,d))
    (hs : MarginState s ∧ |s| ≤ T) (ht : MarginState t ∧ |t| ≤ T)
    (lt : s < t) (side : b = s ∨ b = t)
    (gap : H Paper.localFlux first428Step (a,t,d) - H Paper.localFlux first428Step (a,s,d) ≤ 64/2^323)
    (ne : HRounded 427 Paper.localFlux first428Step (a,b,d) ≠
      HRounded 428 Paper.localFlux first428Step (a,b,d)) : t < 0 := by
  have box : inBox first428Step (first428Step*((first428Lower : ℚ)+305989458170013)) (a,b,d) :=
    by rwa [htop, hk] at bu
  have small : |a| < 5/2 ∨ |s| < 5/2 ∨ |t| < 5/2 ∨ |d| < 5/2 := by
    by_cases eq : HRounded 427 Paper.localFlux first428Step (a,b,d) =
        H Paper.localFlux first428Step (a,b,d)
    · have step : CompactDyadicStep first428Step :=
        ⟨by decide +kernel, by decide +kernel, 109, by decide +kernel⟩
      have changed := compactDyadic_penultimate_arithmetic step hu (by decide +kernel)
        (guard_widen box (by decide +kernel)) (fun h => ne (eq.trans h.symm))
      have widen : (5 : ℚ)/4 ≤ 5/2 := by decide +kernel
      rcases changed.2.1 with l | r
      · exact .inl (l.trans_le widen)
      · exact .inr (.inr (.inr (r.trans_le widen)))
    rcases (compactDyadic_paired_arith hu box).2 eq with l | c | r
    · exact .inl l
    · rcases side with rfl | rfl
      · exact .inr (.inl c)
      · exact .inr (.inr (.inl c))
    · exact .inr (.inr (.inr r))
  have ha := pairedCmp_field hu (x := a) (by simp) bu.1
  have hd := pairedCmp_field hu (x := d) (by simp) bu.2.2
  rcases compactDyadic_paired_sign hk htop hs.1 ht.1 ha.2 hd.2 hs.2 ht.2 lt small gap with pos | neg
  · obtain ⟨low, near⟩ := compactDyadic_paired_centers hk htop ha.1 hd.1 hs.1 ht.1
      ha.2 hd.2 hs.2 ht.2 lt small gap pos
    have sb : s ≤ b := side.elim (fun h => h.ge) (fun h => lt.le.trans h.ge)
    exfalso
    apply ne
    rcases near with ⟨l, far, speed⟩ | ⟨r, far, speed⟩
    · exact pairedCmp_end hk htop hu bu (low.trans_le sb) hd.1 l far (speed.trans sb)
        (.inl ⟨rfl, rfl⟩)
    · exact pairedCmp_end hk htop hu bu (low.trans_le sb) ha.1 r far (speed.trans sb)
        (.inr ⟨rfl, rfl⟩)
  · exact neg

private theorem pairedCmp_frozen {a b d s t : ℚ}
    (hu : CompactDyadicStates (a,b,d))
    (bu : inBox first428Step (first428Step*((first428Lower : ℚ)+305989458170013)) (a,b,d))
    (hs : MarginState s ∧ |s| ≤ (first428Lower : ℚ)+305989458170013)
    (ht : MarginState t ∧ |t| ≤ (first428Lower : ℚ)+305989458170013)
    (lt : s < t) (side : b = s ∨ b = t)
    (gap : H Paper.localFlux first428Step (a,t,d) - H Paper.localFlux first428Step (a,s,d) ≤ 64/2^323) :
    HRounded 427 Paper.localFlux first428Step (a,b,d) =
      HRounded 428 Paper.localFlux first428Step (a,b,d) := by
  by_contra ne
  let K : ℚ := 305989458170013
  let T := (first428Lower : ℚ)+K
  have neg := pairedCmp_forward (K := K) (T := T) rfl rfl hu bu hs ht lt side gap ne
  have flip : CompactDyadicStates (-d,-b,-a) := by
    obtain ⟨hc, hd⟩ := hu
    simp [CompactDyadicStates, CompactStates, DyadicField] at hc hd ⊢
    exact ⟨⟨hc.2.2, hc.2.1, hc.1⟩, hd.2.2, hd.2.1, hd.1⟩
  have box : inBox first428Step (first428Step*T) (-d,-b,-a) := by
    simp only [inBox, abs_neg]
    exact ⟨bu.2.2, bu.2.1, bu.1⟩
  have rev {x : ℚ} (hx : MarginState x ∧ |x| ≤ T) : MarginState (-x) ∧ |-x| ≤ T := by
    simpa [MarginState, DyadicField] using hx
  have reflect : HRounded 428 Paper.localFlux first428Step (-d,-b,-a) =
      -HRounded 428 Paper.localFlux first428Step (a,b,d) := by
    change RN 428 (-b - center214J 428 first428Step (-d) (-b) (-a)) = _
    rw [verdict214_reflect (by decide), neg_sub_neg, ← neg_sub b, (RN_roundLaw 428 (by decide)).1]
    rfl
  apply (neg_pos.mpr (lt.trans neg)).not_gt
  apply pairedCmp_forward (K := K) (T := T) rfl rfl flip box (rev ht) (rev hs) (neg_lt_neg lt)
    (side.symm.imp (congrArg Neg.neg) (congrArg Neg.neg))
  · rw [highGeom_reflect first428Step (a,s,d), highGeom_reflect first428Step (a,t,d), neg_sub_neg]
    exact gap
  · rw [compactDyadic_paired_reflect hu bu, reflect, ne_eq, neg_inj]
    exact ne

/-- Freeze each pair of neighbors separately. Both center increments are bounded
by the same one-sided gap since the exact update is monotone in the neighbors. -/
theorem compactDyadic_paired_gap {u v : Triple ℚ}
    (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (bu : inBox first428Step (first428Step*((first428Lower : ℚ)+305989458170013)) u)
    (bv : inBox first428Step (first428Step*((first428Lower : ℚ)+305989458170013)) v)
    (ord : ordered u v) (lt : u.2.1 < v.2.1)
    (gap : H Paper.localFlux first428Step v - H Paper.localFlux first428Step u ≤ 64/2^323) :
    HRounded 427 Paper.localFlux first428Step u = HRounded 428 Paper.localFlux first428Step u ∧
    HRounded 427 Paper.localFlux first428Step v = HRounded 428 Paper.localFlux first428Step v := by
  have hs := pairedCmp_field hu (x := u.2.1) (by simp) bu.2.1
  have ht := pairedCmp_field hv (x := v.2.1) (by simp) bv.2.1
  have pos : 0 < first428Step := by decide +kernel
  exact ⟨pairedCmp_frozen hu bu hs ht lt (.inl rfl)
      ((sub_le_sub (highGeom_outer pos ord.1 ord.2.2) le_rfl).trans gap),
    pairedCmp_frozen hv bv hs ht lt (.inr rfl)
      ((sub_le_sub le_rfl (highGeom_outer pos ord.1 ord.2.2)).trans gap)⟩

/-- At step three, either rounded drop puts both endpoints within the scope
of the comparison, even when the exact update has a tie. -/
theorem compactDyadic_paired_check {c : ℚ}
    (hi : c ≤ first428Step*((first428Lower : ℚ)+305989458170013))
    {w : Witness} (hw : CompactDyadicWitness w) (step : w.lam = first428Step) :
    checkRounded 427 ⟨Paper.localFlux,c⟩ w = checkRounded 428 ⟨Paper.localFlux,c⟩ w := by
  apply Bool.eq_iff_iff.mpr
  simp only [checkRounded, decide_eq_true_iff]
  refine and_congr_right fun pos => and_congr_right fun bu =>
    and_congr_right fun bv => and_congr_right fun ord => ?_
  rcases ord.2.1.eq_or_lt with same | lt
  · exact iff_of_false
      (not_lt_of_ge (compactDyadic_outer_mono (p := 427) (by decide) hw.2.1 hw.2.2 pos ord same))
      (not_lt_of_ge (compactDyadic_outer_mono (p := 428) (by decide) hw.2.1 hw.2.2 pos ord same))
  rw [step] at bu bv ⊢
  have left := guard_widen bu hi
  have right := guard_widen bv hi
  by_contra bad
  have gap : H Paper.localFlux first428Step w.v - H Paper.localFlux first428Step w.u ≤ 64/2^323 := by
    have nn : (0 : ℚ) ≤ 64/2^323 := by decide +kernel
    rcases lt_or_ge (H Paper.localFlux first428Step w.v) (H Paper.localFlux first428Step w.u)
      with drop | rise
    · exact (sub_nonpos.mpr drop.le).trans nn
    by_cases hit : HRounded 427 Paper.localFlux first428Step w.v <
        HRounded 427 Paper.localFlux first428Step w.u
    · have close := threeLocGap (compactDyadic_paired_arith hw.2.1 left).1
        (compactDyadic_paired_arith hw.2.2 right).1 (fun h => rise.not_gt (h.mp hit))
      rw [abs_sub_comm] at close
      exact (abs_le.mp close).2.trans (by decide +kernel)
    have hit' : HRounded 428 Paper.localFlux first428Step w.v <
        HRounded 428 Paper.localFlux first428Step w.u :=
      by_contradiction fun miss => bad (iff_of_false hit miss)
    -- Against weak exact order, a 428-bit drop requires an exact tie.
    have tie := (compactDyadic_cross_round (r := first428Step) rfl hw.2.1 hw.2.2
      (guard_widen left (by decide +kernel)) (guard_widen right (by decide +kernel)) rise hit').1
    exact (sub_nonpos.mpr tie.ge).trans nn
  obtain ⟨u, v⟩ := compactDyadic_paired_gap hw.2.1 hw.2.2 left right ord lt gap
  exact bad (by rw [u, v])

end NumSpec.Edge
