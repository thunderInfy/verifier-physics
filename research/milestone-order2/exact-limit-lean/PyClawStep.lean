import PhysVerify.BurgersOrder2

/-!
# One order-2 step of PyClaw's classic Python kernel for Burgers' equation, on periodic cells

`pyclawStep` follows the vendored Python lines, one definition per quantity of the code. Paths in the docstrings are
under `physverify/solvers/vendor/clawpack/`. Interface `j` lies between the cells `j` and `j + 1`, so `q_l = u j` and
`q_r = u (j + 1)`. Arithmetic is exact, in any linearly ordered field, and `dt/dx = nu` is constant (no aux array).

That the Python file means these definitions is read line by line and tested (`check.py`), not proved.

Below that, `burgersStepFix` is `burgersStep` of `PhysVerify/BurgersOrder2.lean` with the entropy fix, and
`pyclawStep_false`, `pyclawStep_true` show that `pyclawStep` is one or the other.
-/

namespace OrderTwoLimit

open PhysVerify.BurgersOrder2

variable {α : Type*} [Field α] [LinearOrder α]
variable {N : ℕ}

/-! ### The Riemann solver, `riemann/burgers_1D_py.py`, `burgers_1D` -/

/-- `wave = q_r - q_l`, l.46. -/
def pyWave (u : ZMod N → α) (j : ZMod N) : α := u (j + 1) - u j

/-- `s = 0.5 * (q_r + q_l)`, l.47. -/
def pySpeed (u : ZMod N → α) (j : ZMod N) : α := 1 / 2 * (u (j + 1) + u j)

/-- `amdq`: the smaller of `s` and 0, times `wave` (l.49-51); with `efix`, `-0.5 * q_l**2` where `q_l < 0` and
`q_r > 0` (l.55-57). -/
def pyAmdq (efix : Bool) (u : ZMod N → α) (j : ZMod N) : α :=
  if efix = true ∧ u j < 0 ∧ 0 < u (j + 1) then -(1 / 2) * u j ^ 2 else min (pySpeed u j) 0 * pyWave u j

/-- `apdq`: the larger of `s` and 0, times `wave` (l.49-50, l.52); with `efix`, `0.5 * q_r**2` where `q_l < 0` and
`q_r > 0` (l.55-56, l.58). -/
def pyApdq (efix : Bool) (u : ZMod N → α) (j : ZMod N) : α :=
  if efix = true ∧ u j < 0 ∧ 0 < u (j + 1) then 1 / 2 * u (j + 1) ^ 2 else max (pySpeed u j) 0 * pyWave u j

/-! ### The limiter functions, `pyclaw/limiters/tvd.py`, `limiter_functions` entries 1 to 4 (l.450-453) -/

/-- The entries 1 to 4 of `limiter_functions`. Entry 2 of PyClaw 5.15.0 is called superbee there; it is `min(1, 2r)` cut at 0. -/
inductive PyClawLimiter
  | minmod
  | superbeePy
  | vanLeer
  | mc

/-- The number under which `limiter_functions` holds the limiter, `pyclaw/limiters/tvd.py` l.450-453. -/
def PyClawLimiter.number : PyClawLimiter → ℕ
  | .minmod => 1
  | .superbeePy => 2
  | .vanLeer => 3
  | .mc => 4

/-- The bodies in `pyclaw/limiters/tvd.py` of PyClaw 5.15.0: `minmod_limiter` l.141-152; `superbee_limiter` l.155-170 (the largest of 0,
`min(1, 2r)` and `min(0, r)`); entry 3, l.452; `mc_limiter` l.172-185. -/
def pyLimiter : PyClawLimiter → α → α
  | .minmod, r => max 0 (min 1 r)
  | .superbeePy, r => max (max 0 (min 1 (2 * r))) (min 0 r)
  | .vanLeer, r => (r + |r|) / (1 + |r|)
  | .mc, r => max 0 (min (min ((1 + r) / 2) 2) (2 * r))

/-! ### Limiting the waves, `pyclaw/limiters/tvd.py`, `limit` -/

/-- `wave_norm2`, the square of the wave, l.106. -/
def pyWaveNorm2 (u : ZMod N → α) (j : ZMod N) : α := pyWave u j ^ 2

/-- `wave_zero_mask`: 1 where `wave_norm2 == 0`, else 0, l.107. -/
def pyZeroMask (u : ZMod N → α) (j : ZMod N) : α := if pyWaveNorm2 u j = 0 then 1 else 0

