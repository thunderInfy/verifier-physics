# The exact limit of one order-2 PyClaw step for Burgers' equation, in Lean

**For one step of PyClaw's classic order-2 Python kernel for Burgers' equation, transcribed line by line from the
vendored source, with the minmod, van Leer, MC or Python "superbee" limiter, the entropy fix off or on, periodic cells
and exact arithmetic, each of the following two properties holds for all data with nu |u_j| <= lam exactly when
lam <= 1 - P/8, where nu = dt/dx, P = 1 for minmod (limit 7/8) and P = 2 for the other three (limit 3/4).**

- (R) Every new cell lies between the smallest and the largest of its three old cells.
- (T) The total variation does not rise.

The same limit 1 - P/8 is proved for our step with any limiter of a class ("The limit is exact for a class of limiters").
For limiters of the class whose phi(r)/r is not largest near r = 0, one inequality gives the exact limit, the same for (R)
and (T) ("The exact limit for the whole class"). For van Albada's formula, set to 0 for r <= 0, the limit is 7/8. The
inequality can be solved for lam, which gives the limit as a formula in phi. If phi(1) = 1, no limit is above 47/48, for (R)
or for (T), and min(r^2, 1) reaches 47/48 for both ("The limit as a formula in phi"). Without the cut and with the entropy
fix off there is no safe lam at all ("Limiters that are not cut at r <= 0").

The hand proof, its sources and the prior art are in [EXACT_LIMIT.md](../EXACT_LIMIT.md). Lean 4.30.0-rc1, 2026-12-27.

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

If phi(r)/r is not largest near 0, the two halves leave a gap. The next section closes it.

## The exact limit for the whole class

From `ClassLimitFull.lean`. Here nothing is assumed about phi(r)/r near 0. The limit is given by one inequality, asked for
every jump ratio r > 0 and every Courant number c of an interface with 0 < c < lam:

```lean
def StepCondition (φ : α → α) (lam : α) : Prop :=
  ∀ r c, 0 < r → 0 < c → c < lam → φ r / r * (c * (1 - c) / 2) ≤ 1 - lam + r / (1 + 2 * r) * (lam - c)

theorem StepCondition.mono {φ : α → α} {lam lam' : α} (hs : StepCondition φ lam) (hl : lam' ≤ lam) :
    StepCondition φ lam'
```

The left side is the most the correction can add. The right side is what the first-order part leaves free: 1 - lam, and a
second term because a finite ratio r needs a finite jump, which lowers the first-order part. The condition is exact
at every lam, for (R) and for (T). The last statement puts the two together: for each limiter in the class and each lam, the
range is kept on all data exactly when the total variation is. The two about (T) are in `ClassLimitTV.lean`:

```lean
theorem full_range_iff {φ : α → α} {P : α} (h : LimiterClass φ P) (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep φ efix nu u)) ↔ StepCondition φ lam

theorem full_tv_iff_all {φ : α → α} {P : α} (h : LimiterClass φ P) (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep φ efix nu u) ≤ TV u) ↔ StepCondition φ lam

theorem full_range_iff_tv {φ : α → α} {P : α} (h : LimiterClass φ P) (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep φ efix nu u)) ↔
    ∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep φ efix nu u) ≤ TV u
```

Two earlier theorems about (T), in `ClassLimitFull.lean`, are special cases. One needs lam <= 7/8, the other a phi(r)/r that
comes arbitrarily close to some Q >= 1 near 0. The bound 7/8 came from that proof, which bounded the correction of the
interface ahead without `StepCondition`, and not from the scheme. The comments in `ClassLimitFull.lean` and
`LimitFormula.lean` that call the total variation above 7/8 open are out of date. The [limit tool](../limit-tool/README.md)
still reports only "kept up to 7/8" when the limit is larger: true, but weaker than `full_tv_iff_all`.

```lean
theorem full_tv_iff {φ : α → α} {P : α} (h : LimiterClass φ P) (efix : Bool) {lam : α} (hl : lam ≤ 7 / 8) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep φ efix nu u) ≤ TV u) ↔ StepCondition φ lam

theorem full_tv_iff_of_slope {φ : α → α} {P Q : α} (h : LimiterClass φ P) (hQ : SlopeNearZero φ Q) (hQ1 : 1 ≤ Q)
    (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep φ efix nu u) ≤ TV u) ↔ StepCondition φ lam
```

