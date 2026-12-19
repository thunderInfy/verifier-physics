# Far-center order from 214 bits

[CenterFar.lean](CenterFar.lean) proves `NumSpec.Edge.center214_far`. Fix two
neighbors `a,c` and increase the center from `s` to `t`. All four are
[MarginState](../rational-verdict-margins/VerdictMargins.lean) rationals.
Their reduced absolute numerators and denominators are strictly below
`10^32`, and the denominators are powers of two. Write

```text
B = max(|s|, |t|)       M = max(B, |a|, |c|)       h = t − s > 0.
```

For every precision `p ≥ 214` and positive rational `r` with `r M ≤ 1/3`,
the far condition `B ≤ M/2` gives **`J(t) − J(s) ≤ h`**. Neither the sign
of `s+t` nor the denominator of `r` is restricted.

Here [D and J](../rational-center-bounds/CenterBounds.lean) are the rounded
difference of the two rounded fluxes and its rounded product with `r`.
The [operation model](../rational-operation-rounding/OperationRounding.lean)
uses binary nearest rounding with ties to even and unbounded exponents.
The result orders `s − J(s)` and `t − J(t)` before the final rounding.
It concerns only this far-center comparison with fixed neighbors.

## Proof

Let `Δ(b) = F(b,c) − F(a,b)` for the exact [local flux](../Checker.lean).
Put `T = 2^106`, `m = M/T` and `L = 3 M h − (Δ(t) − Δ(s))`.
The [large-gap theorem](../rational-center-bounds/CenterBounds.lean)
handles `40 · 2⁻²¹⁴ M² ≤ L`, including equality.

For the strict complement, [far-center geometry](../rational-center-geometry/CenterGeometry.lean)
gives `7 M h / 4 ≤ L < 10 M² / T²`. Every reduced denominator divides
`T` since `2^107 > 10^32`. Applying `margin_grid` at `T` makes `T h` a
positive integer. In particular `h ≥ 1/T`, so `M > 7 T / 40`. The upper
bound `M < 10^32 < 1.234 T` now gives `h < 8/T`. By `margin_spacing`,
`B ≤ 10^32 h < 10`. Thus `3 B ≤ M`, which sharpens the exact change to
`Δ(t) − Δ(s) ≤ M h`. Also `d = t² − s²` satisfies `|d|/4 ≤ B h/2 < 0.001`.

The [five width budgets](../rational-center-widths/CenterWidths.lean)
apply with [RN_abs_pow](../rational-round-binade/RoundBinade.lean).
They supply a single pair `U,A` for both endpoints with
`5 U / 4 + A + 0.001 ≤ 13 m / 8`.

* On either face write `S = x² + y²`, `P = max(|x|,|y|) (y − x)`.
  One input has magnitude at most 10. Thus `S ≤ M² + 100` and
  `|P| ≤ (|x| + |y|)² ≤ S + 20 M`. Both fit `1.001 M²`. Keeping
  `S` in the product bound gives `−S/4 − 10 M ≤ F ≤ 3 S/4 + 10 M`.
  The error in `center214_face` leaves the [pre-flux](../rational-verdict-errors/VerdictErrors.lean)
  `W` in `[−0.251 M², 0.751 M²]`.
* The width theorem charges at most `A/2` for the two flux roundings
  and their rounded difference at one endpoint. Hence
  `|D| ≤ 1.002 M² + A/2 ≤ 1.003 M²`. This puts `|r D|` below `2^105`,
  so the final product costs at most `1/(16 T)` per endpoint.
* By `center214_pre`, `W = RN(S)/4 − RN(P)/2`. Each product error
  costs at most `U/2` before division, hence `U` across four faces.
  Both sums change by exactly `d`. By [RN_monotone](../rational-round-bounds/RoundBounds.lean)
  their rounded increments have the same weak sign. Each has magnitude
  at most `|d| + U`, so their difference also fits this bound. The exact
  increments cancel and the remaining comparison costs `(|d| + U)/4`.

Combining the costs at the same `m` gives

```text
D(t) − D(s) ≤ M h + 5 U / 4 + A + 0.001 ≤ M h + 13 m / 8
J(t) − J(s) ≤ r (M h + 13 m / 8) + 1/(8 T) ≤ h/3 + 2/(3 T) ≤ h.
```

## Controls and replay

[replay.py](replay.py) compares exact Python `Fraction` values with Lean
at 214, 215 and 227 bits. The [trace](../rational-operation-rounding/replay.py)
normalizes by repeated scaling and rounds each operation. The checks
compare rounded square sums, pre-fluxes, exact flux differences, both
rounded fluxes, `D`, `J` and the complete `HRounded` updates at both
centers. They also check the gap decision and both orders.

At each precision, two adjacent integers around `T/5` put one grid step
on opposite sides of the gap test. Eight asymmetric cases straddle
the four internal width boundaries with positive and negative square
increments. Two more cover a zero crossing with equal squares and a
large gap at `B = M/2`. The steps include non-dyadic rationals and
the boundary `r M = 1/3`. These examples supply no proof premises.

From the repository root, set `LEAN_PACKAGES` to an absolute path to
prebuilt packages for the [pinned toolchain](../../../lean/lean-toolchain).
For a local package tree run

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-center-far/replay.py
```

The driver extends the [bounds replay](../rational-center-bounds/replay.py)
once. Its `stage()` returns only the added source and transcript bytes,
and exposes the same checks through `REPORTS` and `CASES` for
[shared assembly](../rational-shared-precision/replay.py). It checks
hashes, lengths and [command counts and uniqueness](../rational-outcomes/replay.py).
The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 1,800-second timeout.
It requires exit zero, exact stdout and empty stderr. The theorem and
six private helpers must each report exactly `propext`, `Classical.choice`
and `Quot.sound`. The proof trusts the Lean kernel and pinned libraries.
The replay additionally relies on the local inputs, Python and process I/O.

| Part | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Bounds prefix | 894 | 917 | 1,326,786 | 97,063 |
| Far stage | 7 | 36 | 99,687 | 918 |
| Full module | 901 | 953 | 1,426,473 | 97,981 |

| Part | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Bounds prefix | `9a538c36e8b17b19945712c6926f210110802ad26e3859ba7d8864fcfd93c522` | `7d6081e1c8ebdcb4e1feddb61fb401d9ac6f7d547d8d94c1aabe70903e2f00af` |
| Far stage | `6b342b858c421b395b6155998ec82f13f3da834b1b514a69fe5187fe432e7c3b` | `b33fadd117cbac04b29a35d60b4c30902885e0cce99dc35e176ffe7543563709` |
| Full module | `474830d381f1e51e7b506db58f25585e594cfdbd8cb9ca3a978e5fd4fd3a66b7` | `ee1214823ee1f900d491d11a740e29ea382cb097602bd126bedc5d489b00a7f6` |
