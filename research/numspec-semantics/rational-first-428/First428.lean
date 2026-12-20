namespace NumSpec.Edge

def first428Step : ℚ := 3/2^109
def first428Lower : ℕ := 86538280975580460475508272153669
def first428Upper : ℕ := 86538281479608847961524266048709
def first428E : ℚ := first428Step * first428Lower

theorem compactDyadic_first428_order :
    let compactGuardNext := fun c : ℚ => ((⌊2^215 * c⌋ : ℚ) + 1) / 2^215
    (2/5 : ℚ) < compactGuardNext (2/5) ∧ compactGuardNext (2/5) < first428E ∧
    first428E < asymmetricGuard ∧ asymmetricGuard < pairOneB ∧
    pairOneB < pairSevenB ∧ pairSevenB < 21/50 ∧ (21/50 : ℚ) < 1/2 ∧
    pairOneB = first428Step * first428Upper := by decide +kernel

/-- Either direction of disagreement counts. -/
def Bad428 (c : ℚ) : Prop :=
  ∃ w : Witness, CompactDyadicWitness w ∧
    checkRounded 428 ⟨Paper.localFlux,c⟩ w ≠ check ⟨Paper.localFlux,c⟩ w

def First428 (n : ℕ) : Prop := IsLeast {m : ℕ | Bad428 (first428Step * m)} n

def compactDyadicAgrees (p : ℕ) (c : ℚ) : Prop :=
  ∀ w : Witness, CompactDyadicWitness w →
    checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w

def compactDyadicCutoffs (c : ℚ) : Set ℕ :=
  {p₀ | 1 ≤ p₀ ∧ ∀ p : ℕ, p₀ ≤ p → compactDyadicAgrees p c}

private theorem first428_move {c d : ℚ} {w : Witness}
    (bu : inBox w.lam c w.u) (bv : inBox w.lam c w.v)
    (du : inBox w.lam d w.u) (dv : inBox w.lam d w.v)
    (bad : checkRounded 428 ⟨Paper.localFlux,c⟩ w ≠ check ⟨Paper.localFlux,c⟩ w) :
    checkRounded 428 ⟨Paper.localFlux,d⟩ w ≠ check ⟨Paper.localFlux,d⟩ w := by
  rw [ne_eq, Bool.eq_iff_iff] at bad ⊢
  simp only [checkRounded, check, decide_eq_true_iff] at bad ⊢
  rw [iff_of_true bu du, iff_of_true bv dv] at bad
  exact bad

private theorem first428_coord {r c x : ℚ} {m : ℕ} (pos : 0 < r)
    (large : 10^32 / 2 ≤ (m : ℚ)) (next : c < r * (m + 1))
    (num : x.num.natAbs < 10^32) (box : r * |x| ≤ c) : r * |x| ≤ r * m := by
  apply mul_le_mul_of_nonneg_left _ pos.le
  have below := lt_of_mul_lt_mul_left (box.trans_lt next) pos.le
  rw [abs_fraction] at below ⊢
  by_cases one : x.den = 1
  · rw [one, Nat.cast_one, div_one] at below ⊢
    have h : x.num.natAbs < m + 1 := by exact_mod_cast below
    exact_mod_cast Nat.le_of_lt_succ h
  have posDen := x.den_pos
  have den : (2 : ℚ) ≤ x.den := by exact_mod_cast (show 2 ≤ x.den by omega)
  exact (div_le_div₀ (by positivity) (by exact_mod_cast num.le) (by positivity) den).trans large

