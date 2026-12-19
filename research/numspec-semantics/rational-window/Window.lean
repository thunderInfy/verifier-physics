namespace NumSpec.Edge

private theorem twice_natAbs_le_code_succ (z : ℤ) :
    2 * z.natAbs ≤ Equiv.intEquivNat z + 1 := by
  cases z with
  | ofNat n =>
    change 2 * n ≤ 2 * n + 1
    omega
  | negSucc n =>
    change 2 * (n + 1) ≤ 2 * n + 1 + 1
    omega

/-- The numerator code uses two consecutive indices per positive magnitude. -/
theorem rectangle_of_mem_levels {n B : ℕ} (hB : B ≤ (2 * n + 4) ^ 2) :
    ∀ a ∈ levels B, ∃ p q : ℕ, p ≤ n + 2 ∧ 0 < q ∧ q ≤ 2 * n + 3 ∧ |a| = (p : ℚ) / q := by
  intro a ha
  by_cases hz : a = 0
  · exact ⟨0, 1, Nat.zero_le _, Nat.one_pos, by omega, by simp [hz]⟩
  have hc := ((mem_levels_iff_encode_lt hz).mp ha).trans_le hB
  change Nat.pair (Equiv.intEquivNat a.num) a.den < (2 * n + 4) ^ 2 at hc
  have hm : max (Equiv.intEquivNat a.num) a.den ≤ 2 * n + 3 := by
    by_contra! h
    exact hc.not_ge ((Nat.pow_le_pow_left h 2).trans
      ((Nat.le_add_right _ _).trans (Nat.max_sq_add_min_le_pair _ _)))
  obtain ⟨hi, hd⟩ := max_le_iff.mp hm
  have := twice_natAbs_le_code_succ a.num
  exact ⟨a.num.natAbs, a.den, by omega, a.pos, hd, abs_fraction a⟩

/-- Any fraction in the inner rectangle suffices, even before reduction. -/
theorem mem_levels_of_rectangle {n B p q : ℕ} {a : ℚ}
    (hB : (2 * n + 2) ^ 2 ≤ B) (hp : p ≤ n) (hq : 0 < q) (hqn : q ≤ 2 * n + 1)
    (he : |a| = (p : ℚ) / q) : a ∈ levels B := by
  obtain ⟨hn, hd⟩ := reduced_bounds hq he
  have hi := (int_code_bounds a.num).2
  have hm : max (Equiv.intEquivNat a.num) a.den ≤ 2 * n + 1 := by omega
  apply mem_levels
  change Nat.pair (Equiv.intEquivNat a.num) a.den < B
  exact (Nat.pair_lt_max_add_one_sq _ _).trans_le
    ((Nat.pow_le_pow_left (Nat.succ_le_succ hm) 2).trans hB)

def windowX (n : ℕ) : ℚ := ((n : ℚ) - 1) / (2 * n - 1)

def windowY (n : ℕ) : ℚ := (n : ℚ) / (2 * n + 1)

private theorem window_den_pos {n : ℕ} (hn : 2 ≤ n) : 0 < (2 : ℚ) * n - 1 :=
  sub_pos.mpr (by exact_mod_cast show 1 < 2 * n by omega)

theorem windowX_pos {n : ℕ} (hn : 2 ≤ n) : 0 < windowX n :=
  div_pos (sub_pos.mpr (by exact_mod_cast show 1 < n by omega)) (window_den_pos hn)

private theorem window_cross (t : ℚ) :
    (t - 1) * (2 * t + 1) = t * (2 * t - 1) - 1 := by ring

theorem windowX_lt_windowY {n : ℕ} (hn : 2 ≤ n) : windowX n < windowY n := by
  have hd : 0 < (2 : ℚ) * n + 1 := by exact_mod_cast show 0 < 2 * n + 1 by omega
  rw [windowX, windowY, div_lt_div_iff₀ (window_den_pos hn) hd, window_cross]
  exact sub_lt_self _ one_pos

theorem window_ratio {n : ℕ} (hn : 2 ≤ n) :
    windowX n / windowY n = 1 - 1 / ((n : ℚ) * (2 * n - 1)) := by
  have hn' : 0 < (n : ℚ) := by exact_mod_cast show 0 < n by omega
  rw [windowX, windowY, div_div_div_eq, window_cross,
    one_sub_div (mul_pos hn' (window_den_pos hn)).ne', mul_comm (2 * (n : ℚ) - 1)]

theorem window_subset_levels {n B : ℕ} (hn : 2 ≤ n) (hB : (2 * n + 2) ^ 2 ≤ B) :
    [-windowX n, windowX n, windowY n] ⊆ levels B := by
  have hx : |windowX n| = ((n - 1 : ℕ) : ℚ) / ((2 * n - 1 : ℕ) : ℚ) := by
    rw [abs_of_pos (windowX_pos hn)]
    simp [windowX, Nat.cast_sub (show 1 ≤ n by omega), Nat.cast_sub (show 1 ≤ 2 * n by omega)]
  have hy : |windowY n| = (n : ℚ) / ((2 * n + 1 : ℕ) : ℚ) := by
    rw [abs_of_pos ((windowX_pos hn).trans (windowX_lt_windowY hn))]
    simp [windowY]
  simp only [List.cons_subset, List.nil_subset, and_true]
  have mem_x {a : ℚ} (ha : |a| = |windowX n|) : a ∈ levels B :=
    mem_levels_of_rectangle hB (by omega) (by omega) (by omega) (ha.trans hx)
  exact ⟨mem_x (abs_neg _), mem_x rfl, mem_levels_of_rectangle hB le_rfl (by omega) le_rfl hy⟩

/-- For B ≥ 36, round its square root down to an even number 2 * n + 2. -/
def windowIndex (B : ℕ) : ℕ := B.sqrt / 2 - 1

theorem windowIndex_spec {B : ℕ} (hB : 36 ≤ B) :
    2 ≤ windowIndex B ∧ (2 * windowIndex B + 2) ^ 2 ≤ B ∧ B < (2 * windowIndex B + 4) ^ 2 := by
  have hs : 6 ≤ B.sqrt := Nat.le_sqrt'.mpr hB
  rw [← Nat.le_sqrt', ← Nat.sqrt_lt']
  unfold windowIndex
  omega

example : [-windowX 2, windowX 2, windowY 2] = [-1/3, 1/3, 2/5] := by decide +kernel

example : ([-1/3, 1/3, 2/5] : List ℚ) ⊆ levels 36 := by decide +kernel

example : windowX 2 / windowY 2 = 5/6 := by decide +kernel

example : (-4/7 : ℚ) ∈ levels 64 := by decide +kernel

example : [36, 63, 64].map windowIndex = [2, 2, 3] := by decide +kernel

end NumSpec.Edge
