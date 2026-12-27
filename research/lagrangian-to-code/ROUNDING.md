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

## Distance from the true solution

The energy bound says that the computed state stays near the right circle, not where on the circle it is. This section
is about where. The proof is in `lean/MidpointAccuracy.lean`, in this directory.

Take the assumptions above, and let `(x, v)` be any solution of `x' = v`, `v' = -w² x` that starts at `z₀ = (q₀, p₀)`.
Measure distances with `‖(a, b)‖ = √((w a)² + b²)`, so that `‖z₀‖ = √(2 H₀)`. Let `δ = h w - 2 arctan(h w / 2)`.
Then for every `N ≤ 2^45`, at the time `t_N = N h`,

    | ‖z_N - (x(t_N), v(t_N))‖ - 2 |sin(N δ / 2)| ‖z₀‖ |  ≤  20 N u ‖z₀‖ ,     u = 2^-53.

The first term is the error of the midpoint rule, the right-hand side is all that rounding can add or take away. The
bound is two-sided: it also says that the distance is no smaller. `h` is the double itself, so `t_N` is `N` times that
double and not a decimal step such as `N/10`.

| Lean theorem | what it says |
|---|---|
| `midpoint_trajectory_error` | the statement above |
| `oscillation_exists` | for `w ≠ 0` there is a solution from every start; with `midpoint_run_exists`, the statement is not empty |
| `phaseLag_bounds` | for `x = h w ≥ 0`: `x³/12 - x⁵/80 ≤ δ ≤ x³/12 - x⁵/80 + x⁷/448`, and `δ ≤ x³/12` |
| `trajectory_error_le` | the distance is at most `N ((h w)³/12 + 20 u) ‖z₀‖` |
| `tenth_nearest` | `3602879701896397 / 2^55` is a nearest double to `1/10` |
| `demo_within` | for that `h`, `w = 1`, `q₀ = 1`, `p₀ = 0`: every rounded run is within 1 % of `‖z₀‖` at every step up to 120 |
| `demo_exceeds` | and it is more than 1 % away at step 121 |
| `no_phase_term_false` | the statement without the term `2 abs(sin(N δ / 2)) ‖z₀‖` is false |
| `demo_within_121_false` | the 1 % bound at step 121 is false |

### How it arises

Read the state as the complex number `p + i w q`. The true solution turns it by the angle `h w` in the time `h`. An exact
midpoint step turns it by `2 arctan(h w / 2)`. This is the Cayley transform, and the resulting phase error is textbook.
After `N` steps the two angles differ by `N δ`, so the two states are `2 |sin(N δ / 2)| ‖z₀‖` apart.

One rounded step is within `11.25 u R` of the exact one in `w q` and within `12.75 u R` in `p`, so within `17.01 u R`,
where `R` is the norm of the current state. By `midpoint_energy_drift`, `R` is at most `√(5/4) ‖z₀‖`. That makes
`19.02 u ‖z₀‖` per step; the theorem uses 20. An exact step does not change distances, so the errors of the steps add up.

In the demonstration the linear bound `N x³/12` gives 1 % at step 120 and leaves nothing for rounding. The proof uses the
term `x⁵/80`. It could do without: kept inside the sine, as `2 sin(N x³/24)`, the cubic bound leaves about 4e-8 at step 120,
and the rounding is below 3e-13.

### Measured (tests, not proof)

With Python's `kernel.run_float` and the true solution to 50 digits, the demonstration is 0.99850 % away at step 120 and
1.00682 % at step 121. For six starts, 1000 steps each, "rounding" is the distance between the computed state and exact
midpoint steps, divided by `N u ‖z₀‖`. The theorem allows 20.

| h | w | q₀, p₀ | distance at step 1000, over ‖z₀‖ | rounding at step 1000 | largest rounding at any step |
|---|---|---|---|---|---|
| 0.1 | 1 | 1, 0 | 0.0832 | 0.96 | 1.13 |
| 0.5243195694118027 | 3.890329528554307 | 1, 0 | 1.9996 | 2.16 | 2.99 |
| 1 | 4 | 1, 0.5 | 1.193 | 0.02 | 0.30 |
| 2^-10 | 0.25 | 1, -0.5 | 1.21e-9 | 0.05 | 0.52 |
| 0.3 | 3.3 | 0.001, 0.001 | 1.439 | 0.67 | 1.21 |
| 0.7 | 1.1 | 200, 1300 | 1.955 | 0.65 | 1.45 |

A distance near 2 means that the computed state is on the other side of the circle: the energy is right and the phase
is lost. `tests/test_midpoint_accuracy.py` repeats these runs and checks them against the bounds.

`lean/check_midpoint_accuracy.py` compiles the file, prints the axioms and gives Lean three changed statements with the
same proof: 10 instead of 20, a program that turns by `h w`, and `t_N = N/10`. Lean rejects all three. A rejected proof
does not show that a statement is false, and we do not know whether 10 is enough. The two statements that end in `_false`
in the table are proved false.

### Choosing the step from a tolerance

The command can pick `h` for a given tolerance and final time, using `trajectory_error_le`. Lean then checks the numbers.
See "A step size for a tolerance" in [README.md](README.md) and [lean/StepChoice.lean](lean/StepChoice.lean).

### What is trusted, and what is not claimed

Trusted: the same as for the energy bound, listed below. The definition of the true solution, `IsOscillation`, is part of
the statement and has to be read.

Not claimed: anything about times between the steps; anything about the quartic or the other potentials below; that the
compiler and the hardware round as assumed (tested only). For large `N` the bound can be of no use: once `N δ` is near π the
distance is near `2 ‖z₀‖`. Kellison and Appel (2022) proved closeness to the true solution, rounding included, for a
leapfrog C program for this oscillator.

## What is trusted

- The C printer (`physverify/kernel_c.py`): that its C does the operations of the kernel in the order
  used by `REval`. Tested, not proved.
- The compiler, with `-std=c99 -ffp-contract=off` and without `-ffast-math`: that it neither fuses,
  reorders nor widens operations.
- The hardware: that it rounds to nearest in binary64 and does not flush subnormal numbers to zero.
- Lean's kernel, and the usual axioms (`propext`, `Classical.choice`, `Quot.sound`).

## What is not claimed

- That the energy bound gives closeness to the true oscillator. Midpoint has a phase error, and the energy says nothing
  about it. The distance is bounded separately, in "Distance from the true solution" above.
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