If the condition fails, the same six cells break both properties, with the fix off and on, at every lam. The proof uses
`failData` with nu = 1, where r and c are values at which the inequality fails:

```lean
theorem full_fails {φ : α → α} {P : α} (h : LimiterClass φ P) {lam : α} (hs : ¬ StepCondition φ lam) :
    ∃ (nu : α) (u : ZMod 6 → α), 0 < nu ∧ (∀ j, nu * |u j| ≤ lam) ∧ ∀ efix,
      ¬ InRange u (classStep φ efix nu u) ∧ ¬ TV (classStep φ efix nu u) ≤ TV u

def failData (lam r c : α) : ZMod 6 → α :=
  ![lam, lam, lam - 2 * r * ((lam - c) / (1 + 2 * r)), lam - 2 * (1 + r) * ((lam - c) / (1 + 2 * r)),
    lam - 2 * (1 + r) * ((lam - c) / (1 + 2 * r)), lam - 2 * (1 + r) * ((lam - c) / (1 + 2 * r))]
```

If phi(r)/r comes arbitrarily close to P near 0, the condition is lam <= 1 - P/8, as in the section before:

```lean
theorem stepCondition_iff {φ : α → α} {P : α} (h : LimiterClass φ P) (hP : SlopeNearZero φ P) (lam : α) :
    StepCondition φ lam ↔ lam ≤ 1 - P / 8
```

**Van Albada's formula, set to 0 for r <= 0, has the exact limit 7/8**, for (R) and (T), with the fix off and on:

```lean
def vanAlbada (r : α) : α := if r ≤ 0 then 0 else (r ^ 2 + r) / (1 + r ^ 2)

theorem vanAlbada_inClass : LimiterClass (vanAlbada : α → α) 2

theorem vanAlbada_slopeNearZero : SlopeNearZero (vanAlbada : α → α) 1

theorem vanAlbada_range_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep vanAlbada efix nu u)) ↔ lam ≤ 7 / 8

theorem vanAlbada_tv_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep vanAlbada efix nu u) ≤ TV u) ↔ lam ≤ 7 / 8
```

As usually printed, (r^2 + r)/(1 + r^2) is positive for r < -1, and then it is outside the class. Entry 7 of the limiter table
in PyClaw 5.15.0 evaluates the printed formula at every r. So these theorems are about our formula, and not about that entry.
For that entry see "Limiters that are not cut at r <= 0".

At lam = 0.876, just above 7/8, both properties fail on explicit data. The third cell leaves the range by about 5.6e-7:

```lean
theorem vanAlbada_876 (u : ZMod 6 → α)
    (hu : u = ![219 / 250, 219 / 250, 877 / 1002, 125 / 1002, 125 / 1002, 125 / 1002]) :
    (∀ j, 1 * |u j| ≤ 219 / 250) ∧ ∀ efix,
      ¬ InRange u (classStep vanAlbada efix 1 u) ∧ ¬ TV (classStep vanAlbada efix 1 u) ≤ TV u
```

A made-up limiter, `steep`, shows that the limit need not be either of the two earlier bounds. Its phi(r)/r reaches 2 at
r = 1/8 and tends to 1 at 0, so those bounds are 3/4 and 7/8. The exact limit is 31/40:

```lean
def steep (r : α) : α := if r ≤ 0 then 0 else min (min (r + 8 * r ^ 2) (2 * r)) 2

theorem steep_inClass : LimiterClass (steep : α → α) 2

theorem steep_slopeNearZero : SlopeNearZero (steep : α → α) 1

theorem steep_range_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep steep efix nu u)) ↔ lam ≤ 31 / 40

theorem steep_tv_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep steep efix nu u) ≤ TV u) ↔ lam ≤ 31 / 40
```

Minmod and van Leer come out again, this time from `full_range_iff` and `full_tv_iff_of_slope`:

```lean
theorem minmod_full_range_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep PhysVerify.BurgersOrder2.minmod efix nu u)) ↔ lam ≤ 7 / 8

theorem minmod_full_tv_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep PhysVerify.BurgersOrder2.minmod efix nu u) ≤ TV u) ↔ lam ≤ 7 / 8

theorem vanLeer_full_range_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep vanLeer efix nu u)) ↔ lam ≤ 3 / 4

theorem vanLeer_full_tv_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep vanLeer efix nu u) ≤ TV u) ↔ lam ≤ 3 / 4
```

