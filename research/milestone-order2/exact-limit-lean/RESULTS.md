# The exact limit of one order-2 PyClaw step for Burgers' equation, in Lean

**For one step of PyClaw's classic order-2 Python kernel for Burgers' equation, transcribed line by line from the
vendored source, with the minmod, van Leer, MC or Python "superbee" limiter, the entropy fix off or on, periodic cells
and exact arithmetic, each of the following two properties holds for all data with nu |u_j| <= lam exactly when
lam <= 1 - P/8, where nu = dt/dx, P = 1 for minmod (limit 7/8) and P = 2 for the other three (limit 3/4).**

- (R) Every new cell lies between the smallest and the largest of its three old cells.
- (T) The total variation does not rise.

The same limit 1 - P/8 is proved for our step with any limiter of a class ("The limit is exact for a class of limiters").

The hand proof, its sources and the prior art are in [EXACT_LIMIT.md](../EXACT_LIMIT.md). Lean 4.30.0-rc1, 2026-12-25.

These statements bound nu |u_j|, with the cell values. The wave Courant number, which PyClaw controls, is a different
number: it is nu times the largest |u_j + u_{j+1}|/2.

## The two statements

From `NotAbove.lean`. The numbers are in any linearly ordered field `α`, for example the rationals or the reals.
`InRange` is (R). `TV` is the periodic total variation of `lean/PhysVerify/Harten.lean`.

```lean
theorem pyclaw_range_iff (lim : PyClawLimiter) (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (pyclawStep lim efix nu u)) ↔ lam ≤ 1 - lim.P / 8

theorem pyclaw_tv_iff (lim : PyClawLimiter) (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (pyclawStep lim efix nu u) ≤ TV u) ↔ lam ≤ 1 - lim.P / 8

def PyClawLimiter.P : PyClawLimiter → α
  | .minmod => 1
  | _ => 2

def InRange (u v : ZMod N → α) : Prop :=
  ∀ i, min (u (i - 1)) (min (u i) (u (i + 1))) ≤ v i ∧ v i ≤ max (u (i - 1)) (max (u i) (u (i + 1)))
```

For a negative `lam` no data meet the bound, and both sides are true.

## The step

`PyClawStep.lean` has one definition per quantity of the code. The docstrings there name the file and the lines.
Interface `j` lies between the cells `j` and `j + 1`. The entries 1 to 4 of the Python limiter table in PyClaw 5.15.0
are `minmod`, `superbeePy`, `vanLeer`, `mc`. PyClaw calls entry 2 superbee, but in 5.15.0 it computes min(1, 2r). It has since
been fixed upstream (see [SUPERBEE.md](../SUPERBEE.md)).

