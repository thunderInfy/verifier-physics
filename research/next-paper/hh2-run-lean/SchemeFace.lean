import SchemeRun
import CaseSlower
import CaseFasterDeep
import CaseFaster
import Mathlib.Tactic.FieldSimp

/-!
# One face, for the flux of the scheme

`S` bounds `|u| + √(g h)` in the two cells of the face. A cell of depth `h` then loses less than
`h (kappa2 S ± (2 - kappa2) u) / 2` through the face, with `+` for the left and `-` for the right cell. The proof follows
Face.lean of ../hh1-run-lean: both cells are scaled to depths `1` and `t^2` and `g = 1`, and the right cell is the left
cell seen from the other side.
-/

namespace OneStep

/-- The flux in the scaled letters: the left cell has depth 1, the right cell depth `t²`, `g = 1`. Each wave counts with
half of `q - l`. Both sides are multiplied by the mean wave speed `c`. -/
theorem loss_eq {t c u v w e : ℝ} (ht : 0 < t) (hc : 0 < c)
    (hw : w = (u + t * v) / (1 + t)) (he : e = (v - u) / (1 + t)) (x y : ℝ) :
    c * ((u + t ^ 2 * v) / 2 - (x * ((-(t ^ 2 * v - u) + (w + c) * (t ^ 2 - 1)) / (2 * c)) +
      y * ((t ^ 2 * v - u - (w - c) * (t ^ 2 - 1)) / (2 * c))) / 2) =
      c * u + ((x - (w - c)) / 2 * (c * (1 - t ^ 2) + t * (1 + t) * e) +
        (y - (w + c)) / 2 * (c * (1 - t ^ 2) - t * (1 + t) * e)) / 2 := by
  have h1t : 0 < 1 + t := by linarith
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
  rw [a1, a2, hv, hu]
  linear_combination ((x - y) / 4) * hzc

/-- The left cell of depth 1 loses less than the bound. -/
theorem loss_scaled {t c u v w S : ℝ} (ht : 0 < t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2)
    (hw : w = (u + t * v) / (1 + t)) (sU : |u| + 1 ≤ S) (sV : |v| + t ≤ S) :
    (u + t ^ 2 * v) / 2 - (fix2 (w - c) (u - 1) (v - t) *
        ((-(t ^ 2 * v - u) + (w + c) * (t ^ 2 - 1)) / (2 * c)) +
      fix2 (w + c) (u + 1) (v + t) * ((t ^ 2 * v - u - (w - c) * (t ^ 2 - 1)) / (2 * c))) / 2 <
      (kappa2 * S + (2 - kappa2) * u) / 2 := by
  have h1t : 0 < 1 + t := by linarith
  obtain ⟨e, he⟩ : ∃ e, e = (v - u) / (1 + t) := ⟨_, rfl⟩
  have hv : v = e + w := by rw [he, hw]; field_simp; ring
  have hu : u = w - t * e := by rw [he, hw]; field_simp; ring
  refine lt_of_mul_lt_mul_left ?_ hc.le
  rw [loss_eq ht hc hw he]
  have x1 := half_fix2 (w - c) (u - 1) (v - t)
  have x2 := half_fix2 (w + c) (u + 1) (v + t)
  have g1 := gap_spec (w - c) (u - 1) (v - t)
  have g2 := gap_spec (w + c) (u + 1) (v + t)
  generalize (fix2 (w - c) (u - 1) (v - t) - (w - c)) / 2 = m1 at *
  generalize (fix2 (w + c) (u + 1) (v + t) - (w + c)) / 2 = m2 at *
  generalize gap (w - c) (u - 1) (v - t) = d1 at *
  generalize gap (w + c) (u + 1) (v + t) = d2 at *
  obtain ⟨a, ha⟩ : ∃ a, a = -w := ⟨_, rfl⟩
  have w0 : 1 ≤ S - u := by linarith [le_abs_self u]
  have w1 : 1 + 2 * a + 2 * t * e ≤ S - u := by linarith [neg_abs_le u]
  have w2 : t + 2 * a + (t - 1) * e ≤ S - u := by linarith [neg_abs_le v]
  have w3 : t + (1 + t) * e ≤ S - u := by linarith [le_abs_self v]
  rw [show w - c - (u - 1) = t * e + 1 - c by linarith, show v - t - (w - c) = e + c - t by linarith] at g1
  rw [show w + c - (u + 1) = t * e + c - 1 by linarith, show v + t - (w + c) = e - c + t by linarith] at g2
  rw [show w - c = -a - c by linarith] at x1
  rw [show w + c = -a + c by linarith] at x2
  have cW : 0 < c * (S - u) := mul_pos hc (by linarith)
  have cases : m1 * (c * (1 - t ^ 2) + t * (1 + t) * e) + m2 * (c * (1 - t ^ 2) - t * (1 + t) * e) <
      kappa2 * (c * (S - u)) := by
    rcases le_or_gt e 0 with h | h
    · rcases le_total t 1 with k | k
      · exact below_kappa2 cW (by linarith [slower_shallow ht hc hcc k h w0 w1 w2 g1 x1 g2 x2])
      · exact below_kappa2 cW (by linarith [slower_deep hc hcc k h w0 g1 x1 g2 x2])
    · rcases le_total t 1 with k | k
      · exact faster_shallow ht hc hcc k h w0 w1 w3 g1 x1 g2 x2
      · exact below_kappa2 cW (by linarith [faster_deep k hc hcc h w0 w1 g1 x1 g2 x2])
  linarith

