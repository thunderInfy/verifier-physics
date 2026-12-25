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