## The limit as a formula in phi

From `LimitFormula.lean`. `StepCondition` asks for an inequality at every r and c. For each r the worst c can be computed,
and a condition on phi alone remains. It is for every limiter in the class and every `lam`:

```lean
theorem stepCondition_iff_formula {φ : α → α} {P : α} (h : LimiterClass φ P) (lam : α) :
    StepCondition φ lam ↔ lam ≤ 1 ∧ ∀ r, 0 < r → 2 * (r / (1 + 2 * r)) < φ r / r →
      lam ≤ 1 - (φ r / r - 2 * (r / (1 + 2 * r))) ^ 2 / (8 * (φ r / r) * (1 - r / (1 + 2 * r)))
```

**If phi(1) = 1, the limit is at most 47/48.** That is the formula at r = 1. Above 47/48 both properties fail on some six
cells, with the fix off and on:

```lean
theorem StepCondition.le_of_one {φ : α → α} {P lam : α} (h : LimiterClass φ P) (h1 : φ 1 = 1)
    (hs : StepCondition φ lam) : lam ≤ 47 / 48

theorem one_fails {φ : α → α} {P lam : α} (h : LimiterClass φ P) (h1 : φ 1 = 1) (hl : 47 / 48 < lam) :
    ∃ (nu : α) (u : ZMod 6 → α), 0 < nu ∧ (∀ j, nu * |u j| ≤ lam) ∧ ∀ efix,
      ¬ InRange u (classStep φ efix nu u) ∧ ¬ TV (classStep φ efix nu u) ≤ TV u
```

**min(r^2, 1), set to 0 for r <= 0, reaches 47/48, for (R) and for (T).** `quad_tv_iff` is in `ClassLimitTV.lean`; `quad_tv` is
the earlier, weaker statement.

```lean
def quad (r : α) : α := if r ≤ 0 then 0 else min (r ^ 2) 1

theorem quad_inClass : LimiterClass (quad : α → α) 1

theorem quad_condition_iff (lam : α) : StepCondition quad lam ↔ lam ≤ 47 / 48

theorem quad_range_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep quad efix nu u)) ↔ lam ≤ 47 / 48

theorem quad_tv_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep quad efix nu u) ≤ TV u) ↔ lam ≤ 47 / 48

theorem quad_tv (efix : Bool) {lam : α} (hl : lam ≤ 7 / 8) :
    ∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep quad efix nu u) ≤ TV u
```

In our measurements this limiter was less accurate than minmod (TESTED, see [EXACT_LIMIT.md](../EXACT_LIMIT.md)). PyClaw has no
such limiter; `limit_formula.py` runs the vendored step with it as an extra table entry.

**If phi(r) >= r for all small enough r > 0, where r is the ratio of jumps as in this step, the limit is at most 7/8.** And
a larger limiter cannot have a larger limit:

```lean
theorem StepCondition.le_of_ge_near_zero {φ : α → α} {P lam δ : α} (h : LimiterClass φ P) (hδ : 0 < δ)
    (hS : ∀ r, 0 < r → r ≤ δ → r ≤ φ r) (hs : StepCondition φ lam) : lam ≤ 7 / 8

theorem StepCondition.anti {φ ψ : α → α} {P lam : α} (h : LimiterClass ψ P) (hle : ∀ r, 0 < r → φ r ≤ ψ r)
    (hs : StepCondition ψ lam) : StepCondition φ lam
```

The line phi = r is familiar from Sweby's diagram, but his r is a different ratio, so this is not a statement about his scheme
(see "Why Sweby's condition is not ours" in the note).

As a check of the formula, the four limits known from the sections above are derived from it again:

```lean
theorem minmod_formula (lam : α) : StepCondition PhysVerify.BurgersOrder2.minmod lam ↔ lam ≤ 7 / 8

theorem vanLeer_formula (lam : α) : StepCondition vanLeer lam ↔ lam ≤ 3 / 4

theorem vanAlbada_formula (lam : α) : StepCondition vanAlbada lam ↔ lam ≤ 7 / 8

theorem steep_formula (lam : α) : StepCondition steep lam ↔ lam ≤ 31 / 40
```

All of this is for one step of this scheme on Burgers' equation, with periodic cells and exact arithmetic.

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

## Limiters that are not cut at r <= 0

From `Uncut.lean`, with the entropy fix off. Let phi be any function with phi(r0) > 0 at one r0 < -1. It need not be in the
class, and nothing is assumed about its other values. Then five cells break both properties at every Courant number in (0, 1]:

