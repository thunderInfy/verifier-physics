import Mathlib.Data.Fin.VecNotation
import Mathlib.Data.Real.Sqrt
import Mathlib.Data.ZMod.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
# 1D Euler, ideal gas, Rusanov flux: one step keeps density and pressure positive iff `lam * max s <= 1`

The scheme, the hand proof and the limits are in research/euler-positivity/RESULT.md. First order in space, one forward Euler step,
the periodic grid `ZMod N`, `lam = dt/dx`, values in any linearly ordered field `K` (so the rationals and the reals).
Face `j` is between cells `j` and `j + 1`.

Square roots are not functions here: `c j` is any value with `0 <= c j` and `rho_j * c_j ^ 2 = gamma * p_j` (`IsSound`). Over a field
without square roots, such as the rationals, the statements speak only of states whose sound speeds are in the field. Over the reals
that is every positive state, and `positive_iff_real` states the result with `Real.sqrt` and no `c`.

Division: `x / 0 = 0` in Lean. The theorems divide by `2`, by densities and (in the witness) by `gamma`, `gamma - 1`, `lam` and
`C`, all positive under their hypotheses.

* `sufficient`: any `N >= 1`; if `lam * s_j <= 1` in every cell, the new densities and pressures are positive.
* `sharp`: for `N >= 2`, every `gamma > 1`, `lam > 0` and `C > 1`, there is a positive state with `lam * s_j = C` in every cell
  and a negative new density.
* `positive_iff`: for `N >= 2`, `lam * s_j <= C` in every cell keeps every positive state positive iff `C <= 1`; and for every
  `C > 0` there is a positive, non-constant state with `lam * s_j = C` in every cell, so neither side is about an empty set.

Check it with `lake env lean` from lean/. There is no lakefile entry: this file is not part of the PhysVerify library.
The output is in EulerPositivity.check.txt.
-/

namespace EulerPositivity

/-- The conserved values of one cell: density, momentum, total energy. -/
structure Cell (K : Type*) where
  rho : K
  m : K
  E : K

section Scheme
variable {K : Type*} [Field K]

/-- Velocity. -/
def vel (q : Cell K) : K := q.m / q.rho

/-- Pressure of an ideal gas. -/
def pressure (g : K) (q : Cell K) : K := (g - 1) * (q.E - q.m ^ 2 / (2 * q.rho))

/-- The Euler flux `(m, m u + p, u (E + p))`. -/
def flux (g : K) (q : Cell K) : Cell K :=
  ⟨q.m, q.m * vel q + pressure g q, vel q * (q.E + pressure g q)⟩

/-- One component of the Rusanov flux: mean of the two fluxes minus `a / 2` times the jump. -/
def rusanov (a fl fr ql qr : K) : K := (fl + fr) / 2 - a / 2 * (qr - ql)

variable [LinearOrder K] {N : ℕ}

/-- `s_j = |u_j| + c_j`. -/
def speed (U : ZMod N → Cell K) (c : ZMod N → K) (j : ZMod N) : K := |vel (U j)| + c j

/-- The wave speed of face `j`. -/
def faceSpeed (U : ZMod N → Cell K) (c : ZMod N → K) (j : ZMod N) : K := max (speed U c j) (speed U c (j + 1))

/-- The numerical flux at face `j`. -/
def faceFlux (g : K) (U : ZMod N → Cell K) (c : ZMod N → K) (j : ZMod N) : Cell K :=
  let a := faceSpeed U c j
  let l := U j
  let r := U (j + 1)
  ⟨rusanov a (flux g l).rho (flux g r).rho l.rho r.rho,
   rusanov a (flux g l).m (flux g r).m l.m r.m,
   rusanov a (flux g l).E (flux g r).E l.E r.E⟩

/-- One forward Euler step. -/
def step (g lam : K) (U : ZMod N → Cell K) (c : ZMod N → K) (i : ZMod N) : Cell K :=
  ⟨(U i).rho - lam * ((faceFlux g U c i).rho - (faceFlux g U c (i - 1)).rho),
   (U i).m - lam * ((faceFlux g U c i).m - (faceFlux g U c (i - 1)).m),
   (U i).E - lam * ((faceFlux g U c i).E - (faceFlux g U c (i - 1)).E)⟩

