namespace NumSpec.Edge

private def crossRoundGrid (w x : ℚ) : ℚ :=
  (nearestEvenInt (x / w) : ℚ) * w

private theorem crossRoundError {w : ℚ} (hw : 0 < w) (x : ℚ) :
    |x - crossRoundGrid w x| ≤ w/2 := by
  calc
    _ = |(x / w - nearestEvenInt (x / w)) * w| := by
      rw [sub_mul, div_mul_cancel₀ _ hw.ne']
      rfl
    _ ≤ 1/2 * w := by
      rw [abs_mul, abs_of_pos hw]
      exact mul_le_mul_of_nonneg_right (nearestEvenInt_error _) hw.le
    _ = w/2 := by ring

/-- Shifting by an even number of grid steps preserves midpoint parity. -/
private theorem crossRoundShift {b w : ℚ} (hw : 0 < w)
    (even : ∃ n : ℤ, b / w = 2 * (n : ℚ)) (c : ℚ) :
    b - crossRoundGrid w c = crossRoundGrid w (b - c) := by
  obtain ⟨n, hn⟩ := even
  have hb := (div_eq_iff hw.ne').mp hn
  unfold crossRoundGrid
  rw [sub_div, hn, sub_eq_neg_add (2 * (n : ℚ)), nearestEvenInt_add_even,
    nearestEvenInt_neg, Int.cast_add, Int.cast_neg, Int.cast_mul, Int.cast_ofNat, hb]
  ring

private theorem crossRoundBinade {x : ℚ} (lo : 2^105 < |x|) (hi : |x| < 2^106) :
    RN 428 x = crossRoundGrid (1/2^322) x := by
  have nz := abs_pos.mp (lt_trans (by decide +kernel : (0 : ℚ) < 2^105) lo)
  have e := binaryExponent_eq x nz 105 (by exact_mod_cast lo.le) (by norm_cast)
  have w : (2 : ℚ)^((105 : ℤ) + 1 - (428 : ℕ)) = 1/2^322 := by decide +kernel
  simp only [RN, if_neg nz, e, w, crossRoundGrid]

/-- A carry to either signed power of two is still exact at scale 322. -/
private theorem crossRoundStable {x : ℚ} (hi : |x| < 2^106) :
    RN 428 (crossRoundGrid (1/2^322) x) = crossRoundGrid (1/2^322) x := by
  have mono : Monotone (crossRoundGrid (1/2^322)) :=
    roundGrid_mono (by decide +kernel)
  have size : |crossRoundGrid (1/2^322) x| ≤ 2^106 := by
    obtain ⟨l, u⟩ := abs_le.mp hi.le
    exact abs_le.mpr ⟨le_trans (by decide +kernel) (mono l), (mono u).trans (by decide +kernel)⟩
  apply penultimateArithFixed (k := 322) (by decide) (by decide) size
  refine ⟨nearestEvenInt (x / (1/2^322)), ?_⟩
  rw [crossRoundGrid, mul_assoc, show (1 : ℚ)/2^322 * 2^322 = 1 by decide +kernel, mul_one]

private theorem crossRoundGap {k : ℕ} {x y : ℚ}
    (gx : ∃ n : ℤ, x * 2^k = (n : ℚ)) (gy : ∃ n : ℤ, y * 2^k = (n : ℚ))
    (lt : x < y) : 1/2^k ≤ y - x := by
  obtain ⟨m, hm⟩ := gx
  obtain ⟨n, hn⟩ := gy
  have pos : (0 : ℚ) < 2^k := by positivity
  have strict := mul_lt_mul_of_pos_right lt pos
  rw [hm, hn] at strict
  rw [div_le_iff₀ pos, sub_mul, hm, hn, le_sub_iff_add_le']
  exact_mod_cast Int.add_one_le_of_lt (Int.cast_lt.mp strict)

/-- With only one moving endpoint, the half-step error cannot reverse a positive gap. -/
private theorem crossRoundSplit {x y w : ℚ} {A B : Prop} [Decidable A] [Decidable B]
    (hw : 0 < w) (ord : x ≤ y) (sep : x < y → w/2 ≤ y - x)
    (drop : (if B then y else crossRoundGrid w y) < (if A then x else crossRoundGrid w x)) :
    x = y ∧ (A ↔ ¬ B) := by
  have mono : Monotone (crossRoundGrid w) := roundGrid_mono hw
  split_ifs at drop with hb ha ha
  · exact (not_lt_of_ge ord drop).elim
  · refine ⟨ord.eq_or_lt.resolve_right ?_, by simp [ha, hb]⟩
    intro lt
    linarith only [drop, sep lt, (abs_le.mp (crossRoundError hw x)).1]
  · refine ⟨ord.eq_or_lt.resolve_right ?_, by simp [ha, hb]⟩
    intro lt
    linarith only [drop, sep lt, (abs_le.mp (crossRoundError hw y)).2]
  · exact (not_lt_of_ge (mono ord) drop).elim

private theorem crossRoundSize {r : ℚ} {u : Triple ℚ}
    (step : r = 3/2^109) (box : inBox r (21/50) u) :
    |r * (eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux)| < 2^106 := by
  let S : ℚ := 28*2^106/25
  have pos : 0 < r := step.symm ▸ (by decide +kernel : (0 : ℚ) < 3/2^109)
  have bound {x : ℚ} (h : r * |x| ≤ 21/50) : |x| ≤ S := by
    apply le_of_mul_le_mul_left _ pos
    exact h.trans (by rw [step]; decide +kernel)
  rw [abs_mul, abs_of_pos pos]
  have diff := highArithDiff (bound box.1) (bound box.2.1) (bound box.2.2)
  exact (mul_le_mul_of_nonneg_left diff pos.le).trans_lt (by rw [step]; decide +kernel)

private theorem crossRoundEndpoint {r : ℚ} {u : Triple ℚ}
    (step : r = 3/2^109) (hu : CompactDyadicStates u) (box : inBox r (21/50) u) :
    let x := H Paper.localFlux r u
    (∃ n : ℤ, x * 2^323 = (n : ℚ)) ∧
    HRounded 428 Paper.localFlux r u =
      RN 428 (if |u.2.1 - x| ≤ 2^105 then x else crossRoundGrid (1/2^322) x) := by
  let c := r * (eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux)
  have sr : DyadicBound 109 0 r := by
    rw [step]
    exact ⟨by decide +kernel, 3, by decide +kernel⟩
  have grid : DyadicBound 323 214 c := sr.mul (penultimateArithDiff hu).2.2
  have center := (dyadic_state_bounds hu).2.1
  refine ⟨((center.widen (by decide : 106 ≤ 323) (by decide : 107 ≤ 214)).sub grid).2, ?_⟩
  obtain ⟨right, left, diff⟩ := compactDyadic_penultimate_faces hu
  simp only [HRounded, right, left, diff]
  change RN 428 (u.2.1 - RN 428 c) = RN 428
    (if |u.2.1 - (u.2.1 - c)| ≤ 2^105 then u.2.1 - c else crossRoundGrid _ (u.2.1 - c))
  rw [sub_sub_cancel]
  split
  · next small => rw [penultimateArithFixed (by decide) (by decide) small grid.2]
  · next large =>
    have even : ∃ n : ℤ, u.2.1 / (1/2^322) = 2 * (n : ℚ) := by
      obtain ⟨n, hn⟩ := (center.widen (by decide : 106 ≤ 321) le_rfl).2
      refine ⟨n, ?_⟩
      rw [one_div, div_inv_eq_mul, ← hn, mul_left_comm,
        show (2 : ℚ)*2^321 = 2^322 by decide +kernel]
    rw [crossRoundBinade (lt_of_not_ge large) (crossRoundSize step box),
      crossRoundShift (by decide +kernel) even]

/-- A rounded drop against exact weak order requires a tie across correction spacings. -/
theorem compactDyadic_cross_round {r : ℚ} {u v : Triple ℚ}
    (step : r = 3/2^109) (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (bu : inBox r (21/50) u) (bv : inBox r (21/50) v)
    (ordH : H Paper.localFlux r u ≤ H Paper.localFlux r v)
    (drop : HRounded 428 Paper.localFlux r v < HRounded 428 Paper.localFlux r u) :
    let f := Paper.localFlux
    H f r u = H f r v ∧
    ((|u.2.1 - H f r u| ≤ 2^105) ↔ ¬ (|v.2.1 - H f r v| ≤ 2^105)) ∧
    ¬ (2^105 < |H f r u| ∧ |H f r u| < 2^106) := by
  obtain ⟨gu, ru⟩ := crossRoundEndpoint step hu bu
  obtain ⟨gv, rv⟩ := crossRoundEndpoint step hv bv
  rw [ru, rv] at drop
  have pre := lt_of_not_ge fun h => (not_lt_of_ge (RN_monotone 428 (by decide) h)) drop
  have sep := crossRoundGap gu gv
  rw [show (1 : ℚ)/2^323 = (1/2^322)/2 by decide +kernel] at sep
  obtain ⟨tie, split⟩ := crossRoundSplit (by decide +kernel) ordH sep pre
  refine ⟨tie, split, ?_⟩
  rintro ⟨lo, hi⟩
  rw [← tie] at drop
  split_ifs at drop <;>
    simp only [crossRoundBinade lo hi, crossRoundStable hi, lt_self_iff_false] at drop

end NumSpec.Edge
