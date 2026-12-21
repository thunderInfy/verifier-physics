namespace NumSpec.Edge

/-- The indicated grid point is the least failing guard among all rationals. -/
def FirstRange424 (p m : ℕ) : Prop :=
  IsLeast {c : ℚ | ¬ compactDyadicAgrees p c} ((m : ℚ)/2^114)

private theorem r424FirstMono : StrictMono (fun m : ℕ => (m : ℚ)/2^114) :=
  fun _ _ lt => div_lt_div_of_pos_right (Nat.cast_lt.mpr lt) (by positivity)

private theorem r424FirstScale (n : ℕ) :
    (↑(96*n : ℕ) : ℚ)/2^114 = first428Step*n := by
  rw [Nat.cast_mul, ← div_mul_eq_mul_div]
  exact congrArg (· * (n : ℚ)) (by decide +kernel : (↑(96 : ℕ) : ℚ)/2^114 = first428Step)

theorem compactDyadic_424_first_iff {p : ℕ} (pl : 424 ≤ p) (pu : p ≤ 426) :
    (∀ c : ℚ, c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ) →
      compactDyadicAgrees p c) ↔
    ∃ m : ℕ, FirstRange424 p m ∧ 96*(first428Lower+1027001) ≤ m ∧
      (m : ℚ)/2^114 ≤ movingLowB := by
  classical
  constructor
  · intro below
    let upper := 32*259614842926741381501786269021330
    have endpoint : (upper : ℚ)/2^114 = movingLowB := by decide +kernel
    have miss : ¬ compactDyadicAgrees p ((upper : ℚ)/2^114) := by
      rw [endpoint]
      obtain ⟨w, hw, hit, fail⟩ := compactDyadic_low_miss pl pu movingLowB le_rfl
      exact fun agree => Bool.false_ne_true (fail.symm.trans ((agree w hw).trans hit))
    have bad : ∃ i : ℕ, ¬ compactDyadicAgrees p ((i : ℚ)/2^114) := ⟨upper, miss⟩
    let m := Nat.find bad
    have hm : ¬ compactDyadicAgrees p ((m : ℚ)/2^114) := Nat.find_spec bad
    have hi : (m : ℚ)/2^114 ≤ movingLowB :=
      (r424FirstMono.monotone (Nat.find_min' bad miss)).trans endpoint.le
    have lo : 96*(first428Lower+1027001) ≤ m := by
      apply le_of_not_gt
      intro lt
      exact hm (below _ ((r424FirstMono lt).trans_eq (r424FirstScale _)))
    refine ⟨m, ⟨hm, ?_⟩, lo, hi⟩
    -- A smaller rational failure would shrink to a smaller failing grid point.
    intro c fail
    change ¬ compactDyadicAgrees p c at fail
    by_contra! lt
    have lower : 2/5 ≤ c := le_trans (by decide +kernel) (le_of_not_gt (mt (below c) fail))
    unfold compactDyadicAgrees at fail
    push Not at fail
    obtain ⟨w, hw, diff⟩ := fail
    obtain ⟨_, i, _, _, _, _, le, persist⟩ :=
      compactDyadic_424_grid pl lower (lt.le.trans hi) hw diff
    have mi : m ≤ i := Nat.find_min' bad (fun agree => persist _ le_rfl (agree w hw))
    exact lt.not_ge ((r424FirstMono.monotone mi).trans le)
  · rintro ⟨m, h, lo, _⟩ c lt
    by_contra fail
    rw [← r424FirstScale] at lt
    exact lt.not_ge ((r424FirstMono.monotone lo).trans (h.2 fail))

theorem FirstRange424.witness {p m : ℕ} (h : FirstRange424 p m) (pl : 424 ≤ p)
    (lo : 2/5 ≤ (m : ℚ)/2^114) (hi : (m : ℚ)/2^114 ≤ movingLowB) :
    ∃ (w : Witness) (k : ℕ), CompactDyadicWitness w ∧ 3 ≤ k ∧ k ≤ 102 ∧
      w.lam = (k : ℚ)/2^109 ∧ k ∣ m ∧
      ∀ c : ℚ, (m : ℚ)/2^114 ≤ c →
        checkRounded p ⟨Paper.localFlux,c⟩ w ≠ check ⟨Paper.localFlux,c⟩ w := by
  have bad : ¬ compactDyadicAgrees p ((m : ℚ)/2^114) := h.1
  unfold compactDyadicAgrees at bad
  push Not at bad
  obtain ⟨w, hw, diff⟩ := bad
  obtain ⟨k, i, kl, ku, step, dvd, le, persist⟩ := compactDyadic_424_grid pl lo hi hw diff
  have ge : (m : ℚ)/2^114 ≤ (i : ℚ)/2^114 :=
    h.2 (fun agree => persist _ le_rfl (agree w hw))
  have eq : i = m := r424FirstMono.injective (le_antisymm le ge)
  subst i
  exact ⟨w, k, hw, kl, ku, step, dvd, persist⟩

theorem FirstRange424.agree_iff {p m : ℕ} (h : FirstRange424 p m) (c : ℚ) :
    compactDyadicAgrees p c ↔ c < (m : ℚ)/2^114 := by
  constructor
  · intro agree
    apply lt_of_not_ge
    intro le
    apply h.1
    intro w hw
    by_contra diff
    have same := agree w hw
    rw [Bool.eq_iff_iff] at diff same
    simp only [checkRounded, check, decide_eq_true_iff] at diff same
    obtain ⟨_, rest⟩ := threeLocAnd diff
    obtain ⟨bu, rest⟩ := threeLocAnd rest
    obtain ⟨bv, _⟩ := threeLocAnd rest
    rw [iff_of_true bu (guard_widen bu le), iff_of_true bv (guard_widen bv le)] at diff
    exact diff same
  · intro lt
    by_contra fail
    exact lt.not_ge (h.2 fail)

end NumSpec.Edge
