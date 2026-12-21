namespace NumSpec.Edge

/-- The first disagreement on the common grid for the three possible steps. -/
def First427 (m : ℕ) : Prop :=
  IsLeast {i : ℕ | ¬ compactDyadicAgrees 427 ((i : ℚ)/2^110)} m

private theorem pairedFirstMono : StrictMono (fun i : ℕ => (i : ℚ)/2^110) :=
  fun _ _ lt => div_lt_div_of_pos_right (Nat.cast_lt.mpr lt) (by positivity)

private theorem pairedFirstScale (n : ℕ) :
    (↑(6*n : ℕ) : ℚ)/2^110 = first428Step*n := by
  rw [Nat.cast_mul, ← div_mul_eq_mul_div]
  exact congrArg (· * (n : ℚ)) (by decide +kernel : (↑(6 : ℕ) : ℚ)/2^110 = first428Step)

private theorem pairedFirstBad {n : ℕ} (f : First428 n) :
    ¬ compactDyadicAgrees 427 ((↑(6*n : ℕ) : ℚ)/2^110) := by
  rw [pairedFirstScale]
  intro agree
  exact (lt_irrefl _) ((f.agree_iff _).mp (compactDyadic_427_implies_428 agree))

theorem compactDyadic_first427 : ∃ m : ℕ, First427 m := by
  classical
  obtain ⟨n, f, _⟩ := compactDyadic_first428
  have bad : ∃ i : ℕ, ¬ compactDyadicAgrees 427 ((i : ℚ)/2^110) := ⟨6*n, pairedFirstBad f⟩
  exact ⟨Nat.find bad, Nat.find_spec bad, fun _ hi => Nat.find_min' bad hi⟩

theorem First427.bounds {m n : ℕ} (h : First427 m) (f : First428 n) :
    6*(first428Lower+1027001) ≤ m ∧ m ≤ 6*n := by
  refine ⟨le_of_not_gt fun lt => h.1 (compactDyadic_427_through_range le_rfl ?_),
    h.2 (pairedFirstBad f)⟩
  rw [← pairedFirstScale]
  exact pairedFirstMono lt

private theorem pairedFirstGuard {m : ℕ} (h : First427 m) : (m : ℚ)/2^110 ≤ movingOneB := by
  obtain ⟨n, f, _⟩ := compactDyadic_first428
  exact (pairedFirstMono.monotone (h.bounds f).2).trans ((pairedFirstScale n).le.trans f.moving_guard)

theorem First427.witness {m : ℕ} (h : First427 m) :
    ∃ w : Witness, CompactDyadicWitness w ∧
      ((w.lam = first428Step ∧ 6 ∣ m) ∨
       (w.lam = 5/2^109 ∧ 10 ∣ m) ∨ (w.lam = 7/2^109 ∧ 7 ∣ m)) ∧
      ∀ c : ℚ, (m : ℚ)/2^110 ≤ c →
        checkRounded 427 ⟨Paper.localFlux,c⟩ w ≠ check ⟨Paper.localFlux,c⟩ w := by
  have bad : ¬ compactDyadicAgrees 427 ((m : ℚ)/2^110) := h.1
  unfold compactDyadicAgrees at bad
  push Not at bad
  obtain ⟨w, hw, diff⟩ := bad
  obtain ⟨i, le, grid, fail⟩ := compactDyadic_427_grid (pairedFirstGuard h) hw diff
  have mi : m ≤ i := h.2 (fun agree => fail _ le_rfl (agree w hw))
  have eq : i = m := le_antisymm (pairedFirstMono.le_iff_le.mp le) mi
  subst i
  exact ⟨w, hw, grid, fail⟩

