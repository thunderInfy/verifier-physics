# An accepted binary64 HLL step returns zero depth

On the build below, a periodic two-cell step takes strictly positive finite
depths and momenta to **`h'[1] = 0.0`**. Both the true state CFL and the
reported wave CFL are strictly below one. The real HLL update on these same
inputs gives `h'[1] ≈ 1.8457457784401132e-15`. This example limits the
transfer of the real-arithmetic positivity theorem to floating point.
It leaves the Lean theorem and the real-arithmetic spec intact.

Run from the repository root with the project dependencies cached.

    UV_OFFLINE=1 uv run python research/milestone-sw/hll_float.py

## Inputs and exact comparison

Use the classic Python kernel, order 1, periodic boundaries, one fixed step,
`g = dx = 1`, no source and no capacity scaling. In cell order 0, 1 take

    U  = 3·2^53 - 256
    h  = (2^-56, 9)
    m  = (U·2^-56, 9U)                   (m = hu)
    dt = 6004799503160717 / 2^107       (0x1.555555555558dp-55)

All are exact binary64 values. In particular, both U and 9U have a factor
of 256. The control decreases dt by one spacing, `2^-107`.

Both velocities equal U. The jump is zero in either direction, strictly
below the vacuum threshold `2(c_l + c_r)`, with `c = sqrt(h)`. Thus both
exact Riemann problems stay wet. The state CFL has slack

    1 - dt·(U + 3) = 15011998757915737 / 2^107 > 0.

At either interface the exact Roe velocity is U and the mean sound speed
`sqrt((9 + 2^-56)/2)` lies between the two cell sound speeds. Hence
`U - 3 ≤ s1 < s2 ≤ U + 3`, with both speeds positive. The exact HLL
depth fluctuation to the left vanishes. To the right it is

    s1·(hat_h - h_l) + s2·(h_r - hat_h) = m_r - m_l

by substitution of the middle state ([SCOPE.md](SCOPE.md), section a).
This eliminates the irrational root. For either step size t the exact
second depth is therefore

    9 - t·(9U - U·2^-56) = 9·(1 - tU) + tU·2^-56 > 0.

The replay checks the input round trip, wetness and state speed with
Fractions and the helpers in `tests/sw_corpus.py`. It prints the exact
depth as a fraction for each t.

## Where the depth goes

The fast common flow nearly empties cell 1, while the inflow from cell 0
is smaller than the spacing of the outgoing momentum. Consider face
0 → 1 in the pinned `riemann/shallow_1D_py.py`, lines 126–163. Write
`M = 9U = 243194379878004480`. The observed binary64 operations are

1. Both faces get speeds `U - 4, U + 4` (spacing 4 at U). Every
   `amdq` is zero. The depth numerator for the middle state starts with
   `fl(M - m[0]) = M` and `fl((U + 4)·9) = M + 32` (spacing 32 at M).
   Adding the rounded `(U - 4)·2^-56` to the difference gives
   `-31.625000000000004`. Division by `-8` gives `hat_h = 253/64 + 2^-51`.
2. Subtracting `2^-56` leaves this number unchanged. The second depth
   wave `fl(9 - hat_h)` rounds a halfway case to `323/64`. The two
   rounded speed times wave products are `106819753661692944` and
   `136374626216311568`. Their sum is exactly **`apdq_h = M + 32`**.
3. At the witness dt, exact rational comparison gives
   `0 < 9 - dt·(M + 32) < 2^-50 < 9 - dt·M`. Half a spacing at 9 is
   `2^-50`. Losing the tiny inflow alone would still leave a positive
   depth. With the computed fluctuation, `fl(dt·apdq_h) = 9`.
   The first subtraction in `pyclaw/classic/solver.py` lines 338–344
   gives exactly zero and the second subtracts zero.

The zero comes from cancellation. Even the shallow depth squared is
`2^-112`, and the largest momentum squared is below `2^116`. Depths,
root sums and speed gaps used as divisors are all nonzero. The replay
raises on NumPy overflow, underflow, invalid operations, division by zero
and Python warnings, and checks finite waves, speeds, fluctuations and
outputs. No such exception occurred.

## Observed run

CPython 3.12.15, NumPy 2.5.5, Linux x86_64. Each column is one fresh run.

| Quantity | Witness | Control |
|---|---|---|
| dt (hex) | `0x1.555555555558dp-55` | `0x1.555555555558cp-55` |
| Exact h'[1] (approx.) | 1.8457457784401132e-15 | 3.3445468616840603e-15 |
| Reported wave CFL | 0.9999999999999999 | 0.9999999999999998 |
| Returned depths | [8.999999999999998, 0.0] | [8.999999999999996, 1.7763568394002505e-15] |
| Returned momenta | [2.431943798780044e+17, 64.0] | [2.4319437987800438e+17, 96.0] |

`physverify/solvers/pyclaw_step.py` supplies the pin checks and PyClaw
stand-ins. The replay sets the shallow-water solver and equation/wave
counts directly and uses real NumPy throughout the unedited solver.
It calls `evolve_to_time` with no end time. Both runs clear the
`step` early-return check (`cfl >= 1` is false) and pass
`accept_reject_step` (`cfl > 1` is false). The replay checks
`accept_step`, one recorded step, final time, cached CFL and status
`cflmax`. Fixed-step status fields `dtmin` and `dtmax` retain their
unused infinity sentinels. PyClaw checks wave CFL here. The state CFL
and depth comparisons are separate research checks.

This is a single high-velocity, large-depth-ratio example on the stated
build. It gives no frequency estimate or guarantee for other builds.
