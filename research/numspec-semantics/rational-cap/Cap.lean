namespace NumSpec.Edge

open Paper

/-- Bound the diameter of the listed states strictly below each listed speed. -/
def SignedSpan (xs : List ℚ) (ρ : ℚ) : Prop :=
  ∀ a ∈ xs, ∀ b ∈ xs, ∀ y ∈ xs, |a| < |y| → |b| < |y| → |a - b| ≤ 2 * ρ * |y|

-- Orient by speed. Only a strict speed increase needs a span bound.
private theorem span_increment {xs : List ℚ} {ρ p q z : ℚ}
    (hρ : 0 ≤ ρ) (span : SignedSpan xs ρ)
    (hp : p ∈ xs) (hq : q ∈ xs) (hz : z ∈ xs) (hs : speed p z ≤ speed q z) :
    |g z q - g z p| ≤ (1 + 2 * ρ) * speed q z * |q - p| := by
  have ht : 0 ≤ speed q z := (abs_nonneg q).trans (le_max_left _ _)
  have err : (speed q z - speed p z) * |p - z| ≤ |q - p| * (2 * ρ * speed q z) := by
    rcases hs.eq_or_lt with he | hlt
    · rw [he, sub_self, zero_mul]
      exact mul_nonneg (abs_nonneg _) (mul_nonneg (mul_nonneg zero_le_two hρ) ht)
    have small : speed p z < |q| :=
      (lt_max_iff.mp hlt).resolve_right (not_lt_of_ge (le_max_right _ _))
    have dist : |p - z| ≤ 2 * ρ * speed q z := by
      obtain ⟨sp, sz⟩ := max_lt_iff.mp small
      rw [speed, max_eq_left sz.le]
      exact span p hp z hz q hq sp sz
    have diff : speed q z - speed p z ≤ |q - p| :=
      (max_sub_max_le_max |q| |z| |p| |z|).trans
        (max_le (abs_sub_abs_le_abs_sub q p) ((sub_self _).le.trans (abs_nonneg _)))
    exact mul_le_mul diff dist (abs_nonneg _) (abs_nonneg _)
  rw [show g z q - g z p = speed q z * (q - p) +
      (speed q z - speed p z) * (p - z) by unfold g; ring]
  refine (abs_add_le _ _).trans ?_
  rw [abs_mul, abs_mul, abs_of_nonneg ht, abs_of_nonneg (sub_nonneg.mpr hs)]
  linarith only [err]

