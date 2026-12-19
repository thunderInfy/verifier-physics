# Rounded center corrections from 214 bits

[CenterBounds.lean](CenterBounds.lean) bounds the change in the rounded
correction when the center moves from `s` to `t` and both neighbors stay
fixed. The same estimate works in the near and far regimes.

For the [local flux](../Checker.lean) write `F(x,y) = eval x y Paper.localFlux`
and [`Δ(b) = F(b,c) − F(a,b)`](../rational-center-geometry/CenterGeometry.lean).
Let `D(b)` be the rounded difference of the two rounded fluxes and
`J(b) = RN p (r * D(b))`. The [rounded update](../rational-operation-rounding/OperationRounding.lean)
is `RN p (b − J(b))`. Rounding is binary nearest with ties to even and
unbounded exponents.

Each [state](../rational-verdict-margins/VerdictMargins.lean) has reduced
absolute numerator and denominator strictly below `10^32` and a power of
two as denominator. Fix `p ≥ 214` and put `E = 2⁻²¹⁴`. For any positive
rational step `r` and any common magnitude bound `M`, the correction obeys

```text
|J(b) − r Δ(b)| ≤ 18 r E M².
```

There is no compactness, dyadic or box requirement on the step for this
estimate. For the comparison take `s < t` and `M = max(|s|, |t|, |a|, |c|)`.
Under `r M ≤ 1/3`, the large-gap hypothesis suffices for the desired order.

```text
40 E M² ≤ 3 M (t − s) − (Δ(t) − Δ(s))  ⇒  J(t) − J(s) ≤ t − s.
```

This gives order before rounding the final subtraction. The near and far
specializations for smaller gaps and the pointwise equivalence remain open
here.

## Proof

The [flux grid proof](../rational-flux-grid/FluxGrid.lean) gives exact
squares and jumps through `flux214_square` and `flux214_jump`. The literals
`1/4` and `1/2` are exact and `RN_fixed_shift` makes the two shifts exact.
`center214_pre` restates that module's `fluxGrid_pre` with products for the
squares. Only the sum of squares and speed times jump need rounding
before the [flux subtraction](../rational-verdict-errors/VerdictErrors.lean).

* In `flux214_error`, the sum of squares is at most `2 M²` and the speed
  times the absolute jump is at most `2 M²`. Weighting by a quarter and
  a half gives the pre-flux error `(3/2) E M²` in `center214_face`.
* [`sharp_flux`](../rational-dyadic-sharp/DyadicSharp.lean) gives
  `|F| ≤ (3/2) M²`. This bounds the pre-flux magnitude by `2 M²`.
  [`RN_relative`](../rational-round-bounds/RoundBounds.lean) charges at
  most `2 E M²` for the subtraction rounding. Thus the rounded flux
  `G` satisfies `|G − F| ≤ 4 E M²` and `|G| ≤ 2 M²`.
* The two flux errors cost at most `8 E M²`. Rounding their difference
  costs at most `4 E M²`, so `|D − Δ| ≤ 12 E M²` and `|D| ≤ 5 M²`.
  Multiplication by `r` scales the error by `r` and the product rounding
  costs at most `5 r E M²`. The sum fits the stated budget of `18 r E M²`.
* Use the upper error at `t` and the lower error at `s`. Their combined
  cost `36 r E M²` fits the scaled gap of at least `40 r E M²`. This
  bounds the increase by `3 r M (t − s) ≤ t − s`.

## Exact controls

[replay.py](replay.py) uses Python `Fraction`, the [exact flux](../rational-output-family/replay.py)
and an [operation trace](../rational-operation-rounding/replay.py) that
finds binades by repeated scaling. At each endpoint it checks the simplified
pre-flux against the full trace after rounding, then checks the error and
size estimates. Lean compares the two pre-fluxes, both rounded fluxes,
`Δ`, `D` and `J` with those exact values. It also checks the exact gap,
threshold decision, box decision and correction order.

At each of 214, 215 and 219 bits, two cases use adjacent neighbor offsets
26 and 27 to cross the gap threshold at `r M = 1/3`. Four more cover a
negative center interval, a tiny change across zero with step
`1/(10^40+1)` and a small gap, a step outside the box, and a far case
at the box boundary. These examples supply no proof premises.

## Offline replay and trust

From the repository root set `LEAN_PACKAGES` to the absolute directory
of prebuilt packages for the [pinned toolchain](../../../lean/lean-toolchain).
For a local package tree run

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-center-bounds/replay.py
```

The driver calls [outer order](../rational-outer-order/replay.py) first,
then recovers its [upper prefix](../rational-verdict-upper/replay.py)
within the same scoped cache. It uses
[`load_driver`](../rational-mixed-precision/replay.py) and
[`checked_stage`](../rational-shared-precision/replay.py) to compare each
standalone replay with upper plus its own suffix in both streams. Only the
[geometry](../rational-center-geometry/replay.py),
[widths](../rational-center-widths/replay.py) and
[integer](../rational-center-integer/replay.py) suffixes follow outer
order, in that order. Outer pointwise is a separate sibling.

The driver checks byte counts and hashes and rejects missing or duplicate
[commands](../rational-outcomes/replay.py). The [verifier](../rational-diagnosis/replay.py)
runs `lean -j1 -DwarningAsError=true --stdin` with a 1,800-second timeout.
It requires exit zero, byte-for-byte stdout agreement and empty stderr.
All nine new declarations must report exactly `propext`, `Classical.choice`
and `Quot.sound`. The proof relies on the Lean kernel and pinned libraries.
The replay also trusts local files, Python and process transport.

| Part | Axiom reports | Evaluations | Source bytes | Expected stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Outer order | 862 | 797 | 1,155,589 | 93,256 |
| Combined parent | 885 | 899 | 1,288,018 | 96,156 |
| Bounds stage | 9 | 18 | 38,768 | 907 |
| Full module | 894 | 917 | 1,326,786 | 97,063 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Outer order | `a6aaa447a4fa59237d8418b74858a052a28679926186e111acaddd75f06f4803` | `fbb9c280a4535064c9b2b6d5a239bf57ae934e7c82ca176c0bf629cd50e8eb6e` |
| Combined parent | `0f8eac107b0a5313f926ccbeeccff83f1bce100bd91452050fc002c3b085e6d8` | `65ce085e7c540b99db788e11a4ae0f094849d51374683bbaa831ec7564c99ccb` |
| Bounds stage | `61e085dd8c633152b29ac077b6f53deb50fe9e025524f499cea26aa1f9fc04b8` | `28f0745591f63c06e4852225b1380b844371a63be1d2baf639f7933b645dfeb4` |
| Full module | `9a538c36e8b17b19945712c6926f210110802ad26e3859ba7d8864fcfd93c522` | `7d6081e1c8ebdcb4e1feddb61fb401d9ac6f7d547d8d94c1aabe70903e2f00af` |