/-- `dotls`, the product of the waves `j + 1` and `j`, l.113. -/
def pyDotls (u : ZMod N → α) (j : ZMod N) : α := pyWave u (j + 1) * pyWave u j

/-- `spos`: 1 where `s > 0`, else 0, l.116. -/
def pySpos (u : ZMod N → α) (j : ZMod N) : α := if 0 < pySpeed u j then 1 else 0

/-- `r = (spos * dotls[j-1] + (1 - spos) * dotls[j]) / wave_norm2`, masked and filled with 0 where `wave_norm2` is 0,
l.121-126. -/
def pyRatio (u : ZMod N → α) (j : ZMod N) : α :=
  if pyWaveNorm2 u j = 0 then 0
  else (pySpos u j * pyDotls u (j - 1) + (1 - pySpos u j) * pyDotls u j) / pyWaveNorm2 u j

/-- The limited wave, `wave * wave_zero_mask + wlimitr * wave * wave_nonzero_mask`, l.108 and l.135-137. -/
def pyLimitedWave (lim : PyClawLimiter) (u : ZMod N → α) (j : ZMod N) : α :=
  pyWave u j * pyZeroMask u j + pyLimiter lim (pyRatio u j) * pyWave u j * (1 - pyZeroMask u j)

/-! ### The step, `pyclaw/classic/solver.py`, `ClawSolver1D.step_hyperbolic`, `kernel_language == 'Python'` -/

/-- `q` after the two Godunov updates: first `apdq` of the interface on the left, then `amdq` of the interface on the
right, l.342-344. -/
def pyGodunov (efix : Bool) (nu : α) (u : ZMod N → α) (i : ZMod N) : α :=
  u i - nu * pyApdq efix u (i - 1) - nu * pyAmdq efix u i

/-- The correction `f[i] = 0.5 * sabs * om * wave`, all at the interface `i - 1` on the left of cell `i`, with
`om = 1 - sabs * dtdxave` and `dtdxave = 0.5 * (dtdx + dtdx)`, l.363 and l.372-376. -/
def pyF (lim : PyClawLimiter) (nu : α) (u : ZMod N → α) (i : ZMod N) : α :=
  1 / 2 * |pySpeed u (i - 1)| * (1 - |pySpeed u (i - 1)| * (1 / 2 * (nu + nu))) * pyLimitedWave lim u (i - 1)

/-- One step, order 2: the Godunov update, then `q[i] -= dtdx * (f[i+1] - f[i])`, l.379-380. -/
def pyclawStep (lim : PyClawLimiter) (efix : Bool) (nu : α) (u : ZMod N → α) (i : ZMod N) : α :=
  pyGodunov efix nu u i - nu * (pyF lim nu u (i + 1) - pyF lim nu u i)

/-! ### The same step in the notation of `PhysVerify/BurgersOrder2.lean` -/

/-- The Python limiter 2 of PyClaw 5.15.0 (it is not superbee). -/
def pyclawPySuperbee (r : α) : α := max 0 (min 1 (2 * r))

/-- Van Leer, `2r/(1 + r)` for `r > 0`, else 0. -/
def vanLeer (r : α) : α := if 0 < r then 2 * r / (1 + r) else 0

/-- Textbook superbee, `max(0, min(1, 2r), min(2, r))`. The Python limiter table of PyClaw 5.15.0 does not have it. -/
def superbee (r : α) : α := max 0 (max (min 1 (2 * r)) (min 2 r))

/-- The limiter's function. -/
def PyClawLimiter.phi : PyClawLimiter → α → α
  | .minmod => PhysVerify.BurgersOrder2.minmod
  | .superbeePy => pyclawPySuperbee
  | .vanLeer => OrderTwoLimit.vanLeer
  | .mc => PhysVerify.BurgersOrder2.mc

/-- The left-going part at interface `j`: `-(u j)^2/2` where `u j < 0 < u (j + 1)`, else `min(s, 0) Delta`. -/
def fixMinus (u : ZMod N → α) (j : ZMod N) : α :=
  if u j < 0 ∧ 0 < u (j + 1) then -(u j) ^ 2 / 2 else min (bSpeed u j) 0 * (u (j + 1) - u j)

/-- The right-going part at interface `j`: `(u (j + 1))^2/2` where `u j < 0 < u (j + 1)`, else `max(s, 0) Delta`. -/
def fixPlus (u : ZMod N → α) (j : ZMod N) : α :=
  if u j < 0 ∧ 0 < u (j + 1) then u (j + 1) ^ 2 / 2 else max (bSpeed u j) 0 * (u (j + 1) - u j)

