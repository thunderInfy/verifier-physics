import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Data.Fin.VecNotation
import Mathlib.Data.ZMod.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
# 1D Maxwell in vacuum, first-order upwind (Rusanov) step: the energy never increases iff `c lam <= 1`

The scheme, the hand proof and the limits are in research/maxwell-energy/RESULT.md. The equations are `E_t + c^2 B_x = 0` and
`B_t + E_x = 0` (`E = E_y`, `B = B_z`), on the periodic grid `ZMod N`, first order in space, one forward Euler step,
`lam = dt/dx`, values in any linearly ordered field `K` (so the rationals and the reals). Face `j` is between cells `j` and `j + 1`.

`step` is defined from the flux form. The characteristic fields `w = E + c B` and `v = E - c B` appear only in the statement of
`balance` and in proofs; `step_w` and `step_v` derive their upwind form from `step`.

* `balance`: the exact change of the energy in one step, for any `N >= 1`.
* `sufficient`: for `c >= 0`, `lam >= 0` and `c lam <= 1` the energy does not increase, for any `N >= 1`.
* `growth`: for `N >= 2` and `c lam > 1` there is a state whose energy increases.
* `energy_iff`: for `N >= 2`, `c > 0`, `lam > 0`: no state gains energy iff `c lam <= 1`.
* `one_cell`: for `N = 1` the step changes nothing.
* `ssp_rk2`, `ssp_rk3`: `c lam <= 1` is enough for these two Runge-Kutta methods too. Nothing is said about whether it is needed.

Check it with `lake env lean` from lean/. There is no lakefile entry: this file is not part of the PhysVerify library.
The output is in MaxwellEnergy.check.txt.
-/

namespace MaxwellEnergy

/-- The values of one cell: `E = E_y` and `B = B_z`. -/
@[ext] structure Cell (K : Type*) where
  E : K
  B : K

section Scheme
variable {K : Type*} [Field K] {N : ℕ}

/-- The flux `(c^2 B, E)`. -/
def flux (c : K) (q : Cell K) : Cell K := ⟨c ^ 2 * q.B, q.E⟩

/-- One component of the Rusanov flux with viscosity speed `c`: mean of the two fluxes minus `c / 2` times the jump. -/
def rusanov (c fl fr ql qr : K) : K := (fl + fr) / 2 - c / 2 * (qr - ql)

/-- The numerical flux at face `j`. -/
def faceFlux (c : K) (U : ZMod N → Cell K) (j : ZMod N) : Cell K :=
  ⟨rusanov c (flux c (U j)).E (flux c (U (j + 1))).E (U j).E (U (j + 1)).E,
   rusanov c (flux c (U j)).B (flux c (U (j + 1))).B (U j).B (U (j + 1)).B⟩

/-- One forward Euler step. -/
def step (c lam : K) (U : ZMod N → Cell K) (i : ZMod N) : Cell K :=
  ⟨(U i).E - lam * ((faceFlux c U i).E - (faceFlux c U (i - 1)).E),
   (U i).B - lam * ((faceFlux c U i).B - (faceFlux c U (i - 1)).B)⟩

/-- The energy `sum_i (E_i^2 + c^2 B_i^2) / 2` (without the factors `eps0` and `dx`). -/
def energy [NeZero N] (c : K) (U : ZMod N → Cell K) : K := ∑ i, ((U i).E ^ 2 + c ^ 2 * (U i).B ^ 2) / 2

/-- `w = E + c B`, which moves to the right. -/
def wPlus (c : K) (U : ZMod N → Cell K) (i : ZMod N) : K := (U i).E + c * (U i).B

/-- `v = E - c B`, which moves to the left. -/
def vMinus (c : K) (U : ZMod N → Cell K) (i : ZMod N) : K := (U i).E - c * (U i).B

/-- The cell-by-cell combination `a U + b V`. -/
def mix (a b : K) (U V : ZMod N → Cell K) (i : ZMod N) : Cell K :=
  ⟨a * (U i).E + b * (V i).E, a * (U i).B + b * (V i).B⟩