/-- Density and pressure are positive in every cell. -/
def IsPositive (g : K) (U : ZMod N → Cell K) : Prop := ∀ j, 0 < (U j).rho ∧ 0 < pressure g (U j)

/-- `c` holds the sound speeds of `U`: `c_j = sqrt (gamma p_j / rho_j)`, written without the root. -/
def IsSound (g : K) (U : ZMod N → Cell K) (c : ZMod N → K) : Prop :=
  ∀ j, 0 ≤ c j ∧ (U j).rho * c j ^ 2 = g * pressure g (U j)

end Scheme

variable {K : Type*} [Field K] [LinearOrder K] [IsStrictOrderedRing K]

/-! ## The set of positive states -/

/-- Positive density and positive internal energy `E - m^2 / (2 rho)`. -/
def Good (r m E : K) : Prop := 0 < r ∧ 0 < E - m ^ 2 / (2 * r)

theorem Good.smul {r m E k : K} (h : Good r m E) (hk : 0 < k) : Good (k * r) (k * m) (k * E) := by
  obtain ⟨hr, he⟩ := h
  refine ⟨mul_pos hk hr, ?_⟩
  have : k * E - (k * m) ^ 2 / (2 * (k * r)) = k * (E - m ^ 2 / (2 * r)) := by
    field_simp
  rw [this]
  exact mul_pos hk he

theorem Good.add {r m E r' m' E' : K} (h : Good r m E) (h' : Good r' m' E') :
    Good (r + r') (m + m') (E + E') := by
  obtain ⟨hr, he⟩ := h
  obtain ⟨hr', he'⟩ := h'
  have hs : 0 < r + r' := add_pos hr hr'
  refine ⟨hs, ?_⟩
  have : E + E' - (m + m') ^ 2 / (2 * (r + r')) = (E - m ^ 2 / (2 * r)) + (E' - m' ^ 2 / (2 * r'))
      + (r * m' - r' * m) ^ 2 / (2 * r * r' * (r + r')) := by
    field_simp
    ring
  rw [this]
  have : 0 ≤ (r * m' - r' * m) ^ 2 / (2 * r * r' * (r + r')) := by positivity
  linarith

