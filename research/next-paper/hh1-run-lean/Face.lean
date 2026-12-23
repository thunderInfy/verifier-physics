import Flux
import CaseClosing
import CaseShallow
import CaseDeep
import Mathlib.Tactic.FieldSimp

/-!
# One face

`S` bounds `|u| + √(g h)` in the two cells of the face. A cell of depth `h` then loses less than
`h (3S/2 ± u/2) / 2` through the face, with `+` for the left and `-` for the right cell.
-/

namespace OneStep

/-- The only place where `max` and `|·|` are opened: half of `q - l` is the largest of four linear expressions. -/
theorem largest_fixedSpeed (l p q : ℝ) :
    Largest ((fixedSpeed l p q - l) / 2) 0 (-l) (-p / 2) ((q - 2 * l) / 2) := by
  have h1 : |l| ≤ fixedSpeed l p q := (le_max_left _ _).trans (le_max_left _ _)
  have h2 : l - p ≤ fixedSpeed l p q := (le_max_right _ _).trans (le_max_left _ _)
  have h3 : q - l ≤ fixedSpeed l p q := le_max_right _ _
  refine ⟨?_, by linarith [le_abs_self l], by linarith [neg_abs_le l], by linarith, by linarith⟩
  unfold fixedSpeed
  rcases max_choice (max |l| (l - p)) (q - l) with h | h
  · rw [h]
    rcases max_choice |l| (l - p) with k | k
    · rw [k]
      rcases abs_choice l with j | j
      · exact .inl (by rw [j]; ring)
      · exact .inr (.inl (by rw [j]; ring))
    · exact .inr (.inr (.inl (by rw [k]; ring)))
  · exact .inr (.inr (.inr (by rw [h]; ring)))