```lean
def uncutData (m r0 : α) : ZMod 5 → α := ![-m, -m, m, m + 2 * m / r0, m + 2 * m / r0]

theorem uncut_cells (φ : α → α) {ν m r0 : α} (hm : 0 < m) (hr : r0 < -1) :
    classStep φ false ν (uncutData m r0) 1 = -m ∧
    classStep φ false ν (uncutData m r0) 2 =
      m + ν * (m + m / r0) * (1 - ν * (m + m / r0)) * (m / -r0) * φ r0

theorem uncut_fails {φ : α → α} {r0 nu lam : α} (hr : r0 < -1) (hφ : 0 < φ r0) (hnu : 0 < nu) (h0 : 0 < lam)
    (h1 : lam ≤ 1) :
    (∀ j, nu * |uncutData (lam / nu) r0 j| ≤ lam) ∧
    ¬ InRange (uncutData (lam / nu) r0) (classStep φ false nu (uncutData (lam / nu) r0)) ∧
    ¬ TV (classStep φ false nu (uncutData (lam / nu) r0)) ≤ TV (uncutData (lam / nu) r0)
```

So no lam > 0 is safe, for the range or for the total variation:

```lean
theorem uncut_no_range_limit {φ : α → α} {r0 lam : α} (hr : r0 < -1) (hφ : 0 < φ r0) (h0 : 0 < lam) :
    ¬ ∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep φ false nu u)

theorem uncut_no_tv_limit {φ : α → α} {r0 lam : α} (hr : r0 < -1) (hφ : 0 < φ r0) (h0 : 0 < lam) :
    ¬ ∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep φ false nu u) ≤ TV u
```

If phi(-2) > 0, three cells are enough, and one step only makes the extremes larger:

```lean
def threeCells (m : α) : ZMod 3 → α := ![-m, m, 0]

theorem uncut_three (φ : α → α) (ν : α) {m e : α} (hm : 0 < m) (he : e = ν * m ^ 2 * (2 - ν * m) * φ (-2) / 8) :
    classStep φ false ν (threeCells m) = threeCells (m + e)

theorem uncut_three_fails {φ : α → α} (hφ : 0 < φ (-2)) {ν m e : α} (hν : 0 < ν) (hm : 0 < m) (h2 : ν * m < 2)
    (he : e = ν * m ^ 2 * (2 - ν * m) * φ (-2) / 8) :
    ¬ InRange (threeCells m) (classStep φ false ν (threeCells m)) ∧
    0 < e ∧ TV (classStep φ false ν (threeCells m)) = TV (threeCells m) + 4 * e
```

Entries 7 and 8 of the limiter table in PyClaw 5.15.0 have such formulas, with phi(-2) = 2/5 and phi(-2) = 1:

```lean
def entry7 (r : α) : α := (r ^ 2 + r) / (1 + r ^ 2)

def entry8 (r : α) : α := 1 / 2 * (1 + r) * (1 - |1 - r| ^ 3 / (1 + |r| ^ 3))

theorem entry7_three (ν : α) {m e : α} (hm : 0 < m) (he : e = ν * m ^ 2 * (2 - ν * m) / 20) :
    classStep entry7 false ν (threeCells m) = threeCells (m + e)

theorem entry8_three (ν : α) {m e : α} (hm : 0 < m) (he : e = ν * m ^ 2 * (2 - ν * m) / 8) :
    classStep entry8 false ν (threeCells m) = threeCells (m + e)

theorem entry7_no_limit {lam : α} (h0 : 0 < lam) :
    (¬ ∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep entry7 false nu u)) ∧
    ¬ ∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep entry7 false nu u) ≤ TV u

theorem entry8_no_limit {lam : α} (h0 : 0 < lam) :
    (¬ ∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep entry8 false nu u)) ∧
    ¬ ∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep entry8 false nu u) ≤ TV u
```

These theorems are about our step with these formulas. `uncut_limiters.py` compares that step with the vendored code for both
entries, in fractions. With the fix on, the statement of `uncut_fails` is false (`changed_fix` below), and we have no limit
for these entries in Lean. The note says what is known and what PyClaw's own examples use.

## Any flux

`AnyFlux.lean` is about `u_t + f(u)_x = 0` with any function f, for our step with a limiter of the class and the entropy fix
off. The note is [ANY_FLUX.md](../ANY_FLUX.md), with the proof in short and a table of limits. The step and the conditions:

