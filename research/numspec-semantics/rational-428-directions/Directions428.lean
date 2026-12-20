namespace NumSpec.Edge

def plus428Step : ℚ := 5/2^109
def plus428Radius : ℕ := 54853647272552751427537703010347
def plus428Lower : ℕ := plus428Radius + 1
def plus428Upper : ℕ := 63281117963393211722715424012369

theorem compactDyadic_plus428_order :
    let r := plus428Step
    let M : ℚ := plus428Radius
    let test := fun x : ℚ => r * ((7*x^2 + 4*x + 4)/4)
    10^32/2 ≤ M ∧ M < 2^106 ∧
    21/50 < r*M ∧ r*M < r*plus428Lower ∧ r*plus428Lower < r*plus428Upper ∧
    r*plus428Upper = false428B ∧ false428B < 39/80 ∧ (39/80 : ℚ) < 1/2 ∧
    test M < 2^105 ∧ 2^105 < test (M+1) := by decide +kernel

private theorem plus428_reflect {r : ℚ} {z : Triple ℚ}
    (hz : CompactDyadicStates z) (box : inBox r (1/2) z) :
    CompactDyadicStates (-z.2.2,-z.2.1,-z.1) ∧ inBox r (1/2) (-z.2.2,-z.2.1,-z.1) := by
  obtain ⟨hc, hd⟩ := hz
  simp [CompactDyadicStates, CompactStates, DyadicField, inBox] at hc hd box ⊢
  exact ⟨⟨⟨hc.2.2, hc.2.1, hc.1⟩, hd.2.2, hd.2.1, hd.1⟩, box.2.2, box.2.1, box.1⟩