/-- A nonnegative multiple of a good state may be added to a good state. -/
theorem Good.add_smul {r m E r' m' E' k : K} (h : Good r m E) (h' : Good r' m' E') (hk : 0 ≤ k) :
    Good (k * r' + r) (k * m' + m) (k * E' + E) := by
  rcases hk.eq_or_lt with rfl | hk
  · simpa using h
  · exact (h'.smul hk).add h

theorem good_iff {g : K} (hg : 1 < g) (q : Cell K) :
    Good q.rho q.m q.E ↔ 0 < q.rho ∧ 0 < pressure g q := by
  unfold Good pressure
  rw [mul_pos_iff_of_pos_left (sub_pos.2 hg)]

/-! ## One neighbour: `a U + sg F(U)` with `sg = 1` or `-1` -/

/-- With `w = a + sg u >= c > 0`, the internal energy of `a U + sg F(U)` is `e w - p^2 / (2 rho w)`, where `e = p / (g - 1)`.
It is positive because `2 rho w^2 >= 2 rho c^2 = 2 g p > (g - 1) p`. -/
theorem good_side {g : K} (hg : 1 < g) {q : Cell K} (hr : 0 < q.rho) (hp : 0 < pressure g q) {c a sg : K}
    (hc : 0 ≤ c) (hcp : q.rho * c ^ 2 = g * pressure g q) (hsg : sg ^ 2 = 1) (hw : c ≤ a + sg * vel q) :
    Good (a * q.rho + sg * (flux g q).rho) (a * q.m + sg * (flux g q).m) (a * q.E + sg * (flux g q).E) := by
  obtain ⟨r, m, E⟩ := q
  simp only [flux] at *
  have hg1 : 0 < g - 1 := sub_pos.2 hg
  have hm : m = r * vel ⟨r, m, E⟩ := by simp only [vel]; field_simp
  have hE : E = pressure g ⟨r, m, E⟩ / (g - 1) + r * vel ⟨r, m, E⟩ ^ 2 / 2 := by
    simp only [vel, pressure]; field_simp; ring
  generalize vel ⟨r, m, E⟩ = u at *
  generalize pressure g ⟨r, m, E⟩ = p at *
  subst hm hE
  have hc0 : 0 < c := by
    refine hc.lt_of_ne ?_
    rintro rfl
    have : 0 < g * p := mul_pos (by linarith) hp
    simp at hcp
    rcases hcp with h | h <;> linarith
  obtain ⟨w, rfl⟩ : ∃ w, a = w - sg * u := ⟨a + sg * u, by ring⟩
  have hcw : c ≤ w := by linarith
  have hw0 : 0 < w := hc0.trans_le hcw
  have key : 0 < 2 * r * w ^ 2 - (g - 1) * p := by
    have h1 : r * c ^ 2 ≤ r * w ^ 2 := by gcongr
    have h2 : 0 < g * p := mul_pos (by linarith) hp
    linarith
  have hrho : (w - sg * u) * r + sg * (r * u) = w * r := by ring
  refine ⟨by rw [hrho]; positivity, ?_⟩
  rw [hrho]
  have : (w - sg * u) * (p / (g - 1) + r * u ^ 2 / 2) + sg * (u * (p / (g - 1) + r * u ^ 2 / 2 + p))
      - ((w - sg * u) * (r * u) + sg * (r * u * u + p)) ^ 2 / (2 * (w * r))
      = p * (2 * r * w ^ 2 - (g - 1) * p) / (2 * (g - 1) * r * w) := by
    have hne : g - 1 ≠ 0 := hg1.ne'
    field_simp
    linear_combination (-(p ^ 2 * (g - 1))) * hsg
  rw [this]
  positivity

/-! ## The three theorems -/

variable {N : ℕ}

/-- **Sufficient.** Any number of cells `N ≥ 1`. If `lam * (|u_j| + c_j) ≤ 1` in every cell, one step from positive densities and
pressures gives positive densities and pressures. -/
theorem sufficient [NeZero N] {g lam : K} (hg : 1 < g) (hlam : 0 < lam) (U : ZMod N → Cell K) (c : ZMod N → K)
    (hU : IsPositive g U) (hc : IsSound g U c) (hcfl : ∀ j, lam * speed U c j ≤ 1) :
    IsPositive g (step g lam U c) := by
  intro i
  rw [← good_iff hg]
  have hface : ∀ j, lam * faceSpeed U c j ≤ 1 := fun j => by
    rcases max_choice (speed U c j) (speed U c (j + 1)) with h | h <;> rw [faceSpeed, h] <;> exact hcfl _
  have hR := good_side hg (hU (i + 1)).1 (hU (i + 1)).2 (hc (i + 1)).1 (hc (i + 1)).2 (a := faceSpeed U c i) (sg := -1)
    (by norm_num) (by
      have h1 : speed U c (i + 1) ≤ faceSpeed U c i := le_max_right _ _
      have h2 := le_abs_self (vel (U (i + 1)))
      unfold speed at h1
      linarith)
  have hL := good_side hg (hU (i - 1)).1 (hU (i - 1)).2 (hc (i - 1)).1 (hc (i - 1)).2 (a := faceSpeed U c (i - 1)) (sg := 1)
    (by norm_num) (by
      have h1 : speed U c (i - 1) ≤ faceSpeed U c (i - 1) := le_max_left _ _
      have h2 := neg_abs_le (vel (U (i - 1)))
      unfold speed at h1
      linarith)
  have hk : 0 ≤ 1 - lam * (faceSpeed U c i + faceSpeed U c (i - 1)) / 2 := by
    have h1 := hface i
    have h2 := hface (i - 1)
    linarith
  have h := ((hR.smul (half_pos hlam)).add (hL.smul (half_pos hlam))).add_smul ((good_iff hg (U i)).2 (hU i)) hk
  convert h using 1 <;> simp only [step, faceFlux, rusanov, sub_add_cancel] <;> ring

/-- The gas at rest with density `1` in cell `0` and `e` elsewhere, and the same sound speed `S` in every cell. -/
def witness (g S e : K) (j : ZMod N) : Cell K :=
  let r := if j = 0 then 1 else e
  ⟨r, 0, r * S ^ 2 / (g * (g - 1))⟩

theorem witness_ok {g S e : K} (hg : 1 < g) (hS : 0 < S) (he : 0 < e) :
    IsPositive g (witness (N := N) g S e) ∧ IsSound g (witness (N := N) g S e) (fun _ => S) ∧
      ∀ j, speed (witness (N := N) g S e) (fun _ => S) j = S := by
  have hg0 : 0 < g := by linarith
  have hg1 : 0 < g - 1 := sub_pos.2 hg
  have hr : ∀ j : ZMod N, 0 < (witness g S e j).rho := fun j => by
    simp only [witness]; split_ifs <;> [exact one_pos; exact he]
  have hp : ∀ j : ZMod N, pressure g (witness g S e j) = (witness g S e j).rho * S ^ 2 / g := fun j => by
    simp only [witness, pressure]; field_simp; ring
  refine ⟨fun j => ⟨hr j, ?_⟩, fun j => ⟨hS.le, ?_⟩, fun j => ?_⟩
  · rw [hp]; have := hr j; positivity
  · rw [hp]; field_simp
  · simp [speed, vel, witness]

/-- The new density of cell `0` of the witness is `1 - C + C e`, with `C = lam * S`. -/
theorem witness_step (hN : 2 ≤ N) (g lam S e : K) :
    (step g lam (witness (N := N) g S e) (fun _ => S) 0).rho = 1 - lam * S + lam * S * e := by
  have : Fact (1 < N) := ⟨hN⟩
  have h1 : (1 : ZMod N) ≠ 0 := one_ne_zero
  have h2 : (-1 : ZMod N) ≠ 0 := neg_ne_zero.2 h1
  simp only [step, faceFlux, rusanov, faceSpeed, speed, vel, flux, witness, zero_add, zero_sub, neg_add_cancel, if_pos, if_neg h1,
    if_neg h2, zero_div, abs_zero, max_self]
  ring

/-- **Sharp.** For two or more cells, every `g > 1`, every `lam > 0` and every `C > 1` there is a positive state with
`lam * (|u_j| + c_j) = C` in every cell and a negative density after one step. -/
theorem sharp (hN : 2 ≤ N) {g lam C : K} (hg : 1 < g) (hlam : 0 < lam) (hC : 1 < C) :
    ∃ (U : ZMod N → Cell K) (c : ZMod N → K), IsPositive g U ∧ IsSound g U c ∧ (∀ j, lam * speed U c j = C) ∧
      ∃ i, (step g lam U c i).rho < 0 := by
  have hC0 : 0 < C := by linarith
  have he : 0 < (C - 1) / (2 * C) := div_pos (by linarith) (by linarith)
  obtain ⟨h1, h2, h3⟩ := witness_ok (N := N) hg (div_pos hC0 hlam) he
  have hS : lam * (C / lam) = C := by field_simp
  refine ⟨_, _, h1, h2, fun j => by rw [h3, hS], 0, ?_⟩
  rw [witness_step hN, hS]
  have : 1 - C + C * ((C - 1) / (2 * C)) = -((C - 1) / 2) := by field_simp; ring
  rw [this]
  linarith

/-- **The two joined.** For two or more cells, `g > 1`, `lam > 0` and `C > 0`:
(1) there is a positive state, not constant in density, with `lam * (|u_j| + c_j) = C` in every cell;
(2) all positive states with `lam * (|u_j| + c_j) ≤ C` in every cell have positive density and pressure after one step
if and only if `C ≤ 1`. -/
theorem positive_iff (hN : 2 ≤ N) {g lam C : K} (hg : 1 < g) (hlam : 0 < lam) (hC : 0 < C) :
    (∃ (U : ZMod N → Cell K) (c : ZMod N → K), IsPositive g U ∧ IsSound g U c ∧ (∀ j, lam * speed U c j = C) ∧
      (U 0).rho ≠ (U 1).rho) ∧
    ((∀ (U : ZMod N → Cell K) (c : ZMod N → K), IsPositive g U → IsSound g U c → (∀ j, lam * speed U c j ≤ C) →
      IsPositive g (step g lam U c)) ↔ C ≤ 1) := by
  have : NeZero N := ⟨by omega⟩
  have : Fact (1 < N) := ⟨hN⟩
  constructor
  · obtain ⟨h1, h2, h3⟩ := witness_ok (N := N) hg (div_pos hC hlam) (two_pos (α := K))
    exact ⟨_, _, h1, h2, fun j => by rw [h3]; field_simp, by simp [witness]⟩
  · constructor
    · intro h
      by_contra hC1
      obtain ⟨U, c, h1, h2, h3, i, hi⟩ := sharp hN hg hlam (not_le.1 hC1)
      exact absurd (h U c h1 h2 (fun j => (h3 j).le) i).1 hi.not_gt
    · intro hC1 U c h1 h2 h3
      exact sufficient hg hlam U c h1 h2 fun j => (h3 j).trans hC1

/-! ## Over the reals, with the square root -/

/-- `sqrt (gamma p_j / rho_j)`. -/
noncomputable def sound (g : ℝ) (U : ZMod N → Cell ℝ) (j : ZMod N) : ℝ := √(g * pressure g (U j) / (U j).rho)

theorem isSound_sound {g : ℝ} (hg : 1 < g) {U : ZMod N → Cell ℝ} (hU : IsPositive g U) : IsSound g U (sound g U) := fun j => by
  obtain ⟨hr, hp⟩ := hU j
  refine ⟨Real.sqrt_nonneg _, ?_⟩
  rw [sound, Real.sq_sqrt (by positivity)]
  field_simp

/-- Sound speeds are determined by the state. -/
theorem isSound_unique {g : ℝ} {U : ZMod N → Cell ℝ} {c : ZMod N → ℝ} (hU : IsPositive g U) (hc : IsSound g U c) :
    c = sound g U := funext fun j => by
  have hr := (hU j).1
  rw [sound, ← (hc j).2, mul_div_cancel_left₀ _ hr.ne', Real.sqrt_sq (hc j).1]

/-- `positive_iff`, part 2, over the reals: every positive state, with its sound speeds given by the square root. -/
theorem positive_iff_real (hN : 2 ≤ N) {g lam C : ℝ} (hg : 1 < g) (hlam : 0 < lam) (hC : 0 < C) :
    (∀ U : ZMod N → Cell ℝ, IsPositive g U → (∀ j, lam * (|vel (U j)| + √(g * pressure g (U j) / (U j).rho)) ≤ C) →
      IsPositive g (step g lam U (sound g U))) ↔ C ≤ 1 := by
  rw [← (positive_iff hN hg hlam hC).2]
  constructor
  · intro h U c h1 h2 h3
    obtain rfl := isSound_unique h1 h2
    exact h U h1 h3
  · intro h U h1 h3
    exact h U (sound g U) h1 (isSound_sound hg h1) h3

/-! ## The same step as in check.py

Three cells, `gamma = 7/5`, `lam = 2/7`, each cell from a list of six `(u, c, p)` with `rho = gamma p / c^2`: a digest of all nine new
values over the 216 states. This is evaluation on rationals; no theorem uses it. -/

/-- The cell with velocity `u`, sound speed `c` and pressure `p`. -/
def ofUcp (g : ℚ) (t : ℚ × ℚ × ℚ) : Cell ℚ :=
  let r := g * t.2.2 / t.2.1 ^ 2
  ⟨r, r * t.1, t.2.2 / (g - 1) + r * t.1 ^ 2 / 2⟩

def cases : List (ℚ × ℚ × ℚ) := [(0, 1, 1), (3, 1/2, 2), (-5/2, 1, 1/3), (1/7, 3, 10), (-1, 2/5, 1/100), (2, 3/2, 7)]

def digest : ℕ := Id.run do
  let mut h : ℕ := 0
  let mix := fun (h : ℕ) (x : ℚ) =>
    ((h * 1000003 + (x.num % (2 ^ 61 - 1)).toNat) * 1000003 + x.den) % (2 ^ 61 - 1)
  for a in cases do
    for b in cases do
      for d in cases do
        let t : ZMod 3 → ℚ × ℚ × ℚ := ![a, b, d]
        for i in ([0, 1, 2] : List (ZMod 3)) do
          let q := step (7/5) (2/7) (fun j => ofUcp (7/5) (t j)) (fun j => (t j).2.1) i
          h := mix (mix (mix h q.rho) q.m) q.E
  return h

#guard digest = 750710002636788985

end EulerPositivity

#print axioms EulerPositivity.sufficient
#print axioms EulerPositivity.sharp
#print axioms EulerPositivity.positive_iff
#print axioms EulerPositivity.positive_iff_real