```lean
def pyWave (u : ZMod N → α) (j : ZMod N) : α := u (j + 1) - u j

def pySpeed (u : ZMod N → α) (j : ZMod N) : α := 1 / 2 * (u (j + 1) + u j)

def pyAmdq (efix : Bool) (u : ZMod N → α) (j : ZMod N) : α :=
  if efix = true ∧ u j < 0 ∧ 0 < u (j + 1) then -(1 / 2) * u j ^ 2 else min (pySpeed u j) 0 * pyWave u j

def pyApdq (efix : Bool) (u : ZMod N → α) (j : ZMod N) : α :=
  if efix = true ∧ u j < 0 ∧ 0 < u (j + 1) then 1 / 2 * u (j + 1) ^ 2 else max (pySpeed u j) 0 * pyWave u j

def pyLimiter : PyClawLimiter → α → α
  | .minmod, r => max 0 (min 1 r)
  | .superbeePy, r => max (max 0 (min 1 (2 * r))) (min 0 r)
  | .vanLeer, r => (r + |r|) / (1 + |r|)
  | .mc, r => max 0 (min (min ((1 + r) / 2) 2) (2 * r))

def pyWaveNorm2 (u : ZMod N → α) (j : ZMod N) : α := pyWave u j ^ 2

def pyZeroMask (u : ZMod N → α) (j : ZMod N) : α := if pyWaveNorm2 u j = 0 then 1 else 0

def pyDotls (u : ZMod N → α) (j : ZMod N) : α := pyWave u (j + 1) * pyWave u j

def pySpos (u : ZMod N → α) (j : ZMod N) : α := if 0 < pySpeed u j then 1 else 0

def pyRatio (u : ZMod N → α) (j : ZMod N) : α :=
  if pyWaveNorm2 u j = 0 then 0
  else (pySpos u j * pyDotls u (j - 1) + (1 - pySpos u j) * pyDotls u j) / pyWaveNorm2 u j

def pyLimitedWave (lim : PyClawLimiter) (u : ZMod N → α) (j : ZMod N) : α :=
  pyWave u j * pyZeroMask u j + pyLimiter lim (pyRatio u j) * pyWave u j * (1 - pyZeroMask u j)

def pyGodunov (efix : Bool) (nu : α) (u : ZMod N → α) (i : ZMod N) : α :=
  u i - nu * pyApdq efix u (i - 1) - nu * pyAmdq efix u i

def pyF (lim : PyClawLimiter) (nu : α) (u : ZMod N → α) (i : ZMod N) : α :=
  1 / 2 * |pySpeed u (i - 1)| * (1 - |pySpeed u (i - 1)| * (1 / 2 * (nu + nu))) * pyLimitedWave lim u (i - 1)

def pyclawStep (lim : PyClawLimiter) (efix : Bool) (nu : α) (u : ZMod N → α) (i : ZMod N) : α :=
  pyGodunov efix nu u i - nu * (pyF lim nu u (i + 1) - pyF lim nu u i)
```

**The transcription is by hand. That the Python file means these definitions is tested, not proved.** `check.py`
evaluates `pyclawStep` in Lean and runs the vendored Python code on fractions, for the four limiters, the fix off and
on, and nu = 3/4, 9/10, 7/4. The data are 50 periodic sets of 1 to 9 cells; 35 have a cell with u_j < 0 < u_{j+1} and 16
have equal neighbours. All 6312 cells agree. Turning the fix on changes 1176 of these cells. Any two limiters differ in
at least 324.

One difference is known. The code divides masked numpy arrays, and numpy also masks a quotient too large for double
precision, about 4.5e307 and above. The Lean step masks only a zero wave.

Two theorems connect the step with `burgersStep` of `lean/PhysVerify/BurgersOrder2.lean`, which has no entropy fix, and
with `burgersStepFix`, the same step with the fix. `lim.phi` is the limiter's function in the usual form.

```lean
theorem pyclawStep_false (lim : PyClawLimiter) :
    (pyclawStep lim false : α → (ZMod N → α) → ZMod N → α) = burgersStep lim.phi

theorem pyclawStep_true (lim : PyClawLimiter) :
    (pyclawStep lim true : α → (ZMod N → α) → ZMod N → α) = burgersStepFix lim.phi

def fixMinus (u : ZMod N → α) (j : ZMod N) : α :=
  if u j < 0 ∧ 0 < u (j + 1) then -(u j) ^ 2 / 2 else min (bSpeed u j) 0 * (u (j + 1) - u j)

def fixPlus (u : ZMod N → α) (j : ZMod N) : α :=
  if u j < 0 ∧ 0 < u (j + 1) then u (j + 1) ^ 2 / 2 else max (bSpeed u j) 0 * (u (j + 1) - u j)

def burgersStepFix (φ : α → α) (ν : α) (u : ZMod N → α) (i : ZMod N) : α :=
  u i - ν * (fixPlus u (i - 1) + fixMinus u i) - (bCorr φ ν u i - bCorr φ ν u (i - 1))
```

## Enough, for a class of limiters

From `Enough.lean`. No symmetry of the limiter is assumed, and every number of cells N >= 1 is allowed.