theorem local_span_safe {xs : List ℚ} {ρ c : ℚ}
    (hρ : 0 ≤ ρ) (span : SignedSpan xs ρ) (hc : c ≤ 1 / (1 + 2 * ρ)) :
    HoldsOn ⟨localFlux, c⟩ xs := by
  by_contra h
  obtain ⟨⟨r, ⟨a, p, b⟩, ⟨A, q, B⟩⟩, ⟨ha, hp, hb⟩, ⟨_, hq, _⟩, hw⟩ :=
    (not_holdsOn_iff _ _).mp h
  simp only [check, decide_eq_true_eq, inBox, ordered] at hw
  obtain ⟨hr, ⟨ba, bp, bb⟩, ⟨_, bq, _⟩, ⟨oa, op, ob⟩, drop⟩ := hw
  have move {z : ℚ} (hz : z ∈ xs) (bz : r * |z| ≤ c) :
      r * (threeG q z - threeG p z) ≤ q - p := by
    have bound {x y : ℚ} (hx : x ∈ xs) (hy : y ∈ xs)
        (by' : r * |y| ≤ c) (hs : speed x z ≤ speed y z) :
        r * |g z y - g z x| ≤ |y - x| := by
      have box : r * speed y z ≤ c := by
        rw [speed, mul_max_of_nonneg _ _ hr.le]
        exact max_le by' bz
      have scale := (le_div_iff₀ (show 0 < 1 + 2 * ρ by linarith)).mp (box.trans hc)
      apply (mul_le_mul_of_nonneg_left (span_increment hρ span hx hy hz hs) hr.le).trans
      linarith only [mul_le_mul_of_nonneg_right scale (abs_nonneg (y - x))]
    have step : r * |g z q - g z p| ≤ |q - p| := by
      rcases le_total (speed p z) (speed q z) with hs | hs
      · exact bound hp hq bq hs
      rw [abs_sub_comm, abs_sub_comm q p]
      exact bound hq hp bp hs
    rw [abs_of_nonneg (sub_nonneg.mpr op)] at step
    exact (mul_le_mul_of_nonneg_left (le_abs_self _) hr.le).trans step
  apply drop.not_ge
  calc
    H localFlux r (a, p, b) ≤ H localFlux r (a, q, b) := by
      rw [← sub_nonneg, center_change]
      linarith only [move ha ba, move hb bb]
    _ ≤ H localFlux r (A, q, B) :=
      sub_le_sub_left (mul_le_mul_of_nonneg_left
        (sub_le_sub (local_anti _ ob) (local_mono _ oa)) hr.le) _

private def capStates : List ℚ :=
  [-4, -3, -2, -3/2, -4/3, -1, -4/5, -3/4, -2/3, -3/5, -4/7, -1/2, -3/7,
   -2/5, -1/3, -2/7, -1/4, -1/5, -1/6, -1/7, 0, 1/7, 1/6, 1/5, 1/4, 2/7,
   1/3, 2/5, 3/7, 1/2, 3/5, 2/3, 3/4, 1, 3/2, 2, 3]

private theorem cap_cover : levels 64 ⊆ capStates := by decide +kernel

private theorem cap_bounds :
    ∀ y ∈ capStates, ∀ a ∈ capStates, |a| < |y| →
      if |y| = 3/5 then -4/7 ≤ a ∧ a ≤ 1/2 else |a| ≤ 15/16 * |y| := by
  decide +kernel

private theorem cap_span : SignedSpan (levels 64) (15/16) := by
  intro a ha b hb y hy hya hyb
  have bounds := cap_bounds y (cap_cover hy)
  have u := bounds a (cap_cover ha) hya
  have v := bounds b (cap_cover hb) hyb
  by_cases h : |y| = 3/5
  · rw [if_pos h] at u v
    rw [h, abs_le]
    constructor <;> linarith
  rw [if_neg h] at u v
  rw [mul_assoc, two_mul]
  exact (abs_sub a b).trans (add_le_add u v)

private def capWitness (c : ℚ) : Witness :=
  ⟨c / (4/5), (3/4, -4/5, 3/4), (3/4, -3/4, 3/4)⟩

private theorem cap_failure {c : ℚ} (hc : 8/23 < c) :
    ¬ HoldsOn ⟨localFlux, c⟩ (levels 62) := by
  have mem : (3/4 : ℚ) ∈ levels 62 ∧ (-4/5 : ℚ) ∈ levels 62 ∧ (-3/4 : ℚ) ∈ levels 62 :=
    by decide +kernel
  obtain ⟨hz, hp, hq⟩ := mem
  refine (not_holdsOn_iff _ _).mpr
    ⟨capWitness c, ⟨hz, hp, hz⟩, ⟨hz, hq, hz⟩, ?_⟩
  rw [check, decide_eq_true_eq]
  norm_num [capWitness, inBox, ordered, H, local_eval, threeG, max_def]
  repeat' first | constructor | linarith only [hc]

theorem local_cap_iff (c : ℚ) :
    HoldsOn ⟨Paper.localFlux, c⟩ (levels 64) ↔ c ≤ 8/23 := by
  constructor
  · intro h
    exact le_of_not_gt fun hc =>
      cap_failure hc (refineBound_restrict (levels_subset (by decide : 62 ≤ 64)) h)
  · intro hc
    apply local_span_safe (by norm_num) cap_span
    norm_num
    exact hc

theorem localLeast_cap_iff (c : ℚ) :
    (∃ N, localLeast c = some N ∧ N ≤ 64) ↔ 8/23 < c := by
  rcases le_or_gt c (1/3) with hc | hc
  · rw [(localLeast_none_iff c).mpr hc]
    simp [show ¬ 8/23 < c by linarith]
  obtain ⟨N, result, _, spec⟩ := localLeast_spec hc
  rw [result]
  simp only [Option.some.injEq, exists_eq_left']
  rw [← spec 64, ← not_le, ← local_cap_iff, ← searchQuadratic_none_iff]
  constructor
  · rintro ⟨w, hit, _⟩
    rw [hit]
    exact Option.some_ne_none _
  · intro found
    obtain ⟨w, hit⟩ := Option.ne_none_iff_exists'.mp found
    exact ⟨w, hit, searchQuadratic_sound hit⟩

end NumSpec.Edge
