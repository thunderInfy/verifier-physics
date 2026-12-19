namespace NumSpec.Edge

open Paper

def HeightBound (xs : List ℚ) (H : ℕ) : Prop :=
  ∀ a ∈ xs, ∃ p q : ℕ, p ≤ H ∧ 0 < q ∧ q ≤ H ∧ |a| = (p : ℚ) / q

private theorem height_product_step {n j k : ℕ} (hjk : j < k) (hk : k ≤ n + 1) :
    (n + 1) * j ≤ n * k := by
  calc
    (n + 1) * j = n * j + j := by rw [add_mul, one_mul]
    _ ≤ n * j + n := Nat.add_le_add_left (by omega) _
    _ = n * (j + 1) := by rw [mul_add, mul_one]
    _ ≤ n * k := Nat.mul_le_mul_left n hjk

-- Above n² the only possible products are (n + 1)n and (n + 1)².
private theorem height_large_product {n a b : ℕ} (ha : a ≤ n + 1) (hb : b ≤ n + 1)
    (h : n ^ 2 < a * b) : ∃ k, a * b = (n + 1) * k ∧ n ≤ k ∧ k ≤ n + 1 := by
  obtain ⟨k, e, hk⟩ : ∃ k, a * b = (n + 1) * k ∧ k ≤ n + 1 := by
    rcases ha.eq_or_lt with rfl | ha'
    · exact ⟨b, rfl, hb⟩
    rcases hb.eq_or_lt with rfl | hb'
    · exact ⟨a, mul_comm _ _, ha⟩
    exact absurd (Nat.mul_le_mul (Nat.le_of_lt_succ ha') (Nat.le_of_lt_succ hb'))
      (by rw [sq] at h; exact h.not_ge)
  refine ⟨k, e, le_of_not_gt fun hkn => ?_, hk⟩
  rw [e, sq] at h
  exact h.not_ge (height_product_step hkn (Nat.le_succ n))

private theorem height_cross_bound {n p q r s : ℕ} (hn : 2 ≤ n)
    (hp : p ≤ n + 1) (hq : q ≤ n + 1) (hr : r ≤ n + 1) (hs : s ≤ n + 1)
    (hlt : p * s < r * q) : p * s * n ^ 2 + r * q ≤ r * q * n ^ 2 := by
  rcases le_or_gt (r * q) (n ^ 2) with small | large
  · calc
      p * s * n ^ 2 + r * q ≤ p * s * n ^ 2 + n ^ 2 := Nat.add_le_add_left small _
      _ = (p * s + 1) * n ^ 2 := by rw [add_mul, one_mul]
      _ ≤ r * q * n ^ 2 := Nat.mul_le_mul_right _ hlt
  obtain ⟨k, e, hnk, hk⟩ := height_large_product hr hq large
  rw [e] at hlt ⊢
  have top : p * s ≤ n * k := by
    rcases le_or_gt (p * s) (n ^ 2) with low | high
    · rw [sq] at low
      exact low.trans (Nat.mul_le_mul_left n hnk)
    obtain ⟨j, ej, _, _⟩ := height_large_product hp hs high
    rw [ej] at hlt ⊢
    exact height_product_step (lt_of_mul_lt_mul_left hlt (Nat.zero_le _)) hk
  have step : n + 1 ≤ n ^ 2 := by
    rw [sq]
    have := Nat.mul_le_mul_left n hn
    omega
  calc
    p * s * n ^ 2 + (n + 1) * k ≤ n * k * n ^ 2 + n ^ 2 * k :=
      Nat.add_le_add (Nat.mul_le_mul_right _ top) (Nat.mul_le_mul_right _ step)
    _ = (n + 1) * k * n ^ 2 := by ring

theorem height_magnitudeGap {xs : List ℚ} {n : ℕ} (hn : 2 ≤ n)
    (height : HeightBound xs (n + 1)) : MagnitudeGap xs (1 - 1 / (n : ℚ) ^ 2) := by
  intro a ha b hb hab
  obtain ⟨p, q, hp, hq₀, hq, ea⟩ := height a ha
  obtain ⟨r, s, hr, hs₀, hs, eb⟩ := height b hb
  have qpos : (0 : ℚ) < q := by exact_mod_cast hq₀
  have spos : (0 : ℚ) < s := by exact_mod_cast hs₀
  have npos : (0 : ℚ) < n := by exact_mod_cast (show 0 < n by omega)
  rw [ea, eb, div_lt_div_iff₀ qpos spos] at hab
  have hlt : p * s < r * q := by exact_mod_cast hab
  rw [ea, eb, ← mul_div_assoc, div_le_div_iff₀ qpos spos, mul_assoc,
    sub_mul, one_mul, one_div, inv_mul_eq_div, le_sub_comm,
    div_le_iff₀ (pow_pos npos 2), sub_mul, le_sub_iff_add_le, add_comm]
  exact_mod_cast height_cross_bound hn hp hq hr hs hlt

