namespace NumSpec.Edge

/-- Exact flux difference at a variable center. -/
def center214Delta (a b c : ℚ) : ℚ :=
  eval b c Paper.localFlux - eval a b Paper.localFlux

private theorem center214_change (a s t c : ℚ) :
    2 * (center214Delta a t c - center214Delta a s c) =
      (threeG t a - threeG s a) + (threeG t c - threeG s c) := by
  simp only [center214Delta, local_eval, g_flip a]
  ring

private theorem center214_fixed {s t y : ℚ} (big : max |s| |t| ≤ |y|) :
    threeG t y - threeG s y = |y| * (t-s) := by
  obtain ⟨hs, ht⟩ := max_le_iff.mp big
  rw [threeG, threeG, max_eq_right ht, max_eq_right hs]
  ring

/-- A far neighbor fixes one speed. The other may change branch. -/
theorem center214_far_change {a s t c : ℚ} (lt : s < t) :
    let B := max |s| |t|
    let M := max B (max |a| |c|)
    B ≤ M/2 →
      center214Delta a t c - center214Delta a s c ≤ 5/4*M*(t-s) ∧
      (3*B ≤ M → center214Delta a t c - center214Delta a s c ≤ M*(t-s)) := by
  intro B M far
  have step := sub_nonneg.mpr lt.le
  have bs : |s| ≤ B := le_max_left _ _
  have bt : |t| ≤ B := le_max_right _ _
  have pos : 0 < B := by linarith only [lt, (abs_le.mp bs).1, (abs_le.mp bt).2]
  have outer : M = max |a| |c| := by
    rcases le_total B (max |a| |c|) with h | h
    · exact max_eq_right h
    have eq : M = B := max_eq_left h
    linarith only [eq, far, pos]
  have mid : |(s+t)/2| ≤ B := by
    apply abs_le.mpr
    constructor <;> linarith only [(abs_le.mp bs).1, (abs_le.mp bs).2,
      (abs_le.mp bt).1, (abs_le.mp bt).2]
  have bound {y : ℚ} (hy : |y| ≤ M) :
      threeG t y - threeG s y ≤ max M (3*B) * (t-s) := by
    rcases le_total B |y| with big | small
    · rw [center214_fixed big]
      exact mul_le_mul_of_nonneg_right (hy.trans (le_max_left _ _)) step
    apply (margin_neighbor lt bs bt small).trans
    rw [mul_comm (t-s)]
    exact mul_le_mul_of_nonneg_right (le_max_of_le_right (by linarith only [mid])) step
  have both : 2 * (center214Delta a t c - center214Delta a s c) ≤
      M * (t-s) + max M (3*B) * (t-s) := by
    rw [center214_change]
    have bm : B ≤ M := le_max_left _ _
    rcases le_total |a| |c| with h | h
    · have eq : M = |c| := outer.trans (max_eq_right h)
      rw [center214_fixed (bm.trans_eq eq), ← eq, add_comm]
      exact add_le_add le_rfl (bound (h.trans_eq eq.symm))
    · have eq : M = |a| := outer.trans (max_eq_left h)
      rw [center214_fixed (bm.trans_eq eq), ← eq]
      exact add_le_add le_rfl (bound (h.trans_eq eq.symm))
  constructor
  · have cap : max M (3*B) ≤ 3/2*M := max_le (by linarith only [far, pos])
      (by linarith only [far])
    linarith only [both, mul_le_mul_of_nonneg_right cap step]
  · intro third
    rw [max_eq_left third] at both
    linarith only [both]