```lean
structure LimiterClass (φ : α → α) (P : α) : Prop where
  P_pos : 0 < P
  P_le_two : P ≤ 2
  zero : ∀ r, r ≤ 0 → φ r = 0
  nonneg : ∀ r, 0 < r → 0 ≤ φ r
  le_two : ∀ r, 0 < r → φ r ≤ 2
  le_mul : ∀ r, 0 < r → φ r ≤ P * r

theorem enough {N : ℕ} [NeZero N] {φ : α → α} {P : α} (h : LimiterClass φ P) {nu : α} (hnu : 0 ≤ nu)
    (u : ZMod N → α) (hu : ∀ j, nu * |u j| ≤ 1 - P / 8) :
    InRange u (burgersStep φ nu u) ∧ TV (burgersStep φ nu u) ≤ TV u

theorem enough_fix {N : ℕ} [NeZero N] {φ : α → α} {P : α} (h : LimiterClass φ P) {nu : α} (hnu : 0 ≤ nu)
    (u : ZMod N → α) (hu : ∀ j, nu * |u j| ≤ 1 - P / 8) :
    InRange u (burgersStepFix φ nu u) ∧ TV (burgersStepFix φ nu u) ≤ TV u
```

## Not above, for five limiters

From `NotAbove.lean`. `NamedLimiter` has PyClaw's four and the textbook superbee, max(min(1, 2r), min(2, r)), which is
not in the Python table of PyClaw 5.15.0. `NamedLimiter.inClass` puts all five in the class. Six cells break both properties at
every nu in (1 - P/8, 1]:

```lean
def sharpData (P nu : α) : ZMod 6 → α :=
  ![1, 1, 1 - (nu - (1 - P / 8)), 1 / nu - 1, 1 / nu - 1, 1 / nu - 1]

theorem NamedLimiter.inClass (lim : NamedLimiter) : LimiterClass (lim.phi : α → α) lim.P

theorem not_above (lim : NamedLimiter) {nu : α} (h0 : 1 - lim.P / 8 < nu) (h1 : nu ≤ 1) :
    (∀ j, |sharpData lim.P nu j| ≤ 1) ∧ (∃ j, |sharpData lim.P nu j| = 1) ∧
    (¬ InRange (sharpData lim.P nu) (burgersStep lim.phi nu (sharpData lim.P nu)) ∧
      ¬ TV (burgersStep lim.phi nu (sharpData lim.P nu)) ≤ TV (sharpData lim.P nu)) ∧
    (¬ InRange (sharpData lim.P nu) (burgersStepFix lim.phi nu (sharpData lim.P nu)) ∧
      ¬ TV (burgersStepFix lim.phi nu (sharpData lim.P nu)) ≤ TV (sharpData lim.P nu))
```

For the textbook superbee the limit is again 3/4, with the fix off and on:

```lean
theorem superbee_range_iff (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (burgersStep superbee nu u)) ↔ lam ≤ 1 - 2 / 8

theorem superbee_tv_iff (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (burgersStep superbee nu u) ≤ TV u) ↔ lam ≤ 1 - 2 / 8

theorem superbee_fix_range_iff (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (burgersStepFix superbee nu u)) ↔ lam ≤ 1 - 2 / 8

theorem superbee_fix_tv_iff (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (burgersStepFix superbee nu u) ≤ TV u) ↔ lam ≤ 1 - 2 / 8
```

## The limit is exact for a class of limiters

From `ClassLimit.lean`. Above, the failure is proved limiter by limiter. It holds for every limiter in `LimiterClass`
whose phi(r)/r comes arbitrarily close to a number Q at arbitrarily small r > 0. It need not have a limit there. Then both
properties fail at every nu in (1 - Q/8, 1]:

```lean
def SlopeNearZero (φ : α → α) (Q : α) : Prop :=
  ∀ eta, 0 < eta → ∀ delta, 0 < delta → ∃ r, 0 < r ∧ r < delta ∧ (Q - eta) * r ≤ φ r

theorem class_not_above {φ : α → α} {P Q : α} (h : LimiterClass φ P) (hQ : SlopeNearZero φ Q) {nu : α}
    (h0 : 1 - Q / 8 < nu) (h1 : nu ≤ 1) :
    ∃ u : ZMod 6 → α, (∀ j, |u j| ≤ 1) ∧ (∃ j, |u j| = 1) ∧
      (¬ InRange u (burgersStep φ nu u) ∧ ¬ TV (burgersStep φ nu u) ≤ TV u) ∧
      (¬ InRange u (burgersStepFix φ nu u) ∧ ¬ TV (burgersStepFix φ nu u) ≤ TV u)
```

