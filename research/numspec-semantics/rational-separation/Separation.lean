namespace NumSpec.Edge

/-- Compare the returned probe schedules with fresh searches on all shorter prefixes. -/
def LocalCheckSeparation (A : ℕ) (c : ℚ) : Prop :=
  let s : Claim := ⟨Paper.localFlux, c⟩
  ∃ N ds bs, localLeast c = some N ∧ localDirect c = some (N, ds) ∧
    localBisect c = some (N, bs) ∧
    A * scheduleChecks s ds < scheduleChecks s (List.range N) ∧
    A * scheduleChecks s bs < scheduleChecks s (List.range N)

private theorem separation_pow {k : ℕ} (hk : 16 ≤ k) :
    16 * (k + 1) ^ 2 ≤ 2 ^ k := by
  induction k, hk using Nat.le_induction with
  | base => norm_num
  | succ k hk ih =>
    have step : (k + 2) ^ 2 ≤ 2 * (k + 1) ^ 2 := by
      nlinarith
    calc
      16 * (k + 2) ^ 2 ≤ 16 * (2 * (k + 1) ^ 2) := Nat.mul_le_mul_left _ step
      _ = 16 * (k + 1) ^ 2 * 2 := by ring
      _ ≤ 2 ^ k * 2 := Nat.mul_le_mul_right _ ih
      _ = 2 ^ (k + 1) := (pow_succ _ _).symm

/-- An explicit bracket index suffices for both strict comparisons. -/
theorem local_check_separation (A : ℕ) {c : ℚ} (hc : 1/3 < c)
    (big : (1215 * A + 16) ^ 2 ≤ localBracketIndex c) : LocalCheckSeparation A c := by
  let r := localBracketIndex c
  let k := Nat.sqrt r
  have hk : 1215 * A + 16 ≤ k := Nat.le_sqrt'.mpr big
  have lower : k ^ 2 ≤ r := Nat.le_sqrt'.mp le_rfl
  have upper : r < (k + 1) ^ 2 := Nat.sqrt_lt'.mp (Nat.lt_succ_self k)
  have large : 4 ≤ r := le_trans (by norm_num : 4 ≤ 16 ^ 2)
    ((Nat.pow_le_pow_left (by omega : 16 ≤ k) 2).trans lower)
  have size : 16 * (r + 1) ≤ 2 ^ k :=
    (Nat.mul_le_mul_left 16 upper).trans (separation_pow (by omega))
  obtain ⟨N, least, bracket, _⟩ := localLeast_bracket hc
  obtain ⟨ds, bs, direct, bisect, dcost, bcost⟩ := local_trace_checks least large size
  refine ⟨N, ds, bs, least, direct, bisect, ?_⟩
  let s : Claim := ⟨Paper.localFlux, c⟩
  have linear : 4 * r ^ 5 ≤ scheduleChecks s (List.range N) := by
    have room : 4 * r ^ 2 ≤ N := by
      rw [show 4 * r ^ 2 = (2 * r) ^ 2 by ring]
      exact bracket.le
    apply linear_miss_checks large room
    obtain ⟨M, result, _, hit⟩ := localLeast_spec hc
    rw [least, Option.some.injEq] at result
    subst M
    intro B hB
    by_contra found
    obtain ⟨w, hw⟩ := Option.ne_none_iff_exists'.mp found
    exact hB.not_ge ((hit B).mp ⟨w, hw, searchQuadratic_sound hw⟩)
  have gap : 1215 * A * k < r := calc
    _ < k * k := Nat.mul_lt_mul_of_pos_right (by omega) (by omega)
    _ = k ^ 2 := (sq k).symm
    _ ≤ r := lower
  have bound : A * (4860 * k * r ^ 4) < scheduleChecks s (List.range N) := calc
    _ = 1215 * A * k * (4 * r ^ 4) := by ring
    _ < r * (4 * r ^ 4) := Nat.mul_lt_mul_of_pos_right gap (by positivity)
    _ = 4 * r ^ 5 := by ring
    _ ≤ _ := linear
  have widen : 243 * k * r ^ 4 ≤ 4860 * k * r ^ 4 :=
    Nat.mul_le_mul_right _ (Nat.mul_le_mul_right _ (by norm_num))
  exact ⟨lt_of_le_of_lt (Nat.mul_le_mul_left A (dcost.trans widen)) bound,
    lt_of_le_of_lt (Nat.mul_le_mul_left A bcost) bound⟩

/-- Every fixed factor works throughout a right neighborhood of one third. -/
theorem local_check_separation_near (A : ℕ) :
    ∃ c₀ : ℚ, 1/3 < c₀ ∧ ∀ c : ℚ, 1/3 < c → c ≤ c₀ → LocalCheckSeparation A c := by
  let n := (1215 * A + 16) ^ 2
  let D := (n : ℚ) * (2 * n - 1)
  have hn : 1 ≤ n := Nat.one_le_pow _ _ (by omega)
  have hn' : (1 : ℚ) ≤ n := by exact_mod_cast hn
  have hD : 1 ≤ D := one_le_mul_of_one_le_of_one_le hn' (by linarith)
  refine ⟨D / (3 * D - 2), ?_, ?_⟩
  · rw [lt_div_iff₀ (by linarith : 0 < 3 * D - 2)]
    linarith
  · intro c hc h
    exact local_check_separation A hc ((le_localBracketIndex_iff hc hn).mpr h)

end NumSpec.Edge