section Height

variable {n : ℕ} (hn : 2 ≤ n)

local notation "xₙ" => (((n : ℚ) - 1) / n)
local notation "yₙ" => ((n : ℚ) / (n + 1))

include hn

theorem height_ratio :
    0 < xₙ ∧ xₙ < yₙ ∧ xₙ / yₙ = 1 - 1 / (n : ℚ) ^ 2 := by
  have h : (1 : ℚ) < n := by exact_mod_cast (show 1 < n from hn)
  have hn₀ := zero_lt_one.trans h
  have e : ((n : ℚ) - 1) * (n + 1) = (n : ℚ) ^ 2 - 1 := by ring
  refine ⟨div_pos (sub_pos.mpr h) hn₀, ?_, ?_⟩
  · rw [div_lt_div_iff₀ hn₀ (add_pos hn₀ zero_lt_one), e, ← sq]
    exact sub_lt_self _ zero_lt_one
  · rw [div_div_div_eq, e, ← sq, sub_div, div_self (pow_pos hn₀ 2).ne']

private theorem height_cutoff_eq :
    1 / (1 + 2 * (1 - 1 / (n : ℚ) ^ 2)) = (n : ℚ) ^ 2 / (3 * n ^ 2 - 2) := by
  have hn₀ : (0 : ℚ) < n := by exact_mod_cast (show 0 < n by omega)
  have e : 1 + 2 * (1 - 1 / (n : ℚ) ^ 2) = (3 * n ^ 2 - 2) / (n : ℚ) ^ 2 := by
    rw [sub_div, mul_div_cancel_right₀ _ (pow_pos hn₀ 2).ne']
    ring
  rw [e, div_div_eq_mul_div, one_mul]

variable {xs : List ℚ} (height : HeightBound xs (n + 1))

include height in
theorem local_height_safe {c : ℚ} (hc : c ≤ (n : ℚ) ^ 2 / (3 * n ^ 2 - 2)) :
    HoldsOn ⟨localFlux, c⟩ xs := by
  obtain ⟨hx, hxy, ratio⟩ := height_ratio hn
  apply local_spacing_safe _ (height_magnitudeGap hn height)
  · rwa [height_cutoff_eq hn]
  · rw [← ratio]
    exact div_nonneg hx.le (hx.trans hxy).le

variable (hm : -(((n : ℚ) - 1) / n) ∈ xs) (hp : ((n : ℚ) - 1) / n ∈ xs)
  (hy : (n : ℚ) / (n + 1) ∈ xs)

include height hm hp hy in
theorem local_height_iff (c : ℚ) :
    HoldsOn ⟨localFlux, c⟩ xs ↔ c ≤ (n : ℚ) ^ 2 / (3 * n ^ 2 - 2) := by
  obtain ⟨hx, hxy, ratio⟩ := height_ratio hn
  have gap : MagnitudeGap xs (xₙ / yₙ) := by
    rw [ratio]
    exact height_magnitudeGap hn height
  have e : 1 + 2 * (xₙ / yₙ) = (yₙ + 2 * xₙ) / yₙ := by
    rw [add_div, div_self (hx.trans hxy).ne', mul_div_assoc]
  rw [local_spacing_iff hx hxy gap hm hp hy, ← height_cutoff_eq hn, ← ratio,
    e, div_div_eq_mul_div, one_mul]

include height hm hp hy in
theorem local_levelOptimum_height :
    ∃ w, levelOptimum localFlux xs = some ((n : ℚ) ^ 2 / (3 * n ^ 2 - 2), w) :=
  optimum_of_cutoff (local_height_iff hn height hm hp hy)

theorem height_three : HeightBound [-xₙ, xₙ, yₙ] (n + 1) := by
  obtain ⟨hx, hxy, _⟩ := height_ratio hn
  have hn₀ : 0 < n := by omega
  have repr : ∃ p : ℕ, p ≤ n + 1 ∧ xₙ = (p : ℚ) / n := by
    obtain ⟨k, rfl⟩ := Nat.exists_eq_succ_of_ne_zero hn₀.ne'
    exact ⟨k, by omega, by rw [Nat.cast_succ, add_sub_cancel_right]⟩
  obtain ⟨p, hp', ep⟩ := repr
  intro a ha
  simp only [List.mem_cons, List.not_mem_nil, or_false] at ha
  rcases ha with rfl | rfl | rfl
  · exact ⟨p, n, hp', hn₀, Nat.le_succ n, by rw [abs_neg, abs_of_pos hx, ep]⟩
  · exact ⟨p, n, hp', hn₀, Nat.le_succ n, by rw [abs_of_pos hx, ep]⟩
  · exact ⟨n, n + 1, Nat.le_succ n, Nat.succ_pos n, le_rfl,
      by rw [abs_of_pos (hx.trans hxy), Nat.cast_add, Nat.cast_one]⟩

end Height

end NumSpec.Edge