theorem gap_mul {k : ℝ} (hk : 0 < k) (l p q : ℝ) : gap (k * l) (k * p) (k * q) = k * gap l p q := by
  rw [gap, gap, ← mul_sub, ← mul_sub, mul_max_of_nonneg _ _ hk.le, mul_max_of_nonneg _ _ hk.le, mul_zero]

theorem fix2_mul {k : ℝ} (hk : 0 < k) (l p q : ℝ) : fix2 (k * l) (k * p) (k * q) = k * fix2 l p q := by
  rw [fix2, fix2, gap_mul hk, abs_mul, abs_of_pos hk]
  by_cases h : gap l p q ≤ |l|
  · rw [if_pos h, if_pos (mul_le_mul_of_nonneg_left h hk.le)]
  · have pos : 0 < gap l p q := (abs_nonneg l).trans_lt (not_le.1 h)
    rw [if_neg h, if_neg fun j => h (le_of_mul_le_mul_left j hk)]
    field_simp

theorem gap_neg (l p q : ℝ) : gap (-l) (-q) (-p) = gap l p q := by
  rw [gap, gap, max_assoc, max_assoc, max_comm (-l - -q), show -p - -l = l - p by ring, show -l - -q = q - l by ring]

theorem fix2_neg (l p q : ℝ) : fix2 (-l) (-q) (-p) = fix2 l p q := by
  rw [fix2, fix2, gap_neg, abs_neg, neg_sq]

/-- **The most that the left cell loses through the face.** -/
theorem flux_upper {g S : ℝ} {U V : State} (hg : 0 < g) (hU : 0 < U.1) (hV : 0 < V.1)
    (sU : |vel U| + √(g * U.1) ≤ S) (sV : |vel V| + √(g * V.1) ≤ S) :
    (schemeFlux g U V).1 < U.1 * (kappa2 * S + (2 - kappa2) * vel U) / 2 := by
  obtain ⟨h, m⟩ := U
  obtain ⟨h', m'⟩ := V
  simp only [schemeFlux, schemeQ1, schemeQ2, strength1, strength2, uBar, cBar, vel] at *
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
    show k * u + k = k * (u + 1) by ring, show k * v + k * t = k * (v + t) by ring, fix2_mul hk, fix2_mul hk]
  have key' := mul_lt_mul_of_pos_left key (by positivity : 0 < x ^ 2 * k)
  refine (lt_of_eq_of_lt ?_ key').trans_eq (by ring)
  generalize fix2 (w - c) (u - 1) (v - t) = q
  generalize fix2 (w + c) (u + 1) (v + t) = q'
  field_simp

/-- The cell seen from the other side. -/
def flip (U : State) : State := (U.1, -U.2)

/-- Seen from the other side, the depth flux changes its sign. -/
theorem flux_flip (g : ℝ) (U V : State) : (schemeFlux g (flip V) (flip U)).1 = -(schemeFlux g U V).1 := by
  have hu : uBar (flip V) (flip U) = -uBar U V := by
    simp only [uBar, flip]
    rw [add_comm √V.1, ← neg_div]
    congr 1
    ring
  have hc : cBar g (flip V) (flip U) = cBar g U V := by simp only [cBar, flip, add_comm]
  have hv : ∀ U, vel (flip U) = -vel U := fun U => neg_div _ _
  have h1 : schemeQ1 g (flip V) (flip U) = schemeQ2 g U V := by
    rw [schemeQ1, schemeQ2, hu, hc, hv, hv, ← fix2_neg]
    simp only [flip]
    congr 1 <;> ring
  have h2 : schemeQ2 g (flip V) (flip U) = schemeQ1 g U V := by
    rw [schemeQ1, schemeQ2, hu, hc, hv, hv, ← fix2_neg]
    simp only [flip]
    congr 1 <;> ring
  rw [schemeFlux, schemeFlux, h1, h2, strength1, strength2, strength1, strength2, hu, hc]
  simp only [flip]
  ring

/-- **The most that the right cell loses through the face.** -/
theorem flux_lower {g S : ℝ} {U V : State} (hg : 0 < g) (hU : 0 < U.1) (hV : 0 < V.1)
    (sU : |vel U| + √(g * U.1) ≤ S) (sV : |vel V| + √(g * V.1) ≤ S) :
    -(schemeFlux g U V).1 < V.1 * (kappa2 * S - (2 - kappa2) * vel V) / 2 := by
  have hv : ∀ U, vel (flip U) = -vel U := fun U => neg_div _ _
  have h := flux_upper (S := S) (U := flip V) (V := flip U) hg hV hU (by rw [hv, abs_neg]; exact sV)
    (by rw [hv, abs_neg]; exact sU)
  rw [flux_flip, hv] at h
  exact h.trans_eq (by simp only [flip]; ring)

/-- **One face**: the one-face inequality holds for every `g > 0`. -/
theorem one_face {g : ℝ} (hg : 0 < g) : OneFace g := fun _ _ _ hU hV sU sV =>
  ⟨flux_upper hg hU hV sU sV, flux_lower hg hU hV sU sV⟩

end OneStep
