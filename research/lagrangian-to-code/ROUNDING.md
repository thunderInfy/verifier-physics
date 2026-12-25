# Rounding: energy drift of the midpoint oscillator in binary64

The program is `benchmark/kernels/oscillator-implicit-midpoint.json`. In real arithmetic it keeps
`H = (p² + w²q²)/2` exactly. This note is about the same program with every operation rounded.

## What is proved

Lean: `midpoint_energy_drift`, `midpoint_energy_drift_million`, `driftBound_million` and
`midpoint_run_exists` in `lean/PhysVerify/MidpointRounding.lean`. The definitions are in
`Rounded.lean`, the program is in `MidpointProgram.lean`.

Assume:

- `h` and `w` are binary64 numbers, `h` in `[2^-10, 1]`, `w` in `[1/4, 4]`;
- the starting energy `H₀` is in `[2^-20, 2^20]`;
- each next state comes from running the program once on the last one, where every `+ - * /` returns
  a nearest binary64 number (any rule for ties, subnormal numbers included).

Then:

1. For every `N ≤ 2^45`, `|H(z_N) - H₀| ≤ eps(N) H₀` with **`eps(N) = N · 2^-47`**, `H` being
   evaluated exactly on the computed states. `eps(10^6)` is about `7.11e-9`, below `1e-8`.
2. In all `N` steps no operation overflows and no divisor is zero. This is a conclusion. A run is
   defined in a number format without an upper limit, and it returns the list of conditions that make
   it a binary64 run.
3. From every start there is such a run, of any length, so the statement is not empty.

This covers the full range of `h` and `w`, not one fixed pair. The starting `q` and `p` need not be
binary64 numbers; the proof does not use it.

Also proved, not assumed: a nearest number exists, rounding a binary64 number returns it, and the
error of one rounding is at most `2^-53 |x| + 2^-1075`.

No lemma is left unfinished.

## How the bound arises

Write `u = 2^-53`, `R = √(2H)`, `T = R/w`. One step gives `q` with an error of at most `11.25 u T`
and `p` with at most `12.75 u R`, compared with the exact step, which is a rotation of `(wq, p)`. So
`H` changes by at most `49 u H` per step. The drift allowed before step `N` is at most `H₀/4`, which
turns `49` into at most `61.25`; the theorem uses `64 = 2^6`.

`4 - h²w²` cancels near `hw = 2`, so its relative error is not bounded. Its absolute error is, and
that is enough.

The hand estimate we started from was smaller, about `26 u H` per step. We did not prove it. The proof
adds the errors of `q` and `p` separately, which loses about a factor of two.

## Measured drift (tests, not proof)

C from `kernel_c.emit`, compiled with `cc -O2 -std=c99 -ffp-contract=off`, 10^6 steps, energy evaluated with exact
fractions at every 5000th step:

| h | w | q₀, p₀ | largest drift / H₀ | share of eps(10^6) |
|---|---|---|---|---|
| 0.5243195694118027 | 3.890329528554307 | 1, 0 | 4.34e-10 | 6.1% |
| 0.1 | 1 | 1, 0 | 2.13e-10 | 3.0% |
| 0.13520959153026021 | 3.4278765135146223 | 1, 0.5 | 1.69e-10 | 2.4% |
| 0.4959278262647027 | 1.935591492957768 | 1, 0.5 | 3.6e-12 | 0.05% |
| 1 | 4 | 1, 0 | 1.5e-13 | 0.002% |

These are five of the ten pairs tried; the first row had the largest drift. It is `3.9 u` per step and
steady, not a random walk: with `h` and `w` fixed, the rounded coefficients form a matrix whose
determinant is slightly off 1. A bound growing like `N` therefore has the right shape, and is about 16
times too large in this case.

`tests/test_midpoint_rounding.py` repeats the first row and checks that:

- `midpointProg` in Lean is the serialized JSON program;
- each operation of `kernel.run_float` returns a nearest number, including a subnormal case;
- the compiled C equals `run_float` bit for bit over 5000 steps.

## What is trusted

- The C printer (`physverify/kernel_c.py`): that its C does the operations of the kernel in the order
  used by `REval`. Tested, not proved.
- The compiler, with `-std=c99 -ffp-contract=off` and without `-ffast-math`: that it neither fuses,
  reorders nor widens operations.
- The hardware: that it rounds to nearest in binary64 and does not flush subnormal numbers to zero.
- Lean's kernel, and the usual axioms (`propext`, `Classical.choice`, `Quot.sound`).

## What is not claimed

- Closeness to the true oscillator. Midpoint has a phase error, and this bound says nothing about it.
- Anything about an energy value printed by the program. That computation has its own rounding.
- Other flags, fused multiply-add, single precision, or parameters outside the ranges above.
- Novelty. Kellison and Appel (2022) verified a leapfrog program for this oscillator, including its
  rounding error.

# Second system: the quartic oscillator

The energy is `H = p²/2 + w²q²/2 + lam q⁴/4`. The program is `quarticProg 18` in `lean/QuarticStep.lean`:

    m := p
    18 times:  y := q + h*m ;  m := p - (0.5*h)*((q + y)*(0.5*(w*w) + (0.25*lam)*(q*q + y*y)))
    q := q + h*m ;  p := 2*m - p

The equation for `m` is solved only approximately, by 18 iterations. So unlike the midpoint program this one does not
keep `H` exactly even in real arithmetic. The bound covers the unfinished iteration and the rounding together.