-- Keep one budget relative to M and a second relative to the center step.
private theorem center214_budget {M h L : ℚ} (pos : 0 < M) (step : 0 < h)
    (rel : M < 2 * 10^32 * h) (small : L < 40 * (1/(2 : ℚ)^214) * M^2) :
    L < M * (M / 10^62) ∧ L < M * (h / 10^29) := by
  have coeff : 40 * (1/(2 : ℚ)^214) ≤ 1/10^62 := by decide +kernel
  have first : L < M * (M / 10^62) := by
    apply small.trans_le
    exact (mul_le_mul_of_nonneg_right coeff (sq_nonneg M)).trans_eq (by ring)
  exact ⟨first, first.trans (mul_lt_mul_of_pos_left (by linarith only [rel, step]) pos)⟩

-- A small speed deficit cannot cover even one compact gap beyond s.
private theorem center214_cutoff {s t y M : ℚ} (hs : MarginState s) (hy : MarginState y)
    (pos : 0 < M) (high : 99/100*M < s) (low : y < -(99/100)*M)
    (rise : max s |y| < max t |y|)
    (deficit : t-s - (max t |y| - max s |y|) < M / 10^62) : |y| ≤ s := by
  by_contra! over
  have inside : |y| < t := by
    by_contra! h
    rw [max_eq_right h, max_eq_right over.le] at rise
    exact lt_irrefl _ rise
  rw [max_eq_left inside.le, max_eq_right over.le] at deficit
  have neg : MarginState (-y) := by simpa [MarginState, DyadicField] using hy
  have absState : MarginState |y| := by
    rw [abs_of_neg (show y < 0 by linarith only [low, pos])]
    exact neg
  have spacing := (margin_spacing hs absState over).2
  have bound := (le_abs_self s).trans ((le_max_left _ _).trans spacing)
  linarith only [bound, high, pos, deficit]

private theorem center214_neighbor {s t y M L : ℚ} (hs : MarginState s) (hy : MarginState y)
    (lt : s < t) (pos : 0 < M) (high : 99/100*M < s) (tm : t ≤ M) (ym : |y| ≤ M)
    (first : L < M * (M / 10^62)) (second : L < M * ((t-s) / 10^29))
    (cost : 3*M*(t-s) - (threeG t y - threeG s y) ≤ 2*L) :
    y < -(99/100)*M ∧ |y| ≤ s := by
  have step := sub_pos.mpr lt
  have sp : 0 < s := by linarith only [pos, high]
  simp only [threeG, abs_of_pos sp, abs_of_pos (sp.trans lt)] at cost
  let d := max t |y| - max s |y|
  have dn : 0 ≤ d := sub_nonneg.mpr (max_le_max_right _ lt.le)
  have dh : d ≤ t-s := (max_sub_max_le_max t |y| s |y|).trans
    (max_le le_rfl (by rw [sub_self]; exact step.le))
  have yn : 0 ≤ M+y := by linarith only [(abs_le.mp ym).1]
  -- Drop the nonnegative contributions from M minus the final speed and M minus s.
  have terms : 2*M*(t-s-d) + d*(M+y) ≤ 2*L := by
    have top : max t |y| ≤ M := max_le tm ym
    have slack := mul_nonneg dn (sub_nonneg.mpr (lt.le.trans tm))
    unfold d at slack ⊢
    linarith only [cost, slack, mul_le_mul_of_nonneg_right top step.le]
  have loss : M*(t-s-d) ≤ L := by linarith only [terms, mul_nonneg dn yn]
  have rise : 99/100*(t-s) < d := by
    have h := lt_of_mul_lt_mul_left (loss.trans_lt second) pos.le
    linarith only [h, step]
  have low : y < -(99/100)*M := by
    have h := mul_le_mul_of_nonneg_right rise.le yn
    have nonneg := mul_nonneg pos.le (sub_nonneg.mpr dh)
    apply lt_of_mul_lt_mul_left _ step.le
    linarith only [h, terms, nonneg, second, mul_pos pos step]
  exact ⟨low, center214_cutoff hs hy pos high low
    (sub_pos.mp (show 0 < d by linarith only [rise, step]))
    (lt_of_mul_lt_mul_left (loss.trans_lt first) pos.le)⟩