private theorem plus428_split {r : ℚ} {u v : Triple ℚ}
    (step : r = 3/2^109 ∨ r = 5/2^109 ∨ r = 7/2^109)
    (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (bu : inBox r (1/2) u) (bv : inBox r (1/2) v)
    (ord : ordered u v) (lt : u.2.1 < v.2.1)
    (rise : H Paper.localFlux r u ≤ H Paper.localFlux r v)
    (drop : HRounded 428 Paper.localFlux r v < HRounded 428 Paper.localFlux r u) :
    r = plus428Step ∧ H Paper.localFlux r u = H Paper.localFlux r v ∧
    ¬ (2^105 < |H Paper.localFlux r u| ∧ |H Paper.localFlux r u| < 2^106) := by
  obtain ⟨tie, outside, signs⟩ := compactDyadic_half_split step hu hv bu bv lt rise drop
  refine ⟨?_, tie, outside⟩
  by_contra other
  have odd : r = 3/2^109 ∨ r = 7/2^109 :=
    step.imp_right fun h => h.resolve_left other
  apply outside
  rcases signs with ⟨_, big, residue⟩ | ⟨_, big, residue⟩
  · rw [tie]
    exact compactDyadic_half_geometry_sign odd hu hv bu bv ord lt tie big
      (compactDyadic_half_parity odd hv residue)
  · obtain ⟨hu', bu'⟩ := plus428_reflect hu bu
    obtain ⟨hv', bv'⟩ := plus428_reflect hv bv
    rw [← highGeom_reflect] at residue
    have inside := compactDyadic_half_geometry_sign odd hv' hu' bv' bu'
      ⟨neg_le_neg ord.2.2, neg_le_neg ord.2.1, neg_le_neg ord.1⟩ (neg_lt_neg lt)
      (by rw [highGeom_reflect, highGeom_reflect, tie])
      (by rw [highGeom_reflect]; dsimp; linarith only [big])
      (compactDyadic_half_parity odd hu' residue)
    rwa [highGeom_reflect, abs_neg] at inside

private theorem plus428_shrink {r c : ℚ} {m : ℕ} {z : Triple ℚ}
    (pos : 0 < r) (large : 10^32/2 ≤ (m : ℚ)) (next : c < r * (m+1))
    (hz : CompactDyadicStates z) (box : inBox r c z) : inBox r (r*m) z :=
  ⟨first428_coord pos large next (hz.1 _ (by simp)).1 box.1,
   first428_coord pos large next (hz.1 _ (by simp)).1 box.2.1,
   first428_coord pos large next (hz.1 _ (by simp)).1 box.2.2⟩

/-- At the last radius covered by the correction estimate, neither magnitude can be large. -/
private theorem plus428_bound {r c : ℚ} {z : Triple ℚ}
    (step : r = plus428Step) (hz : CompactDyadicStates z) (box : inBox r c z)
    (outside : ¬ (2^105 < |H Paper.localFlux r z| ∧ |H Paper.localFlux r z| < 2^106))
    (small : |z.1| < 5/4 ∨ |z.2.2| < 5/4)
    (big : 2^105 < |r * (eval z.2.1 z.2.2 Paper.localFlux - eval z.1 z.2.1 Paper.localFlux)| ∨
      2^105 < |H Paper.localFlux r z|) : plus428Step * plus428Lower ≤ c := by
  subst r
  by_contra! low
  have pos : 0 < plus428Step := by decide +kernel
  have next : c < plus428Step * ((plus428Radius : ℚ) + 1) := by
    simpa only [plus428Lower, Nat.cast_add, Nat.cast_one] using low
  obtain ⟨a,b,d⟩ := plus428_shrink pos compactDyadic_plus428_order.1 next hz box
  have cancel {x : ℚ} (h : plus428Step * |x| ≤ plus428Step * plus428Radius) :=
    le_of_mul_le_mul_left h pos
  have ha := cancel a
  have hb := cancel b
  have hd := cancel d
  rcases big with correction | output
  · have relax {x : ℚ} (h : |x| < 5/4) : |x| < 2 := h.trans (by decide +kernel)
    have flux := highArithSmall (by decide +kernel) ha hb hd (small.imp relax relax)
    rw [abs_mul, abs_of_pos pos] at correction
    exact (correction.trans_le (mul_le_mul_of_nonneg_left flux pos.le)).not_ge (by decide +kernel)
  · exact outside ⟨output, (guard_range pos (by decide +kernel) ha hb hd).trans_lt
      compactDyadic_plus428_order.2.1⟩

/-- Through half, a spurious drop has an exact tie and requires step index five. -/
theorem compactDyadic_plus428_localization {c : ℚ} (hi : c ≤ 1/2) {w : Witness}
    (hw : CompactDyadicWitness w)
    (hit : checkRounded 428 ⟨Paper.localFlux,c⟩ w = true)
    (miss : check ⟨Paper.localFlux,c⟩ w = false) :
    w.lam = plus428Step ∧ H Paper.localFlux w.lam w.u = H Paper.localFlux w.lam w.v ∧
      plus428Step * plus428Lower ≤ c := by
  rw [checkRounded, decide_eq_true_iff] at hit
  rw [check, decide_eq_false_iff_not] at miss
  obtain ⟨pos, bu, bv, ord, drop⟩ := hit
  have rise : H Paper.localFlux w.lam w.u ≤ H Paper.localFlux w.lam w.v :=
    le_of_not_gt fun h => miss ⟨pos, bu, bv, ord, h⟩
  have lo : 2/2^109 < w.lam := by
    apply lt_of_not_ge
    intro small
    obtain ⟨_, roundedFalse, _⟩ :=
      compactDyadic_true_verdict_214 (p := 428) (w := w) (by decide) le_rfl hw.2.1 hw.2.2
    rw [checkRounded, decide_eq_false_iff_not] at roundedFalse
    exact roundedFalse ⟨pos, highVerdict_box hw.2.1 pos small,
      highVerdict_box hw.2.2 pos small, ord, drop⟩
  have lt := ord.2.1.lt_of_ne fun eq => drop.not_ge
    (compactDyadic_outer_mono (p := 428) (by decide) hw.2.1 hw.2.2 pos ord eq)
  obtain ⟨z, hz, box, side, ne⟩ : ∃ z : Triple ℚ, CompactDyadicStates z ∧ inBox w.lam c z ∧
      (z = w.u ∨ z = w.v) ∧ HRounded 428 Paper.localFlux w.lam z ≠ H Paper.localFlux w.lam z := by
    by_cases same : HRounded 428 Paper.localFlux w.lam w.u = H Paper.localFlux w.lam w.u
    · refine ⟨w.v, hw.2.2, bv, .inr rfl, fun eq => rise.not_gt ?_⟩
      rwa [same, eq] at drop
    exact ⟨w.u, hw.2.1, bu, .inl rfl, same⟩
  obtain ⟨steps, small, big⟩ :=
    compactDyadic_penultimate_arithmetic hw.1 hz lo (guard_widen box hi) ne
  obtain ⟨step, tie, outside⟩ := plus428_split steps hw.2.1 hw.2.2
    (guard_widen bu hi) (guard_widen bv hi) ord lt rise drop
  refine ⟨step, tie, plus428_bound step hz box ?_ small big⟩
  rcases side with rfl | rfl
  · exact outside
  rwa [← tie]

def BadPlus (c : ℚ) : Prop :=
  ∃ w : Witness, CompactDyadicWitness w ∧ checkRounded 428 ⟨Paper.localFlux,c⟩ w = true ∧
    check ⟨Paper.localFlux,c⟩ w = false

def FirstPlus428 (n : ℕ) : Prop := IsLeast {m : ℕ | BadPlus (plus428Step * m)} n

private theorem plus428_move {c d : ℚ} {w : Witness}
    (du : inBox w.lam d w.u) (dv : inBox w.lam d w.v)
    (hit : checkRounded 428 ⟨Paper.localFlux,c⟩ w = true)
    (miss : check ⟨Paper.localFlux,c⟩ w = false) :
    checkRounded 428 ⟨Paper.localFlux,d⟩ w = true ∧ check ⟨Paper.localFlux,d⟩ w = false := by
  rw [checkRounded, decide_eq_true_iff] at hit
  obtain ⟨pos, bu, bv, ord, drop⟩ := hit
  rw [check, decide_eq_false_iff_not] at miss
  rw [checkRounded, decide_eq_true_iff, check, decide_eq_false_iff_not]
  exact ⟨⟨pos, du, dv, ord, drop⟩, fun h => miss ⟨pos, bu, bv, ord, h.2.2.2.2⟩⟩

theorem compactDyadic_plus428_floor {c : ℚ} (hi : c ≤ 1/2) (bad : BadPlus c) :
    let m := ⌊c / plus428Step⌋₊
    plus428Lower ≤ m ∧ plus428Step * m ≤ c ∧ BadPlus (plus428Step * m) := by
  intro m
  obtain ⟨w, hw, hit, miss⟩ := bad
  obtain ⟨step, _, low⟩ := compactDyadic_plus428_localization hi hw hit miss
  have guards := hit
  rw [checkRounded, decide_eq_true_iff] at guards
  obtain ⟨pos, bu, bv, _⟩ := guards
  have hr : 0 < plus428Step := by decide +kernel
  have above : plus428Lower ≤ m := Nat.le_floor ((le_div_iff₀' hr).mpr low)
  have large : 10^32/2 ≤ (m : ℚ) :=
    le_trans (by decide +kernel : 10^32/2 ≤ (plus428Lower : ℚ)) (by exact_mod_cast above)
  have next : c < w.lam * (m+1) := by
    rw [step]
    exact (div_lt_iff₀' hr).mp (Nat.lt_floor_add_one _)
  have nonneg : 0 ≤ c := le_trans (by decide +kernel) low
  refine ⟨above, (le_div_iff₀' hr).mp (Nat.floor_le (div_nonneg nonneg hr.le)), ?_⟩
  rw [← step]
  exact ⟨w, hw, plus428_move (plus428_shrink pos large next hw.2.1 bu)
    (plus428_shrink pos large next hw.2.2 bv) hit miss⟩

private theorem plus428_mono : Monotone (fun m : ℕ => plus428Step * m) :=
  fun _ _ h => mul_le_mul_of_nonneg_left (Nat.cast_le.mpr h) (by decide +kernel)

private theorem plus428_hit : BadPlus (plus428Step * plus428Upper) :=
  ⟨false428, false428_compact, (false428_rounded_iff _).mpr (by decide +kernel), false428_exact _⟩

theorem FirstPlus428.bounds {n : ℕ} (h : FirstPlus428 n) :
    plus428Lower ≤ n ∧ n ≤ plus428Upper := by
  have upper : n ≤ plus428Upper := h.2 plus428_hit
  have hi := (plus428_mono upper).trans (by decide +kernel : plus428Step * plus428Upper ≤ 1/2)
  obtain ⟨w, hw, hit, miss⟩ := h.1
  have low := (compactDyadic_plus428_localization hi hw hit miss).2.2
  exact ⟨Nat.cast_le.mp (le_of_mul_le_mul_left low (by decide +kernel)), upper⟩

theorem compactDyadic_firstPlus428 :
    ∃ n : ℕ, FirstPlus428 n ∧ plus428Lower ≤ n ∧ n ≤ plus428Upper := by
  classical
  have hit : ∃ m : ℕ, BadPlus (plus428Step * m) := ⟨_, plus428_hit⟩
  have first : FirstPlus428 (Nat.find hit) := ⟨Nat.find_spec hit, fun _ hm => Nat.find_min' hit hm⟩
  exact ⟨_, first, first.bounds⟩

theorem FirstPlus428.witness {n : ℕ} (h : FirstPlus428 n) :
    ∃ w : Witness, CompactDyadicWitness w ∧ w.lam = plus428Step ∧
      ∀ c : ℚ, plus428Step * n ≤ c →
        checkRounded 428 ⟨Paper.localFlux,c⟩ w = true ∧ check ⟨Paper.localFlux,c⟩ w = false := by
  obtain ⟨w, hw, hit, miss⟩ := h.1
  have hi := (plus428_mono h.bounds.2).trans (by decide +kernel :
    plus428Step * plus428Upper ≤ 1/2)
  have step := (compactDyadic_plus428_localization hi hw hit miss).1
  have guards := hit
  rw [checkRounded, decide_eq_true_iff] at guards
  obtain ⟨_, bu, bv, _⟩ := guards
  exact ⟨w, hw, step, fun _ le => plus428_move (guard_widen bu le) (guard_widen bv le) hit miss⟩

theorem FirstPlus428.bad_iff {n : ℕ} (h : FirstPlus428 n) (c : ℚ) :
    BadPlus c ↔ plus428Step * n ≤ c := by
  constructor
  · intro bad
    by_cases hi : c ≤ 1/2
    · obtain ⟨_, le, hm⟩ := compactDyadic_plus428_floor hi bad
      exact (plus428_mono (h.2 hm)).trans le
    exact (plus428_mono h.bounds.2).trans
      (le_trans (by decide +kernel : plus428Step * plus428Upper ≤ 1/2) (le_of_not_ge hi))
  · obtain ⟨w, hw, _, all⟩ := h.witness
    exact fun le => ⟨w, hw, all c le⟩

/-- The two directions have separate guard thresholds and separate persistent witnesses. -/
theorem compactDyadic_428_directions {i n : ℕ} (first : First428 i) (plus : FirstPlus428 n) :
    let F := first428Step * i
    let P := plus428Step * n
    F ≤ pairOneB ∧ pairOneB < 21/50 ∧ 21/50 < P ∧ P ≤ false428B ∧
    (∀ c : ℚ, (compactDyadicAgrees 428 c ↔ c < F) ∧
      ((∃ w : Witness, CompactDyadicWitness w ∧ check ⟨Paper.localFlux,c⟩ w = true ∧
        checkRounded 428 ⟨Paper.localFlux,c⟩ w = false) ↔ F ≤ c) ∧ (BadPlus c ↔ P ≤ c)) ∧
    ∃ u v : Witness, u ≠ v ∧ CompactDyadicWitness u ∧ CompactDyadicWitness v ∧
      (∀ c : ℚ, F ≤ c → check ⟨Paper.localFlux,c⟩ u = true ∧
        checkRounded 428 ⟨Paper.localFlux,c⟩ u = false) ∧
      (∀ c : ℚ, P ≤ c → checkRounded 428 ⟨Paper.localFlux,c⟩ v = true ∧
        check ⟨Paper.localFlux,c⟩ v = false) := by
  intro F P
  obtain ⟨u, hu, su, miss⟩ := first.missed
  obtain ⟨v, hv, sv, hit⟩ := plus.witness
  refine ⟨(first428_mono first.bounds.2).trans (by decide +kernel), by decide +kernel,
    lt_of_lt_of_le (by decide +kernel) (plus428_mono plus.bounds.1),
    (plus428_mono plus.bounds.2).trans (by decide +kernel),
    fun c => ⟨first.agree_iff c, first.missed_iff c, plus.bad_iff c⟩,
    u, v, ?_, hu, hv, miss, hit⟩
  intro eq
  exact (by decide +kernel : first428Step ≠ plus428Step) (su.symm.trans (eq ▸ sv))

end NumSpec.Edge