/-- SSP-RK2 (Heun's method): `U1 = S U`, `U' = U/2 + S U1 / 2`, where `S` is the Euler step. -/
def rk2 (c lam : K) (U : ZMod N → Cell K) : ZMod N → Cell K :=
  mix (1 / 2) (1 / 2) U (step c lam (step c lam U))

/-- SSP-RK3: `U1 = S U`, `U2 = 3/4 U + 1/4 S U1`, `U' = 1/3 U + 2/3 S U2`. -/
def rk3 (c lam : K) (U : ZMod N → Cell K) : ZMod N → Cell K :=
  mix (1 / 3) (2 / 3) U (step c lam (mix (3 / 4) (1 / 4) U (step c lam (step c lam U))))

end Scheme

variable {K : Type*} [Field K] [LinearOrder K] [IsStrictOrderedRing K] {N : ℕ}

/-! ## From the flux form to two upwind steps -/

/-- `w` takes an upwind step from the left. -/
theorem step_w (c lam : K) (U : ZMod N → Cell K) (i : ZMod N) :
    wPlus c (step c lam U) i = wPlus c U i - c * lam * (wPlus c U i - wPlus c U (i - 1)) := by
  simp only [wPlus, step, faceFlux, rusanov, flux, sub_add_cancel]
  ring

/-- `v` takes an upwind step from the right. -/
theorem step_v (c lam : K) (U : ZMod N → Cell K) (i : ZMod N) :
    vMinus c (step c lam U) i = vMinus c U i + c * lam * (vMinus c U (i + 1) - vMinus c U i) := by
  simp only [vMinus, step, faceFlux, rusanov, flux, sub_add_cancel]
  ring

variable [NeZero N]

theorem energy_eq (c : K) (U : ZMod N → Cell K) :
    energy c U = ∑ i, (wPlus c U i ^ 2 + vMinus c U i ^ 2) / 4 := by
  refine Finset.sum_congr rfl fun i _ => ?_
  simp only [wPlus, vMinus]
  ring

/-! ## The theorems -/

/-- **Balance.** Exact, for any number of cells `N ≥ 1` and any `c` and `lam`. -/
theorem balance (c lam : K) (U : ZMod N → Cell K) :
    energy c (step c lam U) - energy c U =
      -(c * lam * (1 - c * lam) / 4) *
        ∑ i, ((wPlus c U i - wPlus c U (i - 1)) ^ 2 + (vMinus c U (i + 1) - vMinus c U i) ^ 2) := by
  have hw : ∑ i, wPlus c U (i - 1) ^ 2 = ∑ i, wPlus c U i ^ 2 :=
    (Equiv.subRight (1 : ZMod N)).sum_comp fun i => wPlus c U i ^ 2
  have hv : ∑ i, vMinus c U (i + 1) ^ 2 = ∑ i, vMinus c U i ^ 2 :=
    Equiv.sum_comp (Equiv.addRight (1 : ZMod N)) fun i => vMinus c U i ^ 2
  have key : ∀ i, (wPlus c (step c lam U) i ^ 2 + vMinus c (step c lam U) i ^ 2) / 4
      - (wPlus c U i ^ 2 + vMinus c U i ^ 2) / 4 =
      -(c * lam * (1 - c * lam) / 4) *
        ((wPlus c U i - wPlus c U (i - 1)) ^ 2 + (vMinus c U (i + 1) - vMinus c U i) ^ 2)
      + c * lam / 4 * ((wPlus c U (i - 1) ^ 2 - wPlus c U i ^ 2) + (vMinus c U (i + 1) ^ 2 - vMinus c U i ^ 2)) :=
    fun i => by rw [step_w, step_v]; ring
  rw [energy_eq, energy_eq, ← Finset.sum_sub_distrib, Finset.sum_congr rfl fun i _ => key i, Finset.sum_add_distrib,
    ← Finset.mul_sum, ← Finset.mul_sum, Finset.sum_add_distrib (f := fun i => wPlus c U (i - 1) ^ 2 - wPlus c U i ^ 2),
    Finset.sum_sub_distrib, Finset.sum_sub_distrib, hw, hv]
  ring

/-- **Sufficient.** If `c lam ≤ 1`, one step does not increase the energy of any state. -/
theorem sufficient {c lam : K} (hc : 0 ≤ c) (hlam : 0 ≤ lam) (h : c * lam ≤ 1) (U : ZMod N → Cell K) :
    energy c (step c lam U) ≤ energy c U := by
  rw [← sub_nonpos, balance, neg_mul, neg_nonpos]
  have h1 : 0 ≤ c * lam := mul_nonneg hc hlam
  have h2 : 0 ≤ 1 - c * lam := sub_nonneg.2 h
  exact mul_nonneg (div_nonneg (mul_nonneg h1 h2) (by norm_num)) (Finset.sum_nonneg fun i _ => by positivity)

/-- `E = 1` in cell `0`, all other values zero. -/
def spike (i : ZMod N) : Cell K := ⟨if i = 0 then 1 else 0, 0⟩

/-- **Growth.** For two or more cells and `c lam > 1`, the energy of `spike` increases. -/
theorem growth (hN : 2 ≤ N) {c lam : K} (h : 1 < c * lam) :
    energy c (spike (N := N)) < energy c (step c lam (spike (N := N))) := by
  have : Fact (1 < N) := ⟨hN⟩
  have h1 : (-1 : ZMod N) ≠ 0 := neg_ne_zero.2 one_ne_zero
  rw [← sub_pos, balance]
  have hs : 0 < ∑ i : ZMod N, ((wPlus c spike i - wPlus c spike (i - 1)) ^ 2
      + (vMinus c spike (i + 1) - vMinus c spike i) ^ 2) := by
    refine Finset.sum_pos' (fun i _ => by positivity) ⟨0, Finset.mem_univ _, ?_⟩
    have : wPlus c (spike (N := N)) 0 - wPlus c (spike (N := N)) (0 - 1) = 1 := by simp [wPlus, spike, h1]
    rw [this]
    positivity
  refine mul_pos ?_ hs
  have : 0 < c * lam * (c * lam - 1) := mul_pos (by linarith) (by linarith)
  linarith

/-- **If and only if.** For two or more cells, `c > 0` and `lam > 0`: one step never increases the energy, whatever the state,
exactly when `c lam ≤ 1`. -/
theorem energy_iff (hN : 2 ≤ N) {c lam : K} (hc : 0 < c) (hlam : 0 < lam) :
    (∀ U : ZMod N → Cell K, energy c (step c lam U) ≤ energy c U) ↔ c * lam ≤ 1 :=
  ⟨fun h => not_lt.1 fun h1 => (h spike).not_gt (growth hN h1), fun h => sufficient hc.le hlam.le h⟩

omit [LinearOrder K] [IsStrictOrderedRing K] [NeZero N] in
/-- With one cell the two faces are the same and the step changes nothing, so `energy_iff` needs `N ≥ 2`. -/
theorem one_cell (c lam : K) (U : ZMod 1 → Cell K) : step c lam U = U := by
  funext i
  have h : i - 1 = i := Subsingleton.elim _ _
  simp only [step, h, sub_self, mul_zero, sub_zero]

/-! ## Two Runge-Kutta methods made of Euler steps -/

/-- The energy is convex. -/
theorem energy_mix {a b : K} (ha : 0 ≤ a) (hb : 0 ≤ b) (hab : a + b = 1) (c : K) (U V : ZMod N → Cell K) :
    energy c (mix a b U V) ≤ a * energy c U + b * energy c V := by
  obtain rfl : b = 1 - a := by linarith
  simp only [energy, Finset.mul_sum, ← Finset.sum_add_distrib]
  refine Finset.sum_le_sum fun i _ => ?_
  have h : 0 ≤ a * (1 - a) * (((U i).E - (V i).E) ^ 2 + c ^ 2 * ((U i).B - (V i).B) ^ 2) := by positivity
  simp only [mix]
  linear_combination h / 2

/-- **SSP-RK2, sufficient only.** -/
theorem ssp_rk2 {c lam : K} (hc : 0 ≤ c) (hlam : 0 ≤ lam) (h : c * lam ≤ 1) (U : ZMod N → Cell K) :
    energy c (rk2 c lam U) ≤ energy c U := by
  have h1 := sufficient hc hlam h U
  have h2 := sufficient hc hlam h (step c lam U)
  have h3 := energy_mix (a := 1 / 2) (b := 1 / 2) (by norm_num) (by norm_num) (by norm_num) c U (step c lam (step c lam U))
  unfold rk2
  linarith

/-- **SSP-RK3, sufficient only.** -/
theorem ssp_rk3 {c lam : K} (hc : 0 ≤ c) (hlam : 0 ≤ lam) (h : c * lam ≤ 1) (U : ZMod N → Cell K) :
    energy c (rk3 c lam U) ≤ energy c U := by
  have h1 := sufficient hc hlam h U
  have h2 := sufficient hc hlam h (step c lam U)
  have h3 := energy_mix (a := 3 / 4) (b := 1 / 4) (by norm_num) (by norm_num) (by norm_num) c U (step c lam (step c lam U))
  have h4 := sufficient hc hlam h (mix (3 / 4) (1 / 4) U (step c lam (step c lam U)))
  have h5 := energy_mix (a := 1 / 3) (b := 2 / 3) (by norm_num) (by norm_num) (by norm_num) c U
    (step c lam (mix (3 / 4) (1 / 4) U (step c lam (step c lam U))))
  unfold rk3
  linarith

/-! ## The same step as in check.py

Three cells, `c = 3/2`, `lam = 2/7`, each cell from a list of five `(E, B)`: a digest of all six new values and the new energy over
the 125 states. This is evaluation on rationals; no theorem uses it. -/

def cases : List (Cell ℚ) := [⟨0, 0⟩, ⟨1, 0⟩, ⟨-2, 1/3⟩, ⟨5/7, -4⟩, ⟨1/10, 9/4⟩]

def digest : ℕ := Id.run do
  let mut h : ℕ := 0
  let mix := fun (h : ℕ) (x : ℚ) =>
    ((h * 1000003 + (x.num % (2 ^ 61 - 1)).toNat) * 1000003 + x.den) % (2 ^ 61 - 1)
  for a in cases do
    for b in cases do
      for d in cases do
        let U : ZMod 3 → Cell ℚ := step (3/2) (2/7) ![a, b, d]
        for i in ([0, 1, 2] : List (ZMod 3)) do
          h := mix (mix h (U i).E) (U i).B
        h := mix h (energy (3/2) U)
  return h

#guard digest = 687765455785948982

end MaxwellEnergy

#print axioms MaxwellEnergy.balance
#print axioms MaxwellEnergy.sufficient
#print axioms MaxwellEnergy.growth
#print axioms MaxwellEnergy.energy_iff
#print axioms MaxwellEnergy.one_cell
#print axioms MaxwellEnergy.ssp_rk2
#print axioms MaxwellEnergy.ssp_rk3