The data are 1, 1, 1 - e, B, B, B with B = 1/nu - 1 and a small e that depends on phi. With Q = P the two halves meet,
and 1 - P/8 is the exact limit for (R) and for (T), with the fix off and on:

```lean
def classStep {N : ℕ} (φ : α → α) (efix : Bool) : α → (ZMod N → α) → ZMod N → α :=
  if efix = true then burgersStepFix φ else burgersStep φ

theorem class_range_iff {φ : α → α} {P : α} (h : LimiterClass φ P) (hP : SlopeNearZero φ P) (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep φ efix nu u)) ↔ lam ≤ 1 - P / 8

theorem class_tv_iff {φ : α → α} {P : α} (h : LimiterClass φ P) (hP : SlopeNearZero φ P) (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep φ efix nu u) ≤ TV u) ↔ lam ≤ 1 - P / 8
```

The hypotheses hold for the five limiters above, with their P, and for Koren's limiter with P = 2, so its limit is 3/4:

```lean
theorem NamedLimiter.slopeNearZero (lim : NamedLimiter) : SlopeNearZero (lim.phi : α → α) lim.P

def koren (r : α) : α := max 0 (min (min (2 * r) ((1 + 2 * r) / 3)) 2)

theorem koren_inClass : LimiterClass (koren : α → α) 2

theorem koren_slopeNearZero : SlopeNearZero (koren : α → α) 2
```

These theorems are about our step `burgersStep` or `burgersStepFix` with that phi. Only the four limiters of
`PyClawLimiter` are tied to a program, by the transcription and the test above.

If the largest value of phi(r)/r is not approached near 0, the two halves leave a gap. For van Albada's limiter,
(r^2 + r)/(1 + r^2) for r > 0, that largest value is (1 + sqrt 2)/2, at r = sqrt 2 - 1, and phi(r)/r tends to 1 at 0. So
lam <= 1 - (1 + sqrt 2)/16, about 0.849, is enough, and both properties can fail just above 7/8. **The exact limit between
the two is not known.** These numbers are derived by hand from the two halves, not proved in Lean.

## How far a cell can leave the range

From `Excess.lean`, for the whole class. Below the limit `enough` says more. Between the limit and 1 a cell leaves the
range of its three old cells by at most (lam - (1 - P/8))^2/(2 nu). Minmod at nu = 9/10 attains this.

```lean
theorem excess {φ : α → α} {P : α} (h : LimiterClass φ P) {nu lam : α} (hnu : 0 < nu) (hl : lam ≤ 1)
    (u : ZMod N → α) (hu : ∀ j, nu * |u j| ≤ lam) (i : ZMod N) :
    min (u (i - 1)) (min (u i) (u (i + 1))) - (lam - (1 - P / 8)) ^ 2 / (2 * nu) ≤ burgersStep φ nu u i ∧
    burgersStep φ nu u i ≤ max (u (i - 1)) (max (u i) (u (i + 1))) + (lam - (1 - P / 8)) ^ 2 / (2 * nu)

theorem excess_fix {φ : α → α} {P : α} (h : LimiterClass φ P) {nu lam : α} (hnu : 0 < nu) (hl : lam ≤ 1)
    (u : ZMod N → α) (hu : ∀ j, nu * |u j| ≤ lam) (i : ZMod N) :
    min (u (i - 1)) (min (u i) (u (i + 1))) - (lam - (1 - P / 8)) ^ 2 / (2 * nu) ≤ burgersStepFix φ nu u i ∧
    burgersStepFix φ nu u i ≤ max (u (i - 1)) (max (u i) (u (i + 1))) + (lam - (1 - P / 8)) ^ 2 / (2 * nu)

def excessData : ZMod 6 → α := ![1, 1, 35 / 36, 5 / 36, 5 / 36, 5 / 36]

theorem excess_attained :
    (∀ j, (9 / 10 : α) * |excessData j| ≤ 9 / 10) ∧
    max (excessData (2 - 1) : α) (max (excessData 2) (excessData (2 + 1))) = 1 ∧
    burgersStep minmod (9 / 10 : α) excessData 2 = 1 + 1 / 2880 ∧
    burgersStepFix minmod (9 / 10 : α) excessData 2 = 1 + 1 / 2880 ∧
    ((9 / 10 : α) - (1 - 1 / 8)) ^ 2 / (2 * (9 / 10)) = 1 / 2880
```