```lean
def fluxSpeed (f : α → α) (u : ZMod N → α) (j : ZMod N) : α := (f (u (j + 1)) - f (u j)) / (u (j + 1) - u j)

def fluxRatio (f : α → α) (u : ZMod N → α) (j : ZMod N) : α :=
  if 0 < fluxSpeed f u j then (u j - u (j - 1)) / (u (j + 1) - u j)
  else (u (j + 1 + 1) - u (j + 1)) / (u (j + 1) - u j)

def fluxK (f : α → α) (nu : α) (u : ZMod N → α) (j : ZMod N) : α := bk (nu * |fluxSpeed f u j|)

def fluxCorr (φ f : α → α) (nu : α) (u : ZMod N → α) (j : ZMod N) : α :=
  fluxK f nu u j * (φ (fluxRatio f u j) * (u (j + 1) - u j))

def fluxStep (φ f : α → α) (nu : α) (u : ZMod N → α) (i : ZMod N) : α :=
  u i - nu * (max (fluxSpeed f u (i - 1)) 0 * (u i - u (i - 1)) + min (fluxSpeed f u i) 0 * (u (i + 1) - u i))
    - (fluxCorr φ f nu u i - fluxCorr φ f nu u (i - 1))

def FluxBound (f : α → α) (nu C : α) : Prop := ∀ x y, nu * |f x - f y| ≤ C * |x - y|

def RangeCond (φ : α → α) (C : α) : Prop := ∀ ρ, 0 < ρ → C + φ ρ / ρ / 8 ≤ 1

def TVCond (φ : α → α) (C : α) : Prop :=
  RangeCond φ C ∧ ∀ r, 0 < r → ∀ ρ, 0 < ρ → C + φ (1 / r) / (1 / r) / 8 + φ ρ / ρ / 8 - 2 * bk C * φ r ≤ 1

def ConvexTVCond (φ : α → α) (C : α) : Prop :=
  RangeCond φ C ∧ ∀ r, 0 < r → ∀ ρ, 0 < ρ → C + φ (1 / r) / (1 / r) / 8 + bk C * (φ ρ / ρ - 2 * φ r) ≤ 1
```

With f(x) = x^2/2 this is the Burgers step of the other modules:

```lean
theorem fluxStep_burgers (φ : α → α) (nu : α) (u : ZMod N → α) :
    fluxStep φ (fun x => x ^ 2 / 2) nu u = burgersStep φ nu u
```

The two exact limits, over all fluxes with the bound C:

```lean
theorem anyflux_range_iff {φ : α → α} {P C : α} (h : LimiterClass φ P) (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → FluxBound f nu C →
      InRange u (fluxStep φ f nu u)) ↔ RangeCond φ C

theorem anyflux_tv_iff {φ : α → α} {P C : α} (h : LimiterClass φ P) (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → FluxBound f nu C →
      TV (fluxStep φ f nu u) ≤ TV u) ↔ TVCond φ C
```

For the named limiters. Minmod has two different limits, and between them the range is kept and the total variation is not:

```lean
theorem anyflux_minmod_tv_iff {C : α} (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → FluxBound f nu C →
      TV (fluxStep minmod f nu u) ≤ TV u) ↔ C ^ 2 ≤ 3 / 4

theorem anyflux_minmod_gap {C : α} (hC : 0 ≤ C) (h0 : 3 / 4 < C ^ 2) (h1 : C ≤ 7 / 8) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → FluxBound f nu C →
      InRange u (fluxStep minmod f nu u)) ∧
    ¬ ∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → FluxBound f nu C →
      TV (fluxStep minmod f nu u) ≤ TV u

theorem anyflux_mc_tv_iff {C : α} (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → FluxBound f nu C →
      TV (fluxStep mc f nu u) ≤ TV u) ↔ C ≤ 3 / 4

theorem anyflux_vanLeer_tv_iff {C : α} (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → FluxBound f nu C →
      TV (fluxStep vanLeer f nu u) ≤ TV u) ↔ C ≤ 3 / 4

theorem anyflux_superbee_tv_iff {C : α} (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → FluxBound f nu C →
      TV (fluxStep superbee f nu u) ≤ TV u) ↔ C ≤ 3 / 4

theorem anyflux_koren_tv_iff {C : α} (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → FluxBound f nu C →
      TV (fluxStep koren f nu u) ≤ TV u) ↔ C ≤ 3 / 4

theorem anyflux_superbeePy_tv_iff {C : α} (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → FluxBound f nu C →
      TV (fluxStep pyclawPySuperbee f nu u) ≤ TV u) ↔ C ^ 2 ≤ 1 / 2
```

