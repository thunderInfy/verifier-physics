namespace NumSpec.Edge

open Paper

def MagnitudeGap (xs : List ℚ) (ρ : ℚ) : Prop :=
  ∀ a ∈ xs, ∀ b ∈ xs, |a| < |b| → |a| ≤ ρ * |b|

private theorem listed_speed {xs : List ℚ} {p z : ℚ} (hp : p ∈ xs) (hz : z ∈ xs) :
    ∃ a ∈ xs, speed p z = |a| := by
  rcases le_total |p| |z| with h | h
  · exact ⟨z, hz, max_eq_right h⟩
  · exact ⟨p, hp, max_eq_left h⟩

-- Orient by speed so the error uses the slower endpoint, even on a decreasing center move.
private theorem spacing_increment {xs : List ℚ} {ρ p q z : ℚ}
    (hρ : 0 ≤ ρ) (gap : MagnitudeGap xs ρ)
    (hp : p ∈ xs) (hq : q ∈ xs) (hz : z ∈ xs) (hs : speed p z ≤ speed q z) :
    |g z q - g z p| ≤ (1 + 2 * ρ) * speed q z * |q - p| := by
  have ht : 0 ≤ speed q z := (abs_nonneg q).trans (le_max_left _ _)
  have err : (speed q z - speed p z) * |p - z| ≤ |q - p| * (2 * (ρ * speed q z)) := by
    rcases hs.eq_or_lt with he | hlt
    · rw [he, sub_self, zero_mul]
      exact mul_nonneg (abs_nonneg _) (mul_nonneg zero_le_two (mul_nonneg hρ ht))
    obtain ⟨a, ha, ea⟩ := listed_speed hp hz
    obtain ⟨b, hb, eb⟩ := listed_speed hq hz
    have small : speed p z ≤ ρ * speed q z := by
      rw [ea, eb] at hlt ⊢
      exact gap a ha b hb hlt
    have dist : |p - z| ≤ 2 * (ρ * speed q z) := by
      obtain ⟨u, v⟩ := max_le_iff.mp small
      rw [two_mul]
      exact (abs_sub p z).trans (add_le_add u v)
    have diff : speed q z - speed p z ≤ |q - p| :=
      (max_sub_max_le_max |q| |z| |p| |z|).trans
        (max_le (abs_sub_abs_le_abs_sub q p) ((sub_self _).le.trans (abs_nonneg _)))
    exact mul_le_mul diff dist (abs_nonneg _) (abs_nonneg _)
  rw [show g z q - g z p = speed q z * (q - p) +
      (speed q z - speed p z) * (p - z) by unfold g; ring]
  refine (abs_add_le _ _).trans ?_
  rw [abs_mul, abs_mul, abs_of_nonneg ht, abs_of_nonneg (sub_nonneg.mpr hs)]
  linarith only [err]