/-- The left cell of depth 1, the right cell of depth `t²`, `g = 1`. -/
theorem loss_scaled {t c u v w S : ℝ} (ht : 0 < t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2)
    (hw : w = (u + t * v) / (1 + t)) (sU : |u| + 1 ≤ S) (sV : |v| + t ≤ S) :
    (u + t ^ 2 * v) / 2 - (fixedSpeed (w - c) (u - 1) (v - t) *
        ((-(t ^ 2 * v - u) + (w + c) * (t ^ 2 - 1)) / (2 * c)) +
      fixedSpeed (w + c) (u + 1) (v + t) * ((t ^ 2 * v - u - (w - c) * (t ^ 2 - 1)) / (2 * c))) / 2 <
      (3 / 2 * S + u / 2) / 2 := by
  have h1t : 0 < 1 + t := by linarith
  obtain ⟨e, he⟩ : ∃ e, e = (v - u) / (1 + t) := ⟨_, rfl⟩
  obtain ⟨z, hz⟩ : ∃ z, z = t * (v - u) / c := ⟨_, rfl⟩
  have hv : v = e + w := by rw [he, hw]; field_simp; ring
  have hu : u = w - t * e := by rw [he, hw]; field_simp; ring
  have hzc : z * c = t * (1 + t) * e := by rw [hz, div_mul_cancel₀ _ hc.ne', hv, hu]; ring
  have a1 : (-(t ^ 2 * v - u) + (w + c) * (t ^ 2 - 1)) / (2 * c) = -(1 - t ^ 2 + z) / 2 := by
    rw [div_eq_div_iff (by positivity) two_ne_zero, hv, hu]
    linear_combination 2 * hzc
  have a2 : (t ^ 2 * v - u - (w - c) * (t ^ 2 - 1)) / (2 * c) = -(1 - t ^ 2 - z) / 2 := by
    rw [div_eq_div_iff (by positivity) two_ne_zero, hv, hu]
    linear_combination (-2) * hzc
  rw [a1, a2]
  have m1 := largest_fixedSpeed (w - c) (u - 1) (v - t)
  have m2 := largest_fixedSpeed (w + c) (u + 1) (v + t)
  generalize fixedSpeed (w - c) (u - 1) (v - t) = x at *
  generalize fixedSpeed (w + c) (u + 1) (v + t) = y at *
  have key : (x - (w - c)) / 2 * (1 - t ^ 2 + z) + (y - (w + c)) / 2 * (1 - t ^ 2 - z) < 3 / 2 * (S - u) := by
    obtain ⟨a, ha⟩ : ∃ a, a = -w := ⟨_, rfl⟩
    have w0 : 1 ≤ S - u := by linarith [le_abs_self u]
    have w1 : 1 + 2 * a + 2 * t * e ≤ S - u := by linarith [neg_abs_le u]
    have w2 : t + 2 * a + (t - 1) * e ≤ S - u := by linarith [neg_abs_le v]
    have w3 : t + (1 + t) * e ≤ S - u := by linarith [le_abs_self v]
    rw [show -(w - c) = a + c by linarith, show -(u - 1) / 2 = (1 + a + t * e) / 2 by linarith,
      show (v - t - 2 * (w - c)) / 2 = (a + e + 2 * c - t) / 2 by linarith] at m1
    rw [show -(w + c) = a - c by linarith, show -(u + 1) / 2 = (a + t * e - 1) / 2 by linarith,
      show (v + t - 2 * (w + c)) / 2 = (a + e + t - 2 * c) / 2 by linarith] at m2
    rcases le_or_gt e 0 with h | h
    · exact closing ht hc hcc hzc h w0 w2 m1 m2
    · rcases le_total t 1 with k | k
      · exact shallow ht hc hcc k hzc h w0 w1 w3 m1 m2
      · exact deep k hc hcc hzc h w0 w1 w3 m1 m2
  have total : (u + t ^ 2 * v) / 2 - (x * (-(1 - t ^ 2 + z) / 2) + y * (-(1 - t ^ 2 - z) / 2)) / 2 =
      u + ((x - (w - c)) / 2 * (1 - t ^ 2 + z) + (y - (w + c)) / 2 * (1 - t ^ 2 - z)) / 2 := by
    rw [hv, hu]
    linear_combination (-1 / 2) * hzc
  rw [total]
  linarith

theorem fixedSpeed_mul {k : ℝ} (hk : 0 < k) (l p q : ℝ) :
    fixedSpeed (k * l) (k * p) (k * q) = k * fixedSpeed l p q := by
  unfold fixedSpeed
  rw [abs_mul, abs_of_pos hk, ← mul_sub, ← mul_sub, ← mul_max_of_nonneg _ _ hk.le, ← mul_max_of_nonneg _ _ hk.le]

theorem fixedSpeed_neg (l p q : ℝ) : fixedSpeed (-l) (-q) (-p) = fixedSpeed l p q := by
  unfold fixedSpeed
  rw [abs_neg, max_assoc, max_assoc, max_comm (-l - -q), show -p - -l = l - p by ring, show -l - -q = q - l by ring]

/-- **The most that the left cell loses through the face.** -/
theorem flux_upper {g S : ℝ} {U V : State} (hg : 0 < g) (hU : 0 < U.1) (hV : 0 < V.1)
    (sU : |vel U| + √(g * U.1) ≤ S) (sV : |vel V| + √(g * V.1) ≤ S) :
    hh1.numericalFlux.1.value (pairEnv g U V) < U.1 * (3 / 2 * S + vel U / 2) / 2 := by
  obtain ⟨h, m⟩ := U
  obtain ⟨h', m'⟩ := V
  rw [flux_fst]
  simp only [q1, q2, strength1, strength2, uBar, cBar, vel] at *
  -- `x`, `x t` are the roots of the depths, `k` is the wave speed of the left cell, `k c` the mean one
  obtain ⟨x, hx, rfl⟩ : ∃ x, 0 < x ∧ h = x ^ 2 := ⟨√h, Real.sqrt_pos.2 hU, (Real.sq_sqrt hU.le).symm⟩
  obtain ⟨y, hy, rfl⟩ : ∃ y, 0 < y ∧ h' = y ^ 2 := ⟨√h', Real.sqrt_pos.2 hV, (Real.sq_sqrt hV.le).symm⟩
  obtain ⟨r, hr, rfl⟩ : ∃ r, 0 < r ∧ g = r ^ 2 := ⟨√g, Real.sqrt_pos.2 hg, (Real.sq_sqrt hg.le).symm⟩
  obtain ⟨t, ht, rfl⟩ : ∃ t, 0 < t ∧ y = x * t := ⟨y / x, div_pos hy hx, by field_simp⟩
  obtain ⟨k, hk, ek⟩ : ∃ k, 0 < k ∧ k = r * x := ⟨_, mul_pos hr hx, rfl⟩
  obtain ⟨c, hc⟩ : ∃ c, c = √((1 + t ^ 2) / 2) := ⟨_, rfl⟩
  have c0 : 0 < c := by rw [hc]; positivity
  have hcc : 2 * c ^ 2 = 1 + t ^ 2 := by rw [hc, Real.sq_sqrt (by positivity)]; ring
  obtain ⟨u, rfl⟩ : ∃ u, m = x ^ 2 * (k * u) := ⟨m / (x ^ 2 * k), by field_simp⟩
  obtain ⟨v, rfl⟩ : ∃ v, m' = (x * t) ^ 2 * (k * v) := ⟨m' / ((x * t) ^ 2 * k), by field_simp⟩
  obtain ⟨s, rfl⟩ : ∃ s, S = k * s := ⟨S / k, by field_simp⟩
  have r1 : √(r ^ 2 * x ^ 2) = k := by rw [← mul_pow, ← ek, Real.sqrt_sq hk.le]
  have r2 : √(r ^ 2 * (x * t) ^ 2) = k * t := by
    rw [← mul_pow, ← mul_assoc, ← ek, Real.sqrt_sq (by positivity)]
  have r3 : √(r ^ 2 * (x ^ 2 + (x * t) ^ 2) / 2) = k * c := by
    rw [show r ^ 2 * (x ^ 2 + (x * t) ^ 2) / 2 = k ^ 2 * ((1 + t ^ 2) / 2) by rw [ek]; ring,
      Real.sqrt_mul (by positivity), Real.sqrt_sq hk.le, ← hc]
  have v1 : x ^ 2 * (k * u) / x ^ 2 = k * u := by field_simp
  have v2 : (x * t) ^ 2 * (k * v) / (x * t) ^ 2 = k * v := by field_simp
  have mean : (x ^ 2 * (k * u) / x + (x * t) ^ 2 * (k * v) / (x * t)) / (x + x * t) =
      k * ((u + t * v) / (1 + t)) := by field_simp
  rw [v1, r1, abs_mul, abs_of_pos hk] at sU
  rw [v2, r2, abs_mul, abs_of_pos hk] at sV
  have key := loss_scaled ht c0 hcc rfl (le_of_mul_le_mul_left (by linarith) hk : |u| + 1 ≤ s)
    (le_of_mul_le_mul_left (by linarith) hk : |v| + t ≤ s)
  rw [Real.sqrt_sq hx.le, Real.sqrt_sq (by positivity : 0 ≤ x * t), mean, r1, r2, r3, v1, v2]
  generalize (u + t * v) / (1 + t) = w at *
  rw [← mul_sub, ← mul_add, show k * u - k = k * (u - 1) by ring, show k * v - k * t = k * (v - t) by ring,
    show k * u + k = k * (u + 1) by ring, show k * v + k * t = k * (v + t) by ring, fixedSpeed_mul hk,
    fixedSpeed_mul hk]
  have key' := mul_lt_mul_of_pos_left key (by positivity : 0 < x ^ 2 * k)
  refine (lt_of_eq_of_lt ?_ key').trans_eq (by ring)
  generalize fixedSpeed (w - c) (u - 1) (v - t) = q
  generalize fixedSpeed (w + c) (u + 1) (v + t) = q'
  field_simp

/-- The cell seen from the other side. -/
def flip (U : State) : State := (U.1, -U.2)

/-- Seen from the other side, the depth flux changes its sign. -/
theorem flux_flip (g : ℝ) (U V : State) : hh1.numericalFlux.1.value (pairEnv g (flip V) (flip U)) =
    -hh1.numericalFlux.1.value (pairEnv g U V) := by
  have hu : uBar (flip V) (flip U) = -uBar U V := by
    simp only [uBar, flip]
    rw [add_comm √V.1, ← neg_div]
    congr 1
    ring
  have hc : cBar g (flip V) (flip U) = cBar g U V := by simp only [cBar, flip, add_comm]
  have hv : ∀ U, vel (flip U) = -vel U := fun U => neg_div _ _
  have h1 : q1 g (flip V) (flip U) = q2 g U V := by
    rw [q1, q2, hu, hc, hv, hv, ← fixedSpeed_neg]
    simp only [flip]
    congr 1 <;> ring
  have h2 : q2 g (flip V) (flip U) = q1 g U V := by
    rw [q1, q2, hu, hc, hv, hv, ← fixedSpeed_neg]
    simp only [flip]
    congr 1 <;> ring
  rw [flux_fst, flux_fst, h1, h2, strength1, strength2, strength1, strength2, hu, hc]
  simp only [flip]
  ring

/-- **The most that the right cell loses through the face.** -/
theorem flux_lower {g S : ℝ} {U V : State} (hg : 0 < g) (hU : 0 < U.1) (hV : 0 < V.1)
    (sU : |vel U| + √(g * U.1) ≤ S) (sV : |vel V| + √(g * V.1) ≤ S) :
    -hh1.numericalFlux.1.value (pairEnv g U V) < V.1 * (3 / 2 * S - vel V / 2) / 2 := by
  have hv : ∀ U, vel (flip U) = -vel U := fun U => neg_div _ _
  have h := flux_upper (S := S) (U := flip V) (V := flip U) hg hV hU (by rw [hv, abs_neg]; exact sV)
    (by rw [hv, abs_neg]; exact sU)
  rw [flux_flip, hv] at h
  exact h.trans_eq (by simp only [flip]; ring)

/-- **One face**, in the words of the file: `S` bounds its speed in both cells. -/
theorem one_face {g S : ℝ} {U V : State} (hg : 0 < g) (hU : 0 < U.1) (hV : 0 < V.1)
    (sU : |U.2 / U.1| + √(g * U.1) ≤ S) (sV : |V.2 / V.1| + √(g * V.1) ≤ S) :
    hh1.numericalFlux.1.value (pairEnv g U V) < U.1 * (3 / 2 * S + U.2 / U.1 / 2) / 2 ∧
      -hh1.numericalFlux.1.value (pairEnv g U V) < V.1 * (3 / 2 * S - V.2 / V.1 / 2) / 2 :=
  ⟨flux_upper hg hU hV sU sV, flux_lower hg hU hV sU sV⟩

end OneStep