If only convex fluxes are allowed, the limit for (R) stays the same and the limit for (T) can be larger. For a symmetric
limiter the two are then equal. For the class as a whole they are not:

```lean
theorem convex_range_iff {φ : α → α} {P C : α} (h : LimiterClass φ P) (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → ConvexOn α Set.univ f → FluxBound f nu C →
      InRange u (fluxStep φ f nu u)) ↔ RangeCond φ C

theorem convex_tv_iff {φ : α → α} {P C : α} (h : LimiterClass φ P) (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → ConvexOn α Set.univ f → FluxBound f nu C →
      TV (fluxStep φ f nu u) ≤ TV u) ↔ ConvexTVCond φ C

theorem RangeCond.convexTVCond {φ : α → α} {P C : α} (h : LimiterClass φ P) (hsym : ∀ r, 0 < r → φ r / r = φ (1 / r))
    (hC : 0 ≤ C) (hR : RangeCond φ C) : ConvexTVCond φ C

theorem convex_symmetric_tv_iff {φ : α → α} {P C : α} (h : LimiterClass φ P)
    (hsym : ∀ r, 0 < r → φ r / r = φ (1 / r)) (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → ConvexOn α Set.univ f → FluxBound f nu C →
      TV (fluxStep φ f nu u) ≤ TV u) ↔ RangeCond φ C

theorem symmetric_limiters {r : α} (hr : 0 < r) :
    minmod r / r = minmod (1 / r) ∧ mc r / r = mc (1 / r) ∧ vanLeer r / r = vanLeer (1 / r) ∧
      superbee r / r = superbee (1 / r)

theorem convex_minmod_tv_iff {C : α} (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → ConvexOn α Set.univ f → FluxBound f nu C →
      TV (fluxStep minmod f nu u) ≤ TV u) ↔ C ≤ 7 / 8

def cutLimiter (r : α) : α := if 0 < r ∧ r ≤ 1 then r else 0

theorem convex_limits_differ : LimiterClass (cutLimiter (α := α)) 1 ∧
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → FluxBound f nu (7 / 8) →
      InRange u (fluxStep cutLimiter f nu u)) ∧
    ¬ ∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → ConvexOn α Set.univ f →
      FluxBound f nu (7 / 8) → TV (fluxStep cutLimiter f nu u) ≤ TV u
```

The step reads f only at the cell values, so the bound is needed only there. With `DataBound` in place of `FluxBound` the
conditions stay the same:

```lean
def DataBound (f : α → α) (nu C : α) (u : ZMod N → α) : Prop := ∀ i j, nu * |f (u i) - f (u j)| ≤ C * |u i - u j|

theorem FluxBound.dataBound {f : α → α} {nu C : α} (hf : FluxBound f nu C) (u : ZMod N → α) : DataBound f nu C u

theorem data_range_iff {φ : α → α} {P C : α} (h : LimiterClass φ P) (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → DataBound f nu C u →
      InRange u (fluxStep φ f nu u)) ↔ RangeCond φ C

theorem data_tv_iff {φ : α → α} {P C : α} (h : LimiterClass φ P) (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → DataBound f nu C u →
      TV (fluxStep φ f nu u) ≤ TV u) ↔ TVCond φ C

theorem data_convex_range_iff {φ : α → α} {P C : α} (h : LimiterClass φ P) (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → ConvexOn α Set.univ f → DataBound f nu C u →
      InRange u (fluxStep φ f nu u)) ↔ RangeCond φ C

theorem data_convex_tv_iff {φ : α → α} {P C : α} (h : LimiterClass φ P) (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → ConvexOn α Set.univ f → DataBound f nu C u →
      TV (fluxStep φ f nu u) ≤ TV u) ↔ ConvexTVCond φ C
```

x^2/2 does not satisfy `FluxBound` on the whole line. It is convex, and a bound on nu |u_j| gives `DataBound`. So Burgers is a
case of the general theorems:

```lean
theorem burgers_dataBound {nu C : α} (hnu : 0 ≤ nu) {u : ZMod N → α} (hu : ∀ j, nu * |u j| ≤ C) :
    DataBound (fun x => x ^ 2 / 2) nu C u

theorem burgers_convex : ConvexOn α Set.univ (fun x : α => x ^ 2 / 2)

theorem burgers_range {φ : α → α} {P C nu : α} (h : LimiterClass φ P) (hR : RangeCond φ C) (hnu : 0 < nu)
    {u : ZMod N → α} (hu : ∀ j, nu * |u j| ≤ C) : InRange u (burgersStep φ nu u)

theorem burgers_tv [NeZero N] {φ : α → α} {P C nu : α} (h : LimiterClass φ P) (hT : ConvexTVCond φ C) (hnu : 0 < nu)
    {u : ZMod N → α} (hu : ∀ j, nu * |u j| ≤ C) : TV (burgersStep φ nu u) ≤ TV u

theorem burgers_minmod [NeZero N] {C nu : α} (hC : C ≤ 7 / 8) (hnu : 0 < nu) {u : ZMod N → α}
    (hu : ∀ j, nu * |u j| ≤ C) :
    InRange u (burgersStep minmod nu u) ∧ TV (burgersStep minmod nu u) ≤ TV u
```

These Burgers statements say only that the condition is enough. `full_range_iff` and `full_tv_iff_all` above give the exact
limits for Burgers, with the entropy fix off or on, and `minmod_full_range_iff` and `minmod_full_tv_iff` already have 7/8 for
minmod.

`any_flux.py` checks these limits, and those of three more limiters, with a step of its own in fractions.

## Axioms and proof

For every theorem above Lean prints `depends on axioms: [propext, Classical.choice, Quot.sound]`, except that
`FluxBound.dataBound` does not need `Classical.choice`. There is no `sorry`, no `native_decide` and no new axiom.

The proof follows the note, with these differences.

- The entropy fix adds the same amount to both coefficients of the incremental form. One proof with such an extra
  amount, which may be 0, covers the fix off and on.
- The note's list of cases becomes a split on the signs of the neighbouring speeds, then linear arithmetic.
- One lemma, `coeffs_cell`, gives both (R) and the excess bound.
- The failure on `sharpData` is proved once for any value of phi(r)/r at the one ratio that matters. Minmod, MC and both
  superbees then share one inequality, and van Leer has its own. The class theorem uses the same lemma, `sharp_fails`,
  with an e read off from a small enough r.
- For the whole class, one lemma, `two_speeds`, covers rising and falling data together. The van Albada inequality is split
  at r = 2.
- For (T) at every lam, the lemma for the interface ahead, `two_speeds_room`, does not treat c = lam as a case without a
  jump. It bounds the term with p <= 2, and lam + lam (1 - lam) <= 1 is enough.
- For the formula, `lam <= 0` is not a separate case. If the worst c is not below `lam`, one inequality,
  p - 2q <= 4(1 - q), shows that the formula holds.

## The recorded run

`check.json`: thirteen modules, one Lean process at a time, 214.4 s in all, peak 2.53 GiB. That includes `Harten.lean` and
`BurgersOrder2.lean`, compiled from source and unchanged.

Each change below is made in the Lean source, and the proof is kept. The first three are in `Enough.lean`, the next one in
`ClassLimitFull.lean`, the next two in `LimitFormula.lean`, the next two in `ClassLimitTV.lean`, the next one in
`Uncut.lean`, the last three in `AnyFlux.lean`. Lean rejects all twelve.

| change | errors in |
|---|---|
| 1 - P/9 for 1 - P/8 | `coeffs_same`, `extraStep_inRange` |
| phi r <= P r dropped | `slope_bounds` |
| nu \|s_j\| for nu \|u j\| in (R) | `extraStep_inRange`, `enough`, `enough_fix` |
| first-order term of StepCondition doubled | `StepCondition.mono`, `StepCondition.le_one`, `StepCondition.le_of_slope`, `two_speeds`, `full_fails`, `vanAlbada_stepCondition`, `steep_stepCondition`, `steep_condition_iff` |
| 23/24 for 47/48 | `StepCondition.le_of_one`, `one_fails`, `quad_condition_iff` |
| 16 for 8 in the formula | `stepCondition_iff_formula`, `StepCondition.le_of_one`, `quad_condition_iff`, `formula_enough`, `formula_not_above`, `steep_formula` |
| lam - y0 for (lam - y0)/2 | `two_speeds_room`, `right_pair_room`, `left_pair_room` |
| 48/49 for 47/48 in (T), quad | `quad_tv_iff` |
| entropy fix on, uncut limiter | `uncut_fails`, `uncut_no_range_limit`, `uncut_no_tv_limit` |
| 19/25 for 3/4, minmod, any flux | `minmod_tvCond`, `anyflux_minmod_gap` |
| 1/9 for 1/8 in RangeCond | `anyflux_range`, `splitSum_le`, `not_rangeCond`, `anyflux_minmod_gap`, `RangeCond.le_of_slope`, `RangeCond.convexTVCond`, `convex_minmod_tv_iff` |
| second part of TVCond repeats the first | `anyflux_tv`, `anyflux_tv_iff`, `minmod_tvCond`, `tvCond_iff_three_quarters`, `anyflux_superbeePy_tv_iff` |