private theorem center214_gap {s t y : ℚ} (lt : s < t) (inside : |y| ≤ s) :
    2*(t-s)^2 ≤ 3*t*(t-s) - (threeG t y - threeG s y) := by
  have sp := (abs_nonneg _).trans inside
  simp only [threeG, abs_of_nonneg sp, abs_of_nonneg (sp.trans lt.le),
    max_eq_left inside, max_eq_left (inside.trans lt.le)]
  linarith only [mul_nonneg (sub_nonneg.mpr lt.le)
    (show 0 ≤ s+y by linarith only [(abs_le.mp inside).1])]

/-- A small exact margin forces both neighbors onto the center-controlled branch. -/
theorem center214_localize {a s t c : ℚ} (ha : MarginState a) (hs : MarginState s)
    (ht : MarginState t) (hc : MarginState c) (lt : s < t) (orient : 0 ≤ s+t) :
    let B := max |s| |t|
    let M := max B (max |a| |c|)
    let L := 3*M*(t-s) - (center214Delta a t c - center214Delta a s c)
    M/2 < B → L < 40 * (1/(2 : ℚ)^214) * M^2 →
      M = t ∧ 99/100*M < s ∧ a < -(99/100)*M ∧ c < -(99/100)*M ∧
      |a| ≤ s ∧ |c| ≤ s ∧ 2*(t-s)^2 ≤ L ∧ t-s < M/10^28 := by
  intro B M L near small
  have step := sub_pos.mpr lt
  have bm : B ≤ M := le_max_left _ _
  obtain ⟨sm, tm⟩ := max_le_iff.mp bm
  have am : |a| ≤ M := le_max_of_le_right (le_max_left _ _)
  have cm : |c| ≤ M := le_max_of_le_right (le_max_right _ _)
  have top := (le_abs_self t).trans tm
  have pos : 0 < M := by linarith only [lt, orient, top]
  have rel : M < 2 * 10^32 * (t-s) := by
    linarith only [near, (margin_spacing hs ht lt).2]
  obtain ⟨first, second⟩ := center214_budget pos step rel small
  let E (y : ℚ) := 3*M*(t-s) - (threeG t y - threeG s y)
  have sum : 2*L = E a + E c := by
    unfold E L
    linarith only [center214_change a s t c]
  have lower {y : ℚ} (ym : |y| ≤ M) : (t-s)*(M-(s+t)/2) ≤ E y := by
    have h := margin_neighbor lt sm tm ym
    rw [abs_of_nonneg (div_nonneg orient (by norm_num))] at h
    unfold E
    linarith only [h]
  have floor : 0 ≤ (t-s)*(M-(s+t)/2) :=
    mul_nonneg step.le (by linarith only [lt, top])
  have mid : M-(s+t)/2 < M/10^29 := by
    apply lt_of_mul_lt_mul_left _ step.le
    linarith only [lower am, lower cm, sum, second]
  have high : 99/100*M < s := by linarith only [mid, top, pos]
  have close : t-s < M/10^28 := by linarith only [mid, top, pos]
  obtain ⟨left, sa⟩ := center214_neighbor hs ha lt pos high top am first second
    (show E a ≤ 2*L by linarith only [sum, floor, lower cm])
  obtain ⟨right, sc⟩ := center214_neighbor hs hc lt pos high top cm first second
    (show E c ≤ 2*L by linarith only [sum, floor, lower am])
  have eq : M = t := by
    have sp := (abs_nonneg _).trans sa
    unfold M B
    rw [abs_of_nonneg sp, abs_of_nonneg (sp.trans lt.le), max_eq_right lt.le,
      max_eq_left ((max_le sa sc).trans lt.le)]
  refine ⟨eq, high, left, right, sa, sc, ?_, close⟩
  unfold E at sum
  rw [eq] at sum
  linarith only [sum, center214_gap lt sa, center214_gap lt sc]

end NumSpec.Edge