theorem First427.agree_iff {m : ℕ} (h : First427 m) (c : ℚ) :
    compactDyadicAgrees 427 c ↔ c < (m : ℚ)/2^110 := by
  constructor
  · obtain ⟨w, hw, _, fail⟩ := h.witness
    exact fun agree => lt_of_not_ge fun le => fail c le (agree w hw)
  intro lt w hw
  by_contra diff
  obtain ⟨i, le, _, fail⟩ := compactDyadic_427_grid (lt.le.trans (pairedFirstGuard h)) hw diff
  have mi : m ≤ i := h.2 (fun agree => fail _ le_rfl (agree w hw))
  exact lt.not_ge ((pairedFirstMono.monotone mi).trans le)

/-- An earlier failure excludes the step, even where its grid overlaps another grid. -/
theorem First427.earlier {m n : ℕ} (h : First427 m) (f : First428 n) (lt : m < 6*n) :
    (10 ∣ m ∨ 7 ∣ m) ∧
    ∀ w : Witness, CompactDyadicWitness w →
      checkRounded 427 ⟨Paper.localFlux,(m : ℚ)/2^110⟩ w ≠
        check ⟨Paper.localFlux,(m : ℚ)/2^110⟩ w →
      w.lam = 5/2^109 ∨ w.lam = 7/2^109 := by
  have before : (m : ℚ)/2^110 < first428Step*n :=
    (pairedFirstMono lt).trans_eq (pairedFirstScale n)
  have hi := before.le.trans f.moving_guard
  have exclude {w : Witness} (hw : CompactDyadicWitness w)
      (bad : checkRounded 427 ⟨Paper.localFlux,(m : ℚ)/2^110⟩ w ≠
        check ⟨Paper.localFlux,(m : ℚ)/2^110⟩ w) : w.lam ≠ first428Step :=
    fun step => bad ((compactDyadic_paired_check (hi.trans (by decide +kernel)) hw step).trans
      ((f.agree_iff _).mpr before w hw))
  refine ⟨?_, fun _ hw bad => (compactDyadic_427_steps hi hw bad).1.resolve_left (exclude hw bad)⟩
  obtain ⟨w, hw, grid, fail⟩ := h.witness
  exact (grid.resolve_left (fun step => exclude hw (fail _ le_rfl) step.1)).imp And.right And.right

theorem compactDyadic_paired_sets {c : ℚ} (lo : movingLowB ≤ c) (hi : c ≤ 1/2) :
    compactDyadicPrecisions c = compactDyadicCutoffs c := by
  ext p
  exact ⟨fun mem => (compactDyadic_paired_cutoffs hi (compactDyadic_low_lower mem.1 lo mem.2)).mp mem,
    fun cutoff => ⟨cutoff.1, cutoff.2 p le_rfl⟩⟩

theorem compactDyadic_paired_least {m n : ℕ} (h : First427 m) (f : First428 n)
    {c : ℚ} (lo : movingLowB ≤ c) (hi : c ≤ 1/2) :
    let p : ℕ := if c < (m : ℚ)/2^110 then 427 else if c < first428Step*n then 428 else 429
    IsLeast (compactDyadicPrecisions c) p ∧ IsLeast (compactDyadicCutoffs c) p := by
  dsimp only
  rw [← compactDyadic_paired_sets lo hi, and_self]
  split
  · rename_i lt
    exact ⟨⟨by decide, (h.agree_iff c).mpr lt⟩, fun _ mem => compactDyadic_low_lower mem.1 lo mem.2⟩
  · rename_i bad
    split
    · rename_i lt
      refine ⟨⟨by decide, (f.agree_iff c).mpr lt⟩, ?_⟩
      intro p mem
      rcases (compactDyadic_low_lower mem.1 lo mem.2).eq_or_lt with rfl | high
      · exact (bad ((h.agree_iff c).mp mem.2)).elim
      · exact Nat.succ_le_of_lt high
    · rename_i late
      rw [compactDyadic_paired_sets lo hi]
      exact (f.cutoff_iff hi).mpr (le_of_not_gt late)

end NumSpec.Edge
