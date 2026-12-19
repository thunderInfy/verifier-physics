# One-unit center changes at a compact step ratio

In `NumSpec.Edge`, write `M = refutationLimit = 10^32 − 1` and
[`c = heightProposal = M/(3(M − 1))`](../rational-probe-height/ProbeHeight.lean).
For `x > 0` consider these two ordered pairs.

| Orientation | u | v |
| --- | --- | --- |
| Positive | `(−x, x, −x)` | `(−x, x+1, −x)` |
| Reflected | `(x, −x−1, x)` | `(x, −x, x)` |

For every rational r, [`quantized_step_drop_pos` and `quantized_step_drop_neg`](QuantizedStep.lean)
give the same exact drop `D = H(u) − H(v) = r(3x+1) − 1` for the
[local Rusanov update](../Checker.lean). In the [center difference](../rational-three/Three.lean)
the two neighbors contribute equally. The change in the speed term
is `(x+1)(2x+1) − 2x² = 3x+1` in either orientation.

Assume `0 < r`, `r M ≤ 41/100`, `r.den < 10^33`, `x.num.natAbs < 10^32`,
`x+1 ≤ M` and `r(x+1) ≤ c`. Then `quantized_step` proves that
**D > 2^(−108) forces x = M−1 and r = 1/(3(M−1))**.
At these values `quantized_step_106` proves that the two outputs have
equal [uniform grid indices](../rational-proposal-rounding/ProposalRounding.lean)
at 106 bits in each orientation. Only the completed updates are rounded,
by `floor(2^(p+1) z + 1/2)` with ties upward. The argument assumes the
displayed pairs and gives no classification of other triples or list lengths.

## Why the ratio matters

If the reduced denominator of x were at least two, the
[numerator bound](../rational-encoding/Encoding.lean) would give
`2x ≤ M`. Hence `3x+1 ≤ 2M` and `r(3x+1) ≤ 82/100`, contradicting
a positive drop. Thus x is an integer.

Write `r = n/b` in lowest terms with positive integers n and b.
Then `n M ≤ 41 b/100` and `b < 10^33` give `n < 5`.
If `3rx < 1`, integrality gives `3nx + 1 ≤ b`. Consequently

```text
D ≤ r − 1/b ≤ 3r/4 ≤ 123/(400 M) < 2^(−108).
```

This rules out the strict case. Clearing the box denominator gives

```text
M ≥ 3r(M−1)(x+1) = M(3rx) + 3r(M−x−1).
```

Since `3rx ≥ 1` and `M−x−1 ≥ 0`, equality forces both `3rx = 1`
and `x+1 = M`. At this point the positive outputs are `x/3` and
`x/3 − r`. Reflection negates and reverses them.

## Offline replay

From the repository root, use the [pinned Lean toolchain](../../../lean/lean-toolchain)
and set the absolute path to the prebuilt packages as appropriate.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-quantized-step/replay.py
```

The [driver](replay.py) retains the [minimum replay](../rational-output-minimum/replay.py)
once as the exact module and transcript prefix with 601 axiom reports,
404 evaluations and 62,173 transcript bytes. The combined inventory checks
for duplicates and requires 607 reports and 410 evaluations. All six added
declarations, including both private lemmas, use only `propext`,
`Classical.choice` and `Quot.sound`. The verifier requires successful
`lean -j1 -DwarningAsError=true --stdin`, exact stdout and empty stderr.

Python `Fraction` controls evaluate both interface fluxes independently
of the drop identities. Six Lean evaluations compare the four fluxes, both updates,
the cutoff and both indices with these calculations. Each row below holds
for both orientations with `x = M−t−1`. A hit means the index of u exceeds
that of v.

| t | r | D compared with 2^(−108) | 105 bits | 106 bits |
| --- | --- | --- | --- | --- |
| 0 | `1/(3x)` | above | hit | equal |
| 1 | `3/(9x+1)` | below | equal | hit |
| 2 | `3/(9x+1)` | below | hit | equal |

These controls supply no proof premises.