private theorem spacing_step {xs : List ℚ} {ρ c r p q z : ℚ}
    (hρ : 0 ≤ ρ) (gap : MagnitudeGap xs ρ) (hc : c ≤ 1 / (1 + 2 * ρ))
    (hr : 0 < r) (hp : p ∈ xs) (hq : q ∈ xs) (hz : z ∈ xs) (hpq : p ≤ q)
    (bp : r * |p| ≤ c) (bq : r * |q| ≤ c) (bz : r * |z| ≤ c) :
    r * (g z q - g z p) ≤ q - p := by
  have pos : 0 < 1 + 2 * ρ := by linarith
  have bound {x y : ℚ} (hx : x ∈ xs) (hy : y ∈ xs)
      (by' : r * |y| ≤ c) (hs : speed x z ≤ speed y z) :
      r * |g z y - g z x| ≤ |y - x| := by
    have box : r * speed y z ≤ c := by
      rw [speed, mul_max_of_nonneg _ _ hr.le]
      exact max_le by' bz
    have scale := (le_div_iff₀ pos).mp (box.trans hc)
    apply (mul_le_mul_of_nonneg_left (spacing_increment hρ gap hx hy hz hs) hr.le).trans
    linarith only [mul_le_mul_of_nonneg_right scale (abs_nonneg (y - x))]
  have step : r * |g z q - g z p| ≤ |q - p| := by
    rcases le_total (speed p z) (speed q z) with hs | hs
    · exact bound hp hq bq hs
    rw [abs_sub_comm, abs_sub_comm q p]
    exact bound hq hp bp hs
  rw [abs_of_nonneg (sub_nonneg.mpr hpq)] at step
  exact (mul_le_mul_of_nonneg_left (le_abs_self _) hr.le).trans step

theorem local_spacing_safe {xs : List ℚ} {ρ c : ℚ}
    (hρ : 0 ≤ ρ) (gap : MagnitudeGap xs ρ) (hc : c ≤ 1 / (1 + 2 * ρ)) :
    HoldsOn ⟨localFlux, c⟩ xs := by
  by_contra h
  obtain ⟨⟨r, ⟨a, p, b⟩, ⟨A, q, B⟩⟩, ⟨ha, hp, hb⟩, ⟨_, hq, _⟩, hw⟩ :=
    (not_holdsOn_iff _ _).mp h
  simp only [check, decide_eq_true_eq, inBox, ordered] at hw
  obtain ⟨hr, ⟨ba, bp, bb⟩, ⟨_, bq, _⟩, ⟨oa, op, ob⟩, drop⟩ := hw
  have move {z : ℚ} (hz : z ∈ xs) (bz : r * |z| ≤ c) :
      r * (threeG q z - threeG p z) ≤ q - p :=
    spacing_step hρ gap hc hr hp hq hz op bp bq bz
  apply drop.not_ge
  calc
    H localFlux r (a, p, b) ≤ H localFlux r (a, q, b) := by
      rw [← sub_nonneg, center_change]
      linarith only [move ha ba, move hb bb]
    _ ≤ H localFlux r (A, q, B) :=
      sub_le_sub_left (mul_le_mul_of_nonneg_left
        (sub_le_sub (local_anti _ ob) (local_mono _ oa)) hr.le) _

theorem local_spacing_iff {xs : List ℚ} {x y : ℚ} (hx : 0 < x) (hxy : x < y)
    (gap : MagnitudeGap xs (x / y)) (hm : -x ∈ xs) (hp : x ∈ xs) (hy : y ∈ xs) (c : ℚ) :
    HoldsOn ⟨localFlux, c⟩ xs ↔ c ≤ y / (y + 2 * x) := by
  have hy₀ := hx.trans hxy
  constructor
  · intro h
    have sub : [-x, x, y] ⊆ xs := by simp [hm, hp, hy]
    have lift {u : Triple ℚ} (hu : OnLevels [-x, x, y] u) : OnLevels xs u :=
      ⟨sub hu.1, sub hu.2.1, sub hu.2.2⟩
    exact (local_three_iff hx hxy c).mp fun r hr u v hu hv => h r hr u v (lift hu) (lift hv)
  · intro hc
    apply local_spacing_safe (div_nonneg hx.le hy₀.le) gap
    have eq : 1 + 2 * (x / y) = (y + 2 * x) / y := by
      rw [add_div, div_self hy₀.ne', mul_div_assoc]
    rw [eq, div_div_eq_mul_div, one_mul]
    exact hc

private theorem optimum_of_cutoff {xs : List ℚ} {t : ℚ}
    (cut : ∀ c : ℚ, HoldsOn ⟨localFlux, c⟩ xs ↔ c ≤ t) :
    ∃ w, levelOptimum localFlux xs = some (t, w) := by
  cases h : levelOptimum localFlux xs with
  | none =>
    have bad := (cut (t + 1)).mp ((levelOptimum_none_iff _ _).mp h _)
    exact absurd bad (by simp)
  | some pair =>
    obtain ⟨r, w⟩ := pair
    obtain ⟨_, _, _, _, spec⟩ := levelOptimum_spec h
    have eq := le_antisymm ((cut r).mp ((spec r).1.mpr le_rfl))
      ((spec t).1.mp ((cut t).mpr le_rfl))
    exact ⟨w, by rw [eq]⟩

theorem local_levelOptimum_spacing {xs : List ℚ} {x y : ℚ} (hx : 0 < x) (hxy : x < y)
    (gap : MagnitudeGap xs (x / y)) (hm : -x ∈ xs) (hp : x ∈ xs) (hy : y ∈ xs) :
    ∃ w, levelOptimum localFlux xs = some (y / (y + 2 * x), w) :=
  optimum_of_cutoff (local_spacing_iff hx hxy gap hm hp hy)

section Uniform

variable {xs : List ℚ} {n : ℕ} {h : ℚ} (hn : 1 ≤ n) (hh : 0 < h)
  (grid : ∀ a ∈ xs, ∃ k : ℕ, k ≤ n ∧ |a| = k * h)

include hn hh grid

theorem uniform_magnitudeGap : MagnitudeGap xs (((n : ℚ) - 1) / n) := by
  intro a ha b hb hab
  obtain ⟨j, _, hj⟩ := grid a ha
  obtain ⟨k, hk, ek⟩ := grid b hb
  rw [hj, ek] at hab ⊢
  have hjk : j < k := by exact_mod_cast (lt_of_mul_lt_mul_right hab hh.le)
  have step : (j : ℚ) + 1 ≤ k := by exact_mod_cast Nat.succ_le_of_lt hjk
  have top : (k : ℚ) ≤ n := by exact_mod_cast hk
  have hn₀ : (0 : ℚ) < n := by exact_mod_cast (show 0 < n by omega)
  rw [← mul_assoc]
  apply mul_le_mul_of_nonneg_right _ hh.le
  rw [div_mul_eq_mul_div, le_div_iff₀ hn₀]
  linarith only [mul_le_mul_of_nonneg_left step hn₀.le, top]

variable (hm : -(((n : ℚ) - 1) * h) ∈ xs) (hp : ((n : ℚ) - 1) * h ∈ xs)
  (hy : (n : ℚ) * h ∈ xs)

include hm hp hy

theorem local_uniform_iff (c : ℚ) :
    HoldsOn ⟨localFlux, c⟩ xs ↔ c ≤ (n : ℚ) / (3 * n - 2) := by
  have uniformGap := uniform_magnitudeGap hn hh grid
  rcases hn.eq_or_lt with rfl | hlt
  · norm_num at hp hy uniformGap ⊢
    constructor
    · intro hc
      have hz : |(0 : ℚ)| ≤ h := by simpa using hh.le
      rw [← div_self hh.ne']
      apply secant_bound hc hp hy hp hh hh hz hz hh
      simp [threeG, abs_of_pos hh, max_eq_left hh.le]
    · intro hc
      exact local_spacing_safe le_rfl uniformGap (by simpa using hc)
  have hn' : (1 : ℚ) < n := by exact_mod_cast hlt
  have hx : 0 < ((n : ℚ) - 1) * h := mul_pos (sub_pos.mpr hn') hh
  have hxy : ((n : ℚ) - 1) * h < n * h := mul_lt_mul_of_pos_right (by linarith) hh
  have gap : MagnitudeGap xs ((((n : ℚ) - 1) * h) / (n * h)) := by
    rw [mul_div_mul_right _ _ hh.ne']
    exact uniformGap
  rw [local_spacing_iff hx hxy gap hm hp hy,
    show (n : ℚ) * h + 2 * ((n - 1) * h) = (3 * n - 2) * h by ring,
    mul_div_mul_right _ _ hh.ne']

theorem local_levelOptimum_uniform :
    ∃ w, levelOptimum localFlux xs = some ((n : ℚ) / (3 * n - 2), w) :=
  optimum_of_cutoff (local_uniform_iff hn hh grid hm hp hy)

end Uniform

theorem uniform_cutoff_error {n : ℕ} (hn : 1 ≤ n) :
    (n : ℚ) / (3 * n - 2) - 1 / 3 = 2 / (3 * (3 * n - 2)) := by
  have hn' : (1 : ℚ) ≤ n := by exact_mod_cast hn
  have hd : 3 * (n : ℚ) - 2 ≠ 0 := by linarith
  rw [div_sub_div _ _ hd (by norm_num : (3 : ℚ) ≠ 0), mul_comm (3 * (n : ℚ) - 2) 3]
  congr 1
  ring

end NumSpec.Edge