## What is proved for it

Lean: `lean/QuarticRounding.lean`, namespace `PhysVerify.LagrangianToCode.QuarticRounding`. It uses the exact-step lemmas
of `QuarticStep.lean` and the rounding model of `Rounded.lean`, both unchanged.

```lean
theorem quartic_energy_drift (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check) (N : ℕ)
    (hh : z 0 2 ∈ Set.Icc (0 : ℝ) (1 / 8)) (hlam : z 0 3 ∈ Set.Icc (0 : ℝ) 4)
    (hw : z 0 4 ∈ Set.Icc (1 / 4 : ℝ) 2) (hH : energy (z 0) ∈ Set.Icc ((2 : ℝ) ^ (-10 : ℤ)) 2)
    (hrun : ∀ k < N, RExec (quarticProg 18) (z k) (z (k + 1)) (tr k)) (hN : N ≤ 2 ^ 37) :
    |energy (z N) - energy (z 0)| ≤ driftBound N * energy (z 0) ∧ ∀ k < N, ∀ c ∈ tr k, c.Ok
```

`driftBound N` is `N * 2^-47`, `energy z` is `H` in real numbers on the state `z`, and the variables are `q` 0, `p` 1,
`h` 2, `lam` 3, `w` 4. In words: each state is a rounded run from the one before, `h` is in `[0, 1/8]`, `lam` in `[0, 4]`,
`w` in `[1/4, 2]` and `H₀` in `[2^-10, 2]`. Then for every `N ≤ 2^37`

1. `|H(z_N) - H₀| ≤ N · 2^-47 · H₀`. By `quartic_energy_drift_million` this is at most `1e-8 H₀` for `N ≤ 10^6`;
2. no operation of the `N` steps overflows. This is a conclusion. The program has no division, except in the constants
   `1/2` and `1/4`, whose checks are part of the list;
3. separately, `quartic_run_exists`: from every environment there is an endless rounded run.

`h`, `lam`, `w`, `q₀` and `p₀` may be any real numbers: the proof does not use that they are doubles. It does not need a
positive lower limit on `h` or `lam` either, so the ranges `h ≥ 2^-10` and `lam ≥ 1/4` we set out with are included.

## How that bound arises

Write `u = 2^-53`, `P = √(2H)`, `g(m) = p - (h/2) D(q, q + h m)` with `D` the difference quotient of the potential.

- For any `m`, the exact step from `m` changes `H` by exactly `2 m (m - g(m))` (`quarticH_step`).
- One rounded iterate is `g(m) + e` with `|e| ≤ 6.5 u P`, and it stays in `|m| ≤ 1.5 P` (`Rng.iter_step`).
- `g` contracts by `1/8` there. After 18 iterates `|m - g(m)| ≤ 8.61 u P`; the unfinished iteration is `0.25 u P` of it,
  because `8^-18 = u/2`. This changes `H` by at most `51.7 u H`.
- The last roundings of `q` and `p` change `H` by at most `6.2 u H`. The product `2*m` is exact.
- Together at most `60 u H` per step (`step_energy`). The drift allowed before step `N` is at most `H₀/1000`, so `64 u H₀`
  is enough.

The hand estimate was `5.9 u P` per iterate and `5.5 u H` for the last roundings, about `53 u H` in all. The proved numbers
are slightly larger, and still below `64 u`.

## Measured drift for it (tests, not proof)

C as above, 10^6 steps, energy evaluated with exact fractions at every 5000th step. Five of the twelve starts tried; no
start had a larger drift than the last row.

| h | lam | w | q₀, p₀ | largest drift / H₀ | share of eps(10^6) |
|---|---|---|---|---|---|
| 0.125 | 1 | 1 | 1, 0 | 8.04e-13 | 0.011% |
| 0.1 | 1 | 1 | 1, 0 | 7.49e-13 | 0.011% |
| 2^-10 | 1 | 1 | 1, 0.5 | 1.22e-13 | 0.002% |
| 0.125 | 4 | 2 | 0.5, 1.5 | 2.52e-12 | 0.035% |
| 0.125 | 3.608407729905594 | 2 | -0.5029203666339233, -1.2563749364211292 | 2.60e-12 | 0.037% |

The largest change in one step, over 20000 random starts, was `4.6 u H`. The bound allows `64 u H`. In long runs the
observed error is far smaller than `N` times that, so the bound is very loose for `N = 10^6`.

`tests/test_quartic_rounding.py` checks that the Lean program is the one written above, that the compiled C equals
`run_float` bit for bit, the energy identity on random fractions, one step from random starts, and one run of 10^6 steps.
A trap: with 1 iteration instead of 18, the first step from the first row changes `H` by `6.5e-4 H`, far above the bound.

## What is trusted for it

The same as above: the C printer, the compiler flags, round-to-nearest hardware with subnormal numbers, Lean's kernel and
the three usual axioms. These files are not part of the library that CI builds. `lean/check_quartic.py` compiles them,
prints the axioms and checks that Lean rejects four changed statements. The run is recorded in `lean/check_quartic.json`,
and a test compares its hashes with the files.

## What is not claimed for it

- The step is not variational and not symplectic, and keeping H says nothing about phase accuracy.
- Anything about how this program is derived from a Lagrangian. This section is about rounding only.
- An energy value printed by the program, other compiler flags, fused multiply-add, or other ranges.
- Novelty.