A failing proof does not show that the changed statement is false. `Changed.lean` proves that it is false in
all twelve cases. Four are refuted for (R) with the fix off, on the data below. The cell shown is the third one, counted from
1:

| change | theorem | limiter | nu | data | that cell becomes |
|---|---|---|---|---|---|
| 1 - P/9 for 1 - P/8 | `changed_ninth` | minmod | 8/9 | [1, 1, 71/72, 1/8, 1/8, 1/8] | 1 + 101/944784 |
| phi r <= P r dropped | `changed_slope` | 2 for r > 0, with P = 1 | 7/8 | [1, 1, 6/7, 1/7, 1/7, 1/7] | 1 + 267/1792 |
| nu \|s_j\| for nu \|u j\| in (R) | `changed_speed` | minmod | 7/4 | [-1, 2, -1, 0] | 5/2 |
| first-order term of StepCondition doubled | `changed_step` | 2 at r = 1, 0 elsewhere | 1 | [9/10, 9/10, 67/90, 53/90, 53/90, 53/90] | 9/10 + 14/2025 |

Two are statements about `StepCondition`, and min(r^2, 1) refutes both:

- 23/24 for 47/48 (`changed_bound`): the condition holds at lam = 47/48, which is above 23/24.
- 16 for 8 in the formula (`changed_formula`): at lam = 95/96 the changed formula holds and the condition does not.

Two are changes in `ClassLimitTV.lean`:

- lam - y0 for (lam - y0)/2 (`changed_room`): this is the lemma for the interface ahead, with more room than there is. Take
  minmod, lam = 7/8, the scaled cells -7/8, 7/8, 7/8 and R = 0. The first-order part is 0 and so is the correction, and the
  changed lemma says 0 <= 1 - 7/4.
- 48/49 for 47/48 in (T), quad (`changed_quad_tv`): at lam = 48/49 the changed statement says that the total variation never
  rises. By `quad_tv_iff` it can.

The change in `Uncut.lean` is refuted with the fix on (`changed_fix`): with phi = 1 at r = -2 and 0 elsewhere, nu = 1 and lam = 1/2, the
five cells [-1/2, -1/2, 1/2, 0, 0] become [-1/2, -3/8, 27/64, 5/64, -1/8], and no cell leaves its range.

The three changes in `AnyFlux.lean` are refuted with minmod and one number C each:

- 19/25 for 3/4 (`changed_minmod_flux`): at C = 87/100, C^2 = 0.7569 is below 19/25 and above 3/4. The changed statement
  says that the total variation never rises there. By `anyflux_minmod_tv_iff` it can.
- 1/9 for 1/8 in the range condition (`changed_flux_range`): at C = 8/9 the changed condition holds, and at rho = 1 the right
  one says 8/9 + 1/8 <= 1.
- The range condition alone for the total variation (`changed_flux_tv`): at C = 7/8 it holds, and C^2 = 49/64 is above 3/4.

## Not covered

- Floating-point arithmetic.
- The infinite line, or other boundary conditions.
- Systems, one fixed flux other than Burgers', other PyClaw limiters and the Fortran kernel.
- Any flux with the entropy fix on.
- Limiters that are not cut at r <= 0, with the entropy fix on.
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
`.lake/packages`. The run takes about 4 to 14 minutes, depending on the machine's load. With `--write` it is recorded in `check.json`.
`tests/test_order2_exact_limit_lean.py` compares the record with the files, without Lean, and runs the Python side of
the comparison again. CI does not run Lean on this proof.