/-- A failure in the localization range survives rounding the guard down. -/
theorem compactDyadic_bad428_floor {c : ℚ} (hi : c ≤ 21/50) (bad : Bad428 c) :
    ∃ m : ℕ, first428Step * m ≤ c ∧ Bad428 (first428Step * m) := by
  obtain ⟨w, hw, diff⟩ := bad
  have low := compactDyadic_three_guard hi hw diff
  obtain ⟨step, pos, bu, bv, _⟩ := compactDyadic_three_localization hi hw diff
  change w.lam = first428Step at step
  let m := ⌊c / w.lam⌋₊
  have prev : w.lam * ((first428Lower - 1 : ℕ) : ℚ) < 2/5 := by rw [step]; decide +kernel
  have above : first428Lower - 1 ≤ m := Nat.le_floor ((le_div_iff₀' pos).mpr (prev.trans low).le)
  have large : 10^32 / 2 ≤ (m : ℚ) :=
    le_trans (by decide +kernel : 10^32 / 2 ≤ ((first428Lower - 1 : ℕ) : ℚ)) (by exact_mod_cast above)
  have next : c < w.lam * (m + 1) := (div_lt_iff₀' pos).mp (Nat.lt_floor_add_one _)
  have shrink {z : Triple ℚ} (hz : CompactDyadicStates z) (box : inBox w.lam c z) :
      inBox w.lam (w.lam * m) z :=
    ⟨first428_coord pos large next (hz.1 _ (by simp)).1 box.1,
     first428_coord pos large next (hz.1 _ (by simp)).1 box.2.1,
     first428_coord pos large next (hz.1 _ (by simp)).1 box.2.2⟩
  rw [← step]
  have nonneg : 0 ≤ c := le_trans (by decide +kernel) low.le
  exact ⟨m, (le_div_iff₀' pos).mp (Nat.floor_le (div_nonneg nonneg pos.le)), w, hw,
    first428_move bu bv (shrink hw.2.1 bu) (shrink hw.2.2 bv) diff⟩

private theorem first428_hit : Bad428 (first428Step * first428Upper) := by
  rw [show first428Step * first428Upper = pairOneB by decide +kernel]
  obtain ⟨hit, miss⟩ := pair_verdicts (p := 428) pairOne_exact.2.2.2.2 le_rfl
    (sub_eq_zero.mp pairOne_gaps.2.2.2.1).le
  exact ⟨pairOne, pairOne_compact, fun eq => Bool.false_ne_true (miss.symm.trans (eq.trans hit))⟩

private theorem first428_mono : Monotone (fun m : ℕ => first428Step * m) :=
  fun _ _ h => mul_le_mul_of_nonneg_left (Nat.cast_le.mpr h) (by decide +kernel)

theorem First428.bounds {n : ℕ} (h : First428 n) :
    first428Lower ≤ n ∧ n ≤ first428Upper := by
  have upper : n ≤ first428Upper := h.2 first428_hit
  have hi := (first428_mono upper).trans (by decide +kernel :
    first428Step * first428Upper ≤ 21/50)
  obtain ⟨w, hw, diff⟩ := h.1
  have low := compactDyadic_three_guard hi hw diff
  refine ⟨?_, upper⟩
  by_contra! lt
  have prev : n ≤ first428Lower - 1 := by omega
  exact low.not_ge ((first428_mono prev).trans (by decide +kernel))

theorem compactDyadic_first428 : ∃ n : ℕ, First428 n ∧ first428Lower ≤ n ∧ n ≤ first428Upper := by
  classical
  have hit : ∃ m : ℕ, Bad428 (first428Step * m) := ⟨_, first428_hit⟩
  have first : First428 (Nat.find hit) := ⟨Nat.find_spec hit, fun _ hm => Nat.find_min' hit hm⟩
  exact ⟨_, first, first.bounds⟩

theorem First428.witness {n : ℕ} (h : First428 n) :
    ∃ w : Witness, CompactDyadicWitness w ∧ w.lam = first428Step ∧
      ∀ c : ℚ, first428Step * n ≤ c →
        checkRounded 428 ⟨Paper.localFlux,c⟩ w ≠ check ⟨Paper.localFlux,c⟩ w := by
  obtain ⟨w, hw, diff⟩ := h.1
  have hi := (first428_mono h.bounds.2).trans (by decide +kernel :
    first428Step * first428Upper ≤ 21/50)
  obtain ⟨step, _, bu, bv, _⟩ := compactDyadic_three_localization hi hw diff
  exact ⟨w, hw, step, fun _ le => first428_move bu bv (guard_widen bu le) (guard_widen bv le) diff⟩

theorem First428.bad_iff {n : ℕ} (h : First428 n) (c : ℚ) :
    Bad428 c ↔ first428Step * n ≤ c := by
  constructor
  · intro bad
    by_cases hi : c ≤ 21/50
    · obtain ⟨m, le, hm⟩ := compactDyadic_bad428_floor hi bad
      have nm : n ≤ m := h.2 hm
      exact (first428_mono nm).trans le
    exact (first428_mono h.bounds.2).trans
      (le_trans (by decide +kernel : first428Step * first428Upper ≤ 21/50) (le_of_not_ge hi))
  · obtain ⟨w, hw, _, fail⟩ := h.witness
    exact fun le => ⟨w, hw, fail c le⟩

theorem First428.agree_iff {n : ℕ} (h : First428 n) (c : ℚ) :
    compactDyadicAgrees 428 c ↔ c < first428Step * n := by
  rw [← not_le, ← h.bad_iff]
  simp [Bad428, compactDyadicAgrees]

theorem First428.below {n : ℕ} (h : First428 n) {c : ℚ} (lt : c < first428Step * n)
    {p : ℕ} (hp : 428 ≤ p) : compactDyadicAgrees p c := by
  rcases hp.eq_or_lt with rfl | high
  · exact (h.agree_iff c).mpr lt
  have half := (first428_mono h.bounds.2).trans (by decide +kernel :
    first428Step * first428Upper ≤ 1/2)
  exact fun _ hw => compactDyadic_high_verdict (Nat.succ_le_of_lt high) (lt.le.trans half) hw

theorem First428.cutoff_iff {n : ℕ} (h : First428 n) {c : ℚ} (hi : c ≤ 1/2) :
    IsLeast (compactDyadicCutoffs c) 429 ↔ first428Step * n ≤ c := by
  constructor
  · intro least
    exact le_of_not_gt fun lt => (by decide : ¬ 429 ≤ 428)
      (least.2 (show 428 ∈ compactDyadicCutoffs c from ⟨by decide, fun _ hp => h.below lt hp⟩))
  · intro le
    refine ⟨⟨by decide, fun _ hp _ hw => compactDyadic_high_verdict hp hi hw⟩, ?_⟩
    intro p₀ hp₀
    exact Nat.lt_of_not_ge fun low => ((h.agree_iff c).mp (hp₀.2 428 low)).not_ge le

theorem compactDyadic_below_first428E {c : ℚ} (lt : c < first428E) {p : ℕ} (hp : 428 ≤ p) :
    compactDyadicAgrees p c := by
  obtain ⟨_, h, lo, _⟩ := compactDyadic_first428
  exact h.below (lt.trans_le (first428_mono lo)) hp

end NumSpec.Edge