## Axioms and proof

For every theorem above Lean prints `depends on axioms: [propext, Classical.choice, Quot.sound]`. There is no `sorry`,
no `native_decide` and no new axiom.

The proof follows the note, with these differences.

- The entropy fix adds the same amount to both coefficients of the incremental form. One proof with such an extra
  amount, which may be 0, covers the fix off and on.
- The note's list of cases becomes a split on the signs of the neighbouring speeds, then linear arithmetic.
- One lemma, `coeffs_cell`, gives both (R) and the excess bound.
- The failure on `sharpData` is proved once for any value of phi(r)/r at the one ratio that matters. Minmod, MC and both
  superbees then share one inequality, and van Leer has its own. The class theorem uses the same lemma, `sharp_fails`,
  with an e read off from a small enough r.

## The recorded run

`check.json`: eight modules, one Lean process at a time, 220.6 s in all, peak 2.10 GiB. That includes `Harten.lean` and
`BurgersOrder2.lean`, compiled from source and unchanged.

Each change below is made in `Enough.lean`, and the proof is kept. Lean rejects all three.

| change | errors in |
|---|---|
| 1 - P/9 for 1 - P/8 | `coeffs_same`, `extraStep_inRange` |
| phi r <= P r dropped | `slope_bounds` |
| nu \|s_j\| for nu \|u j\| in (R) | `extraStep_inRange`, `enough`, `enough_fix` |

A failing proof does not show that the changed statement is false. `Changed.lean` proves that for (R) with the fix off,
in all three cases. The cell shown is the third one, counted from 1:

| change | theorem | limiter | nu | data | that cell becomes |
|---|---|---|---|---|---|
| 1 - P/9 for 1 - P/8 | `changed_ninth` | minmod | 8/9 | [1, 1, 71/72, 1/8, 1/8, 1/8] | 1 + 101/944784 |
| phi r <= P r dropped | `changed_slope` | 2 for r > 0, with P = 1 | 7/8 | [1, 1, 6/7, 1/7, 1/7, 1/7] | 1 + 267/1792 |
| nu \|s_j\| for nu \|u j\| in (R) | `changed_speed` | minmod | 7/4 | [-1, 2, -1, 0] | 5/2 |

## Not covered

- Floating-point arithmetic.
- The infinite line, or other boundary conditions.
- Other equations, other PyClaw limiters and the Fortran kernel.
- The exact limit when phi(r)/r stays away from P near 0, as for van Albada's limiter.
- Whether van Leer attains the excess bound.
- A bound on the rise of the total variation above the limit.
- Convergence to the entropy solution.

## How to run it

You need `uv`, Lean through `elan`, and GNU time at `/usr/bin/time`. From the top of the repository:

```
cd lean && lake exe cache get && cd ..     # the prebuilt Mathlib, several GB; a full `lake build` is not needed
uv run python research/milestone-order2/exact-limit-lean/check.py
```

With a built Mathlib of the same version elsewhere, skip the first line and add `--packages DIR`, where DIR is its
`.lake/packages`. The run takes about 4 to 11 minutes, depending on the machine's load. With `--write` it is recorded in `check.json`.
`tests/test_order2_exact_limit_lean.py` compares the record with the files, without Lean, and runs the Python side of
the comparison again. CI does not run Lean on this proof.
