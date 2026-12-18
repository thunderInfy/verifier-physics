import Mathlib.Algebra.Order.Field.Basic
import Mathlib.Algebra.Order.Field.Rat
import Mathlib.Data.Fin.VecNotation
import Mathlib.Data.ZMod.Defs
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
# Depth positivity of PyClaw's first-order HLL shallow-water step

The step is PyClaw's classic order-1 wave-propagation step (`classic/solver.py` l.338-344) with
the Riemann solver `shallow_hll_1D` of `riemann/shallow_1D_py.py` (Clawpack riemann v5.15.0,
vendored under `physverify/solvers/vendor/clawpack/`; line numbers below are that file's). Only
the depth row is stated: its update reads the momentum only through the speeds and the depth row
of the HLL middle state. The proof is the one of `research/milestone-sw/SCOPE.md`, section b.

Grid and values as in `PhysVerify.Harten`: the periodic grid `ZMod N`, any `N` with `[NeZero N]`,
values in any linearly ordered field `α`. Interface `j` is `j + 1/2`, between cells `j` and
`j + 1`; `dx = 1` and `lam = dt / dx`. Square roots are not functions here: `c j`, `r j`, `cb j`
are any values with `0 ≤ c j`, `c j ^ 2 = g * h j` (sound speed), `0 ≤ r j`, `r j ^ 2 = h j`
(the root in the Roe average) and `0 ≤ cb j`, `cb j ^ 2 = g * (h j + h (j + 1)) / 2` (cbar).

Division: `x / 0 = 0` in Lean. No theorem below divides by zero under its hypotheses: `h j > 0`,
`r j > 0` (from `r j ^ 2 = h j > 0`) and `s1 j < s2 j` make every divisor non-zero, and `roeA1`,
`roeA2` (used only in the concrete witness) divide by `2 * cb j = 26` or `50`.

* `hll_depth_nonneg`: for any speeds with `s1 < s2`, `s1 ≤ u_l`, `u_r ≤ s2` at the two
  interfaces of cell `i`, and `lam * |s| ≤ 1` there, the new depth of cell `i` is `≥ 0`.
* `hll_depth_pos`: the same with `s1 < u_l`, `u_r < s2` and `lam > 0` gives `> 0`, also at
  Courant number 1.
* `pyclaw_hll_depth_pos`: PyClaw's Einfeldt speeds satisfy these, so every step PyClaw accepts
  (`lam * max |s| ≤ 1` over all interfaces) keeps `h > 0`.
* `hll_speed_le_state`: the verifier's state CFL `lam * (|u_j| + c_j) ≤ 1` bounds PyClaw's
  HLL Courant number by 1.
* `roe_r3_negative_depth`: witness R3 of SCOPE.md section c: PyClaw's Roe step (efix off) at
  state CFL 1 (Roe Courant number 181/189) gives cell 1 the depth `-121/400`.

Proof outline (`hll_depth_nonneg`): at one interface, with `X` the HLL middle depth,
`(s1 - s2) X = m_r - m_l - s2 h_r + s1 h_l`. Writing `P = lam s2`, `M = -lam s1` and `V` for
`lam` times the momentum of cell `i`, each of the two fluctuations entering cell `i` is at most
`(h_i ± V) / 2` (scaled by `lam`); in the subsonic case `0 < P, M ≤ 1` the slack is
`(P (1 - M) (h_i ∓ V) + M (1 - P) (h_i ± V)) / 2` plus a non-negative inflow term, the bilinear
`E` of SCOPE.md written as a sum of products of non-negative factors. The two bounds add to `h_i`.
-/

namespace PhysVerify.ShallowWaterHLL

variable {α : Type*} [Field α] [LinearOrder α] [IsStrictOrderedRing α]
variable {N : ℕ} [NeZero N]

/-! ### Definitions (SCOPE.md section f) -/

/-- One classic order-1 step, depth row, dx = 1 (classic/solver.py l.342-344). -/
def stepH (lam : α) (h amdqH apdqH : ZMod N → α) (i : ZMod N) : α :=
  h i - lam * (apdqH (i - 1) + amdqH i)

/-- Roe velocity at j + 1/2 as PyClaw computes it (l.69-70 / l.126-127). -/
def roeU (r hu : ZMod N → α) (j : ZMod N) : α :=
  (hu j / r j + hu (j + 1) / r (j + 1)) / (r j + r (j + 1))

/-- HLL middle depth at j + 1/2 (l.147-148). -/
def hllHatH (h hu s1 s2 : ZMod N → α) (j : ZMod N) : α :=
  (hu (j + 1) - hu j - s2 j * h (j + 1) + s1 j * h j) / (s1 j - s2 j)

/-- Depth row of amdq for the HLL waves hat - q_l, q_r - hat (l.154-163). -/
def hllAmdqH (h hu s1 s2 : ZMod N → α) (j : ZMod N) : α :=
  min (s1 j) 0 * (hllHatH h hu s1 s2 j - h j) + min (s2 j) 0 * (h (j + 1) - hllHatH h hu s1 s2 j)

/-- Depth row of apdq for the HLL waves hat - q_l, q_r - hat (l.154-163). -/
def hllApdqH (h hu s1 s2 : ZMod N → α) (j : ZMod N) : α :=
  max (s1 j) 0 * (hllHatH h hu s1 s2 j - h j) + max (s2 j) 0 * (h (j + 1) - hllHatH h hu s1 s2 j)

/-- PyClaw's Einfeldt speed s1 (l.134-140). -/
def hllS1 (h hu c r cb : ZMod N → α) (j : ZMod N) : α :=
  min (min (roeU r hu j + cb j) (roeU r hu j - cb j)) (min (hu j / h j + c j) (hu j / h j - c j))

/-- PyClaw's Einfeldt speed s2 (l.141-143). -/
def hllS2 (h hu c r cb : ZMod N → α) (j : ZMod N) : α :=
  max (max (roeU r hu j + cb j) (roeU r hu j - cb j))
      (max (hu (j + 1) / h (j + 1) + c (j + 1)) (hu (j + 1) / h (j + 1) - c (j + 1)))

/-- Roe's first wave strength (l.75), cb abstracted as above. -/
def roeA1 (h hu r cb : ZMod N → α) (j : ZMod N) : α :=
  (-(hu (j + 1) - hu j) + (roeU r hu j + cb j) * (h (j + 1) - h j)) / (2 * cb j)

/-- Roe's second wave strength (l.76). -/
def roeA2 (h hu r cb : ZMod N → α) (j : ZMod N) : α :=
  ((hu (j + 1) - hu j) - (roeU r hu j - cb j) * (h (j + 1) - h j)) / (2 * cb j)

/-- Depth row of Roe's amdq (l.79-95, efix False). -/
def roeAmdqH (h hu r cb : ZMod N → α) (j : ZMod N) : α :=
  min (roeU r hu j - cb j) 0 * roeA1 h hu r cb j + min (roeU r hu j + cb j) 0 * roeA2 h hu r cb j

/-- Depth row of Roe's apdq (l.79-95, efix False). -/
def roeApdqH (h hu r cb : ZMod N → α) (j : ZMod N) : α :=
  max (roeU r hu j - cb j) 0 * roeA1 h hu r cb j + max (roeU r hu j + cb j) 0 * roeA2 h hu r cb j

/-! ### One interface, in plain variables -/

/-- The HLL middle depth of one interface with left state `(hl, ml)`, right state `(hr, mr)`. -/
def hat1 (hl hr ml mr s1 s2 : α) : α := (mr - ml - s2 * hr + s1 * hl) / (s1 - s2)

/-- amdq's depth row at one interface. -/
def amdq1 (hl hr ml mr s1 s2 : α) : α :=
  min s1 0 * (hat1 hl hr ml mr s1 s2 - hl) + min s2 0 * (hr - hat1 hl hr ml mr s1 s2)

/-- apdq's depth row at one interface. -/
def apdq1 (hl hr ml mr s1 s2 : α) : α :=
  max s1 0 * (hat1 hl hr ml mr s1 s2 - hl) + max s2 0 * (hr - hat1 hl hr ml mr s1 s2)

omit [IsStrictOrderedRing α] [NeZero N] in
lemma hllAmdqH_eq (h hu s1 s2 : ZMod N → α) (j : ZMod N) :
    hllAmdqH h hu s1 s2 j = amdq1 (h j) (h (j + 1)) (hu j) (hu (j + 1)) (s1 j) (s2 j) := rfl

omit [IsStrictOrderedRing α] [NeZero N] in
lemma hllApdqH_eq (h hu s1 s2 : ZMod N → α) (j : ZMod N) :
    hllApdqH h hu s1 s2 j = apdq1 (h j) (h (j + 1)) (hu j) (hu (j + 1)) (s1 j) (s2 j) := rfl

omit [LinearOrder α] [IsStrictOrderedRing α] in
/-- The defining relation of the middle depth (it uses `s1 ≠ s2`). -/
lemma hat1_spec {hl hr ml mr s1 s2 : α} (H1 : s1 ≠ s2) :
    (s1 - s2) * hat1 hl hr ml mr s1 s2 = mr - ml - s2 * hr + s1 * hl := by
  unfold hat1
  field_simp [sub_ne_zero.mpr H1]

/-- `lam * |s| ≤ 1` with `lam > 0` as two linear bounds. -/
lemma scaled_bounds {lam s : α} (hlam : 0 < lam) (c : lam * |s| ≤ 1) :
    -1 ≤ lam * s ∧ lam * s ≤ 1 := by
  have : |lam * s| ≤ 1 := by rwa [abs_mul, abs_of_pos hlam]
  exact abs_le.mp this

/-- Inflow side (interface `i - 1/2`, cell `i` on its right): `lam * apdq ≤ (h_i + lam m_i) / 2`,
strictly when `s1 h_l < m_l` and `s2 > 0`. -/
lemma apdq1_bound {lam hl hr ml mr s1 s2 : α} (hlam : 0 < lam) (hl0 : 0 < hl) (hr0 : 0 < hr)
    (H1 : s1 < s2) (H2 : s1 * hl ≤ ml) (H3 : mr ≤ s2 * hr)
    (c1 : lam * |s1| ≤ 1) (c2 : lam * |s2| ≤ 1) (hV : -hr ≤ lam * mr) :
    lam * apdq1 hl hr ml mr s1 s2 ≤ (hr + lam * mr) / 2 ∧
      (s1 * hl < ml → 0 < s2 → lam * apdq1 hl hr ml mr s1 s2 < (hr + lam * mr) / 2) := by
  obtain ⟨c1l, c1u⟩ := scaled_bounds hlam c1
  obtain ⟨c2l, c2u⟩ := scaled_bounds hlam c2
  have key := hat1_spec (hl := hl) (hr := hr) (ml := ml) (mr := mr) H1.ne
  set X := hat1 hl hr ml mr s1 s2
  have hVu : lam * mr ≤ hr := by nlinarith [mul_le_mul_of_nonneg_left H3 hlam.le]
  unfold apdq1
  rcases le_or_gt 0 s1 with hs1 | hs1
  · -- s1 ≥ 0 (so s2 > 0): apdq = m_r - m_l
    rw [max_eq_left hs1, max_eq_left (hs1.trans H1.le)]
    have e : s1 * (X - hl) + s2 * (hr - X) = mr - ml := by linear_combination key
    rw [e]
    have hml : 0 ≤ ml := le_trans (mul_nonneg hs1 hl0.le) H2
    refine ⟨by nlinarith [mul_nonneg hlam.le hml], fun H2s _ => ?_⟩
    have hml' : 0 < ml := lt_of_le_of_lt (mul_nonneg hs1 hl0.le) H2s
    nlinarith [mul_pos hlam hml']
  rcases le_or_gt s2 0 with hs2 | hs2
  · -- s2 ≤ 0: apdq = 0
    rw [max_eq_right hs1.le, max_eq_right hs2]
    refine ⟨by linarith, fun _ h => absurd h (not_lt.mpr hs2)⟩
  · -- subsonic: apdq = s2 (h_r - X)
    rw [max_eq_right hs1.le, max_eq_left hs2.le, zero_mul, zero_add]
    have hpos : 0 < lam * (s2 - s1) := mul_pos hlam (by linarith)
    have e : lam * (s2 - s1) * ((hr + lam * mr) / 2 - lam * (s2 * (hr - X))) =
        ((lam * s2) * (1 + lam * s1) * (hr - lam * mr) + (-(lam * s1)) * (1 - lam * s2) * (hr + lam * mr)) / 2
          + (lam * s2) * (lam * (ml - s1 * hl)) := by
      linear_combination (-lam ^ 2 * s2) * key
    have hP : 0 ≤ lam * s2 := mul_nonneg hlam.le hs2.le
    have hM : 0 ≤ -(lam * s1) := by nlinarith
    have hin : 0 ≤ lam * (ml - s1 * hl) := mul_nonneg hlam.le (by linarith)
    have t1 : 0 ≤ (lam * s2) * (1 + lam * s1) * (hr - lam * mr) :=
      mul_nonneg (mul_nonneg hP (by linarith)) (by linarith)
    have t2 : 0 ≤ (-(lam * s1)) * (1 - lam * s2) * (hr + lam * mr) :=
      mul_nonneg (mul_nonneg hM (by linarith)) (by linarith)
    constructor
    · have : 0 ≤ lam * (s2 - s1) * ((hr + lam * mr) / 2 - lam * (s2 * (hr - X))) := by
        rw [e]; nlinarith [mul_nonneg hP hin]
      have := (mul_nonneg_iff_of_pos_left hpos).mp this
      linarith
    · intro H2s _
      have hP' : 0 < lam * s2 := mul_pos hlam hs2
      have hin' : 0 < lam * (ml - s1 * hl) := mul_pos hlam (by linarith)
      have : 0 < lam * (s2 - s1) * ((hr + lam * mr) / 2 - lam * (s2 * (hr - X))) := by
        rw [e]; have := mul_pos hP' hin'; linarith
      have := (mul_pos_iff_of_pos_left hpos).mp this
      linarith

/-- Outflow side (interface `i + 1/2`, cell `i` on its left): `lam * amdq ≤ (h_i - lam m_i) / 2`,
strictly when `m_r < s2 h_r` and `s1 < 0`. -/
lemma amdq1_bound {lam hl hr ml mr s1 s2 : α} (hlam : 0 < lam) (hl0 : 0 < hl) (hr0 : 0 < hr)
    (H1 : s1 < s2) (H2 : s1 * hl ≤ ml) (H3 : mr ≤ s2 * hr)
    (c1 : lam * |s1| ≤ 1) (c2 : lam * |s2| ≤ 1) (hV : lam * ml ≤ hl) :
    lam * amdq1 hl hr ml mr s1 s2 ≤ (hl - lam * ml) / 2 ∧
      (mr < s2 * hr → s1 < 0 → lam * amdq1 hl hr ml mr s1 s2 < (hl - lam * ml) / 2) := by
  obtain ⟨c1l, c1u⟩ := scaled_bounds hlam c1
  obtain ⟨c2l, c2u⟩ := scaled_bounds hlam c2
  have key := hat1_spec (hl := hl) (hr := hr) (ml := ml) (mr := mr) H1.ne
  set X := hat1 hl hr ml mr s1 s2
  have hVl : -hl ≤ lam * ml := by nlinarith [mul_le_mul_of_nonneg_left H2 hlam.le]
  unfold amdq1
  rcases le_or_gt 0 s1 with hs1 | hs1
  · -- s1 ≥ 0: amdq = 0
    rw [min_eq_right hs1, min_eq_right (hs1.trans H1.le)]
    refine ⟨by linarith, fun _ h => absurd h (not_lt.mpr hs1)⟩
  rcases le_or_gt s2 0 with hs2 | hs2
  · -- s2 ≤ 0: amdq = m_r - m_l
    rw [min_eq_left hs1.le, min_eq_left hs2]
    have e : s1 * (X - hl) + s2 * (hr - X) = mr - ml := by linear_combination key
    rw [e]
    have hmr : mr ≤ 0 := H3.trans (mul_nonpos_of_nonpos_of_nonneg hs2 hr0.le)
    refine ⟨by nlinarith [mul_nonpos_of_nonneg_of_nonpos hlam.le hmr], fun H3s _ => ?_⟩
    have hmr' : mr < 0 := lt_of_lt_of_le H3s (mul_nonpos_of_nonpos_of_nonneg hs2 hr0.le)
    nlinarith [mul_neg_of_pos_of_neg hlam hmr']
  · -- subsonic: amdq = s1 (X - h_l)
    rw [min_eq_left hs1.le, min_eq_right hs2.le, zero_mul, add_zero]
    have hpos : 0 < lam * (s2 - s1) := mul_pos hlam (by linarith)
    have e : lam * (s2 - s1) * ((hl - lam * ml) / 2 - lam * (s1 * (X - hl))) =
        ((lam * s2) * (1 + lam * s1) * (hl - lam * ml) + (-(lam * s1)) * (1 - lam * s2) * (hl + lam * ml)) / 2
          + (-(lam * s1)) * (lam * (s2 * hr - mr)) := by
      linear_combination (lam ^ 2 * s1) * key
    have hP : 0 ≤ lam * s2 := mul_nonneg hlam.le hs2.le
    have hM : 0 ≤ -(lam * s1) := by nlinarith
    have hin : 0 ≤ lam * (s2 * hr - mr) := mul_nonneg hlam.le (by linarith)
    have t1 : 0 ≤ (lam * s2) * (1 + lam * s1) * (hl - lam * ml) :=
      mul_nonneg (mul_nonneg hP (by linarith)) (by linarith)
    have t2 : 0 ≤ (-(lam * s1)) * (1 - lam * s2) * (hl + lam * ml) :=
      mul_nonneg (mul_nonneg hM (by linarith)) (by linarith)
    constructor
    · have : 0 ≤ lam * (s2 - s1) * ((hl - lam * ml) / 2 - lam * (s1 * (X - hl))) := by
        rw [e]; nlinarith [mul_nonneg hM hin]
      have := (mul_nonneg_iff_of_pos_left hpos).mp this
      linarith
    · intro H3s _
      have hM' : 0 < -(lam * s1) := by have := mul_neg_of_pos_of_neg hlam hs1; linarith
      have hin' : 0 < lam * (s2 * hr - mr) := mul_pos hlam (by linarith)
      have : 0 < lam * (s2 - s1) * ((hl - lam * ml) / 2 - lam * (s1 * (X - hl))) := by
        rw [e]; have := mul_pos hM' hin'; linarith
      have := (mul_pos_iff_of_pos_left hpos).mp this
      linarith

/-- The cell-level statement (SCOPE.md section b) in plain variables: cells `i - 1, i, i + 1` hold
depths `a, b, c` and momenta `ma, mb, mc`; `(sL1, sL2)` and `(sR1, sR2)` are the speeds at
`i - 1/2` and `i + 1/2`. -/
lemma cell_bound {lam a b c ma mb mc sL1 sL2 sR1 sR2 : α} (hlam : 0 < lam)
    (ha : 0 < a) (hb : 0 < b) (hc : 0 < c)
    (HL1 : sL1 < sL2) (HL2 : sL1 * a ≤ ma) (HL3 : mb ≤ sL2 * b)
    (HR1 : sR1 < sR2) (HR2 : sR1 * b ≤ mb) (HR3 : mc ≤ sR2 * c)
    (cL1 : lam * |sL1| ≤ 1) (cL2 : lam * |sL2| ≤ 1) (cR1 : lam * |sR1| ≤ 1) (cR2 : lam * |sR2| ≤ 1) :
    0 ≤ b - lam * (apdq1 a b ma mb sL1 sL2 + amdq1 b c mb mc sR1 sR2) ∧
      (sL1 * a < ma → mb < sL2 * b → sR1 * b < mb → mc < sR2 * c →
        0 < b - lam * (apdq1 a b ma mb sL1 sL2 + amdq1 b c mb mc sR1 sR2)) := by
  have hU1 : -b ≤ lam * mb := by
    obtain ⟨l, _⟩ := scaled_bounds hlam cR1
    nlinarith [mul_le_mul_of_nonneg_left HR2 hlam.le]
  have hU2 : lam * mb ≤ b := by
    obtain ⟨_, u⟩ := scaled_bounds hlam cL2
    nlinarith [mul_le_mul_of_nonneg_left HL3 hlam.le]
  obtain ⟨L, Ls⟩ := apdq1_bound hlam ha hb HL1 HL2 HL3 cL1 cL2 hU1
  obtain ⟨R, Rs⟩ := amdq1_bound hlam hb hc HR1 HR2 HR3 cR1 cR2 hU2
  refine ⟨by linarith, fun HL2s HL3s HR2s HR3s => ?_⟩
  rcases lt_or_ge 0 sL2 with hs | hs
  · have := Ls HL2s hs
    linarith
  · -- sL2 ≤ 0, so sR1 b < mb < sL2 b ≤ 0 gives sR1 < 0
    have hsR1 : sR1 < 0 := by
      by_contra hn
      have h1 := mul_nonneg (not_lt.mp hn) hb.le
      have h2 := mul_nonpos_of_nonpos_of_nonneg hs hb.le
      linarith
    have := Rs HR3s hsR1
    linarith

omit [IsStrictOrderedRing α] [NeZero N] in
/-- `stepH` of the HLL fluctuations at cell `i`, in the variables of `cell_bound`. -/
lemma stepH_hll_eq (lam : α) (h hu s1 s2 : ZMod N → α) (i : ZMod N) :
    stepH lam h (hllAmdqH h hu s1 s2) (hllApdqH h hu s1 s2) i =
      h i - lam * (apdq1 (h (i - 1)) (h i) (hu (i - 1)) (hu i) (s1 (i - 1)) (s2 (i - 1)) +
        amdq1 (h i) (h (i + 1)) (hu i) (hu (i + 1)) (s1 i) (s2 i)) := by
  rw [stepH, hllApdqH_eq, hllAmdqH_eq, sub_add_cancel]

/-! ### The theorems -/

omit [NeZero N] in
/-- Section b's theorem, for any speeds with (H1)-(H3), at the cell's own Courant number. -/
theorem hll_depth_nonneg (lam : α) (hlam : 0 ≤ lam) (h hu s1 s2 : ZMod N → α) (hh : ∀ j, 0 < h j)
    (H1 : ∀ j, s1 j < s2 j) (H2 : ∀ j, s1 j ≤ hu j / h j) (H3 : ∀ j, hu (j + 1) / h (j + 1) ≤ s2 j)
    (i : ZMod N) (hcfl : ∀ j, (j = i - 1 ∨ j = i) → lam * |s1 j| ≤ 1 ∧ lam * |s2 j| ≤ 1) :
    0 ≤ stepH lam h (hllAmdqH h hu s1 s2) (hllApdqH h hu s1 s2) i := by
  rcases hlam.eq_or_lt with h0 | hlam
  · rw [stepH, ← h0, zero_mul, sub_zero]; exact (hh i).le
  rw [stepH_hll_eq]
  have H2' : ∀ j, s1 j * h j ≤ hu j := fun j => (le_div_iff₀ (hh j)).mp (H2 j)
  have H3' : ∀ j, hu (j + 1) ≤ s2 j * h (j + 1) := fun j => (div_le_iff₀ (hh _)).mp (H3 j)
  have H3L := H3' (i - 1)
  rw [sub_add_cancel] at H3L
  obtain ⟨cL1, cL2⟩ := hcfl (i - 1) (Or.inl rfl)
  obtain ⟨cR1, cR2⟩ := hcfl i (Or.inr rfl)
  exact (cell_bound hlam (hh _) (hh i) (hh _) (H1 _) (H2' _) H3L (H1 i) (H2' i) (H3' i)
    cL1 cL2 cR1 cR2).1

omit [NeZero N] in
/-- The strict form: (H2), (H3) strict and lam > 0 give h' > 0, also at Courant number 1. -/
theorem hll_depth_pos (lam : α) (hlam : 0 < lam) (h hu s1 s2 : ZMod N → α) (hh : ∀ j, 0 < h j)
    (H1 : ∀ j, s1 j < s2 j) (H2 : ∀ j, s1 j < hu j / h j) (H3 : ∀ j, hu (j + 1) / h (j + 1) < s2 j)
    (i : ZMod N) (hcfl : ∀ j, (j = i - 1 ∨ j = i) → lam * |s1 j| ≤ 1 ∧ lam * |s2 j| ≤ 1) :
    0 < stepH lam h (hllAmdqH h hu s1 s2) (hllApdqH h hu s1 s2) i := by
  rw [stepH_hll_eq]
  have H2' : ∀ j, s1 j * h j < hu j := fun j => (lt_div_iff₀ (hh j)).mp (H2 j)
  have H3' : ∀ j, hu (j + 1) < s2 j * h (j + 1) := fun j => (div_lt_iff₀ (hh _)).mp (H3 j)
  have H3L := H3' (i - 1)
  rw [sub_add_cancel] at H3L
  obtain ⟨cL1, cL2⟩ := hcfl (i - 1) (Or.inl rfl)
  obtain ⟨cR1, cR2⟩ := hcfl i (Or.inr rfl)
  exact (cell_bound hlam (hh _) (hh i) (hh _) (H1 _) (H2' _).le H3L.le (H1 i) (H2' i).le (H3' i).le
    cL1 cL2 cR1 cR2).2 (H2' _) H3L (H2' i) (H3' i)

omit [NeZero N] in
/-- A non-negative value whose square is a positive multiple of a positive number is positive. -/
lemma pos_of_sq_eq {x y : α} (hx : 0 ≤ x) (hy : 0 < y) (e : x ^ 2 = y) : 0 < x := by
  rcases hx.eq_or_lt with h0 | h0
  · rw [← h0] at e; linarith [e.symm.le.trans (by norm_num : (0 : α) ^ 2 ≤ 0)]
  · exact h0

omit [NeZero N] in
/-- PyClaw's HLL at any accepted step (cfl = lam * max |s| ≤ 1 over every interface) keeps h > 0. -/
theorem pyclaw_hll_depth_pos (g lam : α) (hg : 0 < g) (hlam : 0 < lam) (h hu c r cb : ZMod N → α)
    (hh : ∀ j, 0 < h j) (hc : ∀ j, 0 ≤ c j ∧ c j ^ 2 = g * h j) (hr : ∀ j, 0 ≤ r j ∧ r j ^ 2 = h j)
    (hcb : ∀ j, 0 ≤ cb j ∧ cb j ^ 2 = g * (h j + h (j + 1)) / 2)
    (hcfl : ∀ j, lam * |hllS1 h hu c r cb j| ≤ 1 ∧ lam * |hllS2 h hu c r cb j| ≤ 1) (i : ZMod N) :
    0 < stepH lam h (hllAmdqH h hu (hllS1 h hu c r cb) (hllS2 h hu c r cb))
      (hllApdqH h hu (hllS1 h hu c r cb) (hllS2 h hu c r cb)) i := by
  have cpos : ∀ j, 0 < c j := fun j =>
    pos_of_sq_eq (hc j).1 (mul_pos hg (hh j)) (hc j).2
  have cbpos : ∀ j, 0 < cb j := fun j =>
    pos_of_sq_eq (hcb j).1 (by have := hh j; have := hh (j + 1); positivity) (hcb j).2
  have S1le : ∀ j, hllS1 h hu c r cb j ≤ hu j / h j - c j := fun j =>
    (min_le_right _ _).trans (min_le_right _ _)
  have S1le' : ∀ j, hllS1 h hu c r cb j ≤ roeU r hu j - cb j := fun j =>
    (min_le_left _ _).trans (min_le_right _ _)
  have S2ge : ∀ j, hu (j + 1) / h (j + 1) + c (j + 1) ≤ hllS2 h hu c r cb j := fun j =>
    (le_max_left _ _).trans (le_max_right _ _)
  have S2ge' : ∀ j, roeU r hu j + cb j ≤ hllS2 h hu c r cb j := fun j =>
    (le_max_left _ _).trans (le_max_left _ _)
  refine hll_depth_pos lam hlam h hu _ _ hh (fun j => ?_) (fun j => ?_) (fun j => ?_) i
    (fun j _ => hcfl j)
  · linarith [S1le' j, S2ge' j, cbpos j]
  · linarith [S1le j, cpos j]
  · linarith [S2ge j, cpos (j + 1)]

omit [NeZero N] in
/-- One interface: the Roe speeds lie within the larger state speed of the two cells
(SCOPE.md section b, "The verifier's state CFL"). -/
lemma roe_speeds_le_state {g hl hr ml mr cl cr rl rr cbar : α} (hg : 0 < g) (hl0 : 0 < hl)
    (hr0 : 0 < hr) (hcl : 0 ≤ cl ∧ cl ^ 2 = g * hl) (hcr : 0 ≤ cr ∧ cr ^ 2 = g * hr)
    (hrl : 0 ≤ rl ∧ rl ^ 2 = hl) (hrr : 0 ≤ rr ∧ rr ^ 2 = hr)
    (hcb : 0 ≤ cbar ∧ cbar ^ 2 = g * (hl + hr) / 2) (M : α)
    (hML : |ml / hl| + cl ≤ M) (hMR : |mr / hr| + cr ≤ M) :
    (ml / rl + mr / rr) / (rl + rr) + cbar ≤ M ∧ -M ≤ (ml / rl + mr / rr) / (rl + rr) - cbar := by
  have rl0 : 0 < rl := pos_of_sq_eq hrl.1 hl0 hrl.2
  have rr0 : 0 < rr := pos_of_sq_eq hrr.1 hr0 hrr.2
  set ul := ml / hl
  set ur := mr / hr
  have eul : ml / rl = ul * rl := by
    simp only [ul]; rw [← hrl.2]; field_simp
  have eur : mr / rr = ur * rr := by
    simp only [ur]; rw [← hrr.2]; field_simp
  have hsum : 0 < rl + rr := by linarith
  have ubar : (ml / rl + mr / rr) / (rl + rr) * (rl + rr) = ul * rl + ur * rr := by
    rw [div_mul_cancel₀ _ hsum.ne', eul, eur]
  -- cl rr = cr rl: both are non-negative with square g hl hr
  have ecross : cl * rr = cr * rl := by
    refine (sq_eq_sq₀ (mul_nonneg hcl.1 hrr.1) (mul_nonneg hcr.1 hrl.1)).mp ?_
    rw [mul_pow, mul_pow, hcl.2, hcr.2, hrl.2, hrr.2]; ring
  -- cbar (rl + rr) ≤ cl rl + cr rr, by squares
  have hcbar : cbar * (rl + rr) ≤ cl * rl + cr * rr := by
    have h0 : 0 ≤ cl * rl + cr * rr := by
      have := mul_nonneg hcl.1 hrl.1; have := mul_nonneg hcr.1 hrr.1; linarith
    have hsq : (cbar * (rl + rr)) ^ 2 ≤ (cl * rl + cr * rr) ^ 2 := by
      have e1 : (cbar * (rl + rr)) ^ 2 = g * (rl ^ 2 + rr ^ 2) / 2 * (rl + rr) ^ 2 := by
        rw [mul_pow, hcb.2, ← hrl.2, ← hrr.2]
      have e2 : (cl * rl + cr * rr) ^ 2 = g * (rl ^ 2 + rr ^ 2) ^ 2 := by
        have : cl * rl * (cr * rr) = (cl * rr) * (cr * rl) := by ring
        have e3 : (cl * rr) * (cr * rl) = g * rl ^ 2 * rr ^ 2 := by
          rw [ecross, ← sq, mul_pow, hcr.2, ← hrr.2]; ring
        have hcl' : cl ^ 2 = g * rl ^ 2 := by rw [hcl.2, hrl.2]
        have hcr' : cr ^ 2 = g * rr ^ 2 := by rw [hcr.2, hrr.2]
        linear_combination rl ^ 2 * hcl' + rr ^ 2 * hcr' + 2 * (this.trans e3)
      rw [e1, e2]
      have : 0 ≤ g * (rl ^ 2 + rr ^ 2) * (rl - rr) ^ 2 / 2 := by positivity
      nlinarith [this]
    exact (abs_le_of_sq_le_sq' hsq h0).2
  have hul := abs_le.mp (show |ul| ≤ M - cl by linarith)
  have hur := abs_le.mp (show |ur| ≤ M - cr by linarith)
  constructor
  · have : ((ml / rl + mr / rr) / (rl + rr) + cbar) * (rl + rr) ≤ M * (rl + rr) := by
      rw [add_mul, ubar]
      have a1 := mul_le_mul_of_nonneg_right hul.2 rl0.le
      have a2 := mul_le_mul_of_nonneg_right hur.2 rr0.le
      linarith
    exact le_of_mul_le_mul_right this hsum
  · have : -M * (rl + rr) ≤ ((ml / rl + mr / rr) / (rl + rr) - cbar) * (rl + rr) := by
      rw [sub_mul, ubar]
      have a1 := mul_le_mul_of_nonneg_right hul.1 rl0.le
      have a2 := mul_le_mul_of_nonneg_right hur.1 rr0.le
      linarith
    exact le_of_mul_le_mul_right this hsum

omit [NeZero N] in
/-- The speed-bound lemma: under the verifier's state CFL, PyClaw's HLL Courant number is ≤ 1. -/
lemma hll_speed_le_state (g lam : α) (hg : 0 < g) (hlam : 0 ≤ lam) (h hu c r cb : ZMod N → α)
    (hh : ∀ j, 0 < h j) (hc : ∀ j, 0 ≤ c j ∧ c j ^ 2 = g * h j) (hr : ∀ j, 0 ≤ r j ∧ r j ^ 2 = h j)
    (hcb : ∀ j, 0 ≤ cb j ∧ cb j ^ 2 = g * (h j + h (j + 1)) / 2)
    (hstate : ∀ j, lam * (|hu j / h j| + c j) ≤ 1) (j : ZMod N) :
    lam * |hllS1 h hu c r cb j| ≤ 1 ∧ lam * |hllS2 h hu c r cb j| ≤ 1 := by
  set M := max (|hu j / h j| + c j) (|hu (j + 1) / h (j + 1)| + c (j + 1))
  have hML : |hu j / h j| + c j ≤ M := le_max_left _ _
  have hMR : |hu (j + 1) / h (j + 1)| + c (j + 1) ≤ M := le_max_right _ _
  have hlamM : lam * M ≤ 1 := by
    rcases le_total (|hu j / h j| + c j) (|hu (j + 1) / h (j + 1)| + c (j + 1)) with hle | hle
    · rw [show M = _ from max_eq_right hle]; exact hstate (j + 1)
    · rw [show M = _ from max_eq_left hle]; exact hstate j
  obtain ⟨hA, hB⟩ := roe_speeds_le_state hg (hh j) (hh (j + 1)) (hc j) (hc (j + 1)) (hr j) (hr (j + 1))
    (hcb j) M hML hMR
  change roeU r hu j + cb j ≤ M at hA
  change -M ≤ roeU r hu j - cb j at hB
  have hcb0 := (hcb j).1
  have hl := abs_le.mp (show |hu j / h j| ≤ M - c j by linarith)
  have hr' := abs_le.mp (show |hu (j + 1) / h (j + 1)| ≤ M - c (j + 1) by linarith)
  have hc0 := (hc j).1
  have hc1 := (hc (j + 1)).1
  have b1 : |hllS1 h hu c r cb j| ≤ M := by
    unfold hllS1
    refine abs_le.mpr ⟨?_, ?_⟩
    · simp only [le_min_iff]; refine ⟨⟨?_, ?_⟩, ?_, ?_⟩ <;> linarith
    · exact (min_le_left _ _).trans ((min_le_left _ _).trans hA)
  have b2 : |hllS2 h hu c r cb j| ≤ M := by
    unfold hllS2
    refine abs_le.mpr ⟨?_, ?_⟩
    · exact hB.trans ((le_max_right _ _).trans (le_max_left _ _))
    · simp only [max_le_iff]; refine ⟨⟨?_, ?_⟩, ?_, ?_⟩ <;> linarith
  exact ⟨(mul_le_mul_of_nonneg_left b1 hlam).trans hlamM, (mul_le_mul_of_nonneg_left b2 hlam).trans hlamM⟩

/-- Witness R3 of SCOPE.md section c (g = 1): the roots are the roots, the state CFL is exactly 1,
PyClaw accepts the Roe step (every `lam * |s| ≤ 1`), and cell 1's depth is `-121/400`. -/
theorem roe_r3_negative_depth :
    let h : ZMod 4 → ℚ := ![49, 289, 961, 289]
    let hu : ZMod 4 → ℚ := ![-7595/2, -44795/2, 29791/2, 0]
    let r : ZMod 4 → ℚ := ![7, 17, 31, 17]
    let cb : ZMod 4 → ℚ := ![13, 25, 25, 13]
    let lam : ℚ := 2/189
    (∀ j, r j ^ 2 = h j) ∧ (∀ j, cb j ^ 2 = (h j + h (j + 1)) / 2) ∧
    (∀ j, lam * (|hu j / h j| + r j) ≤ 1) ∧
    (∀ j, lam * |roeU r hu j - cb j| ≤ 1 ∧ lam * |roeU r hu j + cb j| ≤ 1) ∧
    stepH lam h (roeAmdqH h hu r cb) (roeApdqH h hu r cb) 1 = -121/400 := by
  decide +kernel

end PhysVerify.ShallowWaterHLL