/-- `burgersStep` with the entropy fix on. -/
def burgersStepFix (φ : α → α) (ν : α) (u : ZMod N → α) (i : ZMod N) : α :=
  u i - ν * (fixPlus u (i - 1) + fixMinus u i) - (bCorr φ ν u i - bCorr φ ν u (i - 1))

variable [IsStrictOrderedRing α]

theorem pyLimiter_eq (lim : PyClawLimiter) (r : α) : pyLimiter lim r = lim.phi r := by
  cases lim
  · rfl
  · exact max_eq_left ((min_le_left 0 r).trans (le_max_left _ _))
  · simp only [pyLimiter, PyClawLimiter.phi, vanLeer]
    split_ifs with h
    · rw [abs_of_pos h, two_mul]
    · rw [abs_of_nonpos (not_lt.mp h), add_neg_cancel, zero_div]
  · simp only [pyLimiter, PyClawLimiter.phi, PhysVerify.BurgersOrder2.mc]
    rw [min_comm (2 * r), min_right_comm]

omit [LinearOrder α] [IsStrictOrderedRing α] in
/-- The quotient of products is the quotient of jumps. -/
lemma quotient_eq (a d : α) (h : d ≠ 0) : a * d / d ^ 2 = a / d := by
  field_simp

lemma pySpeed_eq (u : ZMod N → α) (j : ZMod N) : pySpeed u j = bSpeed u j := by
  unfold pySpeed bSpeed; ring

lemma pyRatio_eq (u : ZMod N → α) (j : ZMod N) : pyRatio u j = bRatio u j := by
  unfold pyRatio bRatio pySpos pyDotls pyWaveNorm2
  rw [pySpeed_eq]
  by_cases h : pyWave u j = 0
  · have h' : u (j + 1) - u j = 0 := h
    simp [h, h']
  rw [if_neg (pow_ne_zero 2 h)]
  split_ifs
  · rw [one_mul, sub_self, zero_mul, add_zero, sub_add_cancel, mul_comm, quotient_eq _ _ h]
    simp only [pyWave, sub_add_cancel]
  · rw [zero_mul, zero_add, sub_zero, one_mul, quotient_eq _ _ h]
    rfl

lemma pyLimitedWave_eq (lim : PyClawLimiter) (u : ZMod N → α) (j : ZMod N) :
    pyLimitedWave lim u j = lim.phi (bRatio u j) * (u (j + 1) - u j) := by
  unfold pyLimitedWave pyZeroMask pyWaveNorm2
  rw [pyRatio_eq, pyLimiter_eq]
  by_cases h : pyWave u j = 0
  · have h' : u (j + 1) - u j = 0 := h
    simp [h, h']
  · rw [if_neg (pow_ne_zero 2 h)]
    unfold pyWave
    ring

lemma pyF_eq (lim : PyClawLimiter) (nu : α) (u : ZMod N → α) (i : ZMod N) :
    nu * pyF lim nu u i = bCorr lim.phi nu u (i - 1) := by
  unfold pyF bCorr
  rw [pyLimitedWave_eq, pySpeed_eq]
  ring

/-- With the entropy fix off, `pyclawStep` is `burgersStep`. -/
theorem pyclawStep_false (lim : PyClawLimiter) :
    (pyclawStep lim false : α → (ZMod N → α) → ZMod N → α) = burgersStep lim.phi := by
  funext nu u i
  unfold pyclawStep pyGodunov
  rw [mul_sub, pyF_eq, pyF_eq, add_sub_cancel_right]
  simp only [pyApdq, pyAmdq, Bool.false_eq_true, false_and, if_false, pySpeed_eq, pyWave, burgersStep, sub_add_cancel]
  ring

/-- With the entropy fix on, `pyclawStep` is `burgersStepFix`. -/
theorem pyclawStep_true (lim : PyClawLimiter) :
    (pyclawStep lim true : α → (ZMod N → α) → ZMod N → α) = burgersStepFix lim.phi := by
  funext nu u i
  have hp : pyApdq true u (i - 1) = fixPlus u (i - 1) := by
    simp only [pyApdq, fixPlus, true_and, pySpeed_eq, pyWave]
    split_ifs <;> ring
  have hm : pyAmdq true u i = fixMinus u i := by
    simp only [pyAmdq, fixMinus, true_and, pySpeed_eq, pyWave]
    split_ifs <;> ring
  unfold pyclawStep pyGodunov burgersStepFix
  rw [mul_sub, pyF_eq, pyF_eq, add_sub_cancel_right, hp, hm]
  ring

end OrderTwoLimit
