# Forward error for the local Rusanov flux and update

[VerdictErrors.lean](VerdictErrors.lean) compares the
[operation-rounded evaluation](../rational-operation-rounding/OperationRounding.lean)
with the [exact rational evaluation](../Checker.lean) at the same inputs.
Both theorems in `NumSpec.Edge` assume `221 ≤ p` and the following relative
error bound for every rational operand.

```text
|RN p z − z| ≤ 2^(−p) |z|
```

Write `E = 2^(−221)`. For a common magnitude bound `M`, the conclusions are

| Theorem | Inputs | Absolute error bound |
| --- | --- | --- |
| `verdict_flux_error` | `abs x, abs y ≤ M` | `8 E M²` |
| `verdict_update_error` | `abs a, abs b, abs c ≤ M`, `0 < r`, `r M ≤ 1/3` | `9 E M` |

The inputs and step are exact rationals. No field size or dyadic restriction
is required. The relative bound remains a premise. These are pointwise
error bounds only. They establish neither sharpness nor agreement of
verdicts. They make no claim about hardware behavior or file acceptance.

## Proof

For an exact value `z` and a computed value `w`, the private predicate
`VerdictBound n B z w` records two inequalities, with `η = 9 E / 8`.

```text
|z| ≤ B
|w − z| ≤ n η B
```

Exact inputs start with `n = 0`. Addition and subtraction at equal counts
sum the two magnitude bounds. Scaling by an exact factor of magnitude
at most `C` multiplies the bound by `C`. These rules leave the count
unchanged. For `n ≤ 6`, Lean checks `n η ≤ 1/8`, so `|w| ≤ 9 B / 8`.
Rounding adds at most `E |w| ≤ η B` to the absolute error. This increments
the count once. No step divides by the exact value or the magnitude bound.

The speed is the exact maximum of the input magnitudes.
[`RN_fixed_scaled_int`](../rational-scaled-integer/ScaledInteger.lean)
fixes both scale literals. Each flux branch has three roundings before
the final subtraction. The square, sum and quarter scaling give magnitude
bound `M²/2`. The jump, speed product and half scaling give `M²`.
The rounded subtraction gives count four and error at most
`4 η (3 M²/2) = (27/4) E M² ≤ 8 E M²`.

The update reuses the count-four bound for each interface. Rounding the
flux difference and the step product gives count six with magnitude
bound `3 r M² ≤ M`. Subtracting this product from the exact center
before the last rounding leaves the error at most `6 η M`. The exact
update has magnitude at most `2 M`, so the same budget is `3 η (2 M)`.
The last rounding raises the count to four on this scale, giving
`4 η (2 M) = 9 E M`. This includes cancellation, the box boundary and
`M = 0`.

## Offline replay

From the repository root, set `LEAN_PACKAGES` to an absolute directory
of prebuilt packages for the [pinned toolchain](../../../lean/lean-toolchain).

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-verdict-errors/replay.py
```

The [driver](replay.py) calls the [sharp replay](../rational-dyadic-sharp/replay.py)
once, checks its source and transcript, then appends `stage()` using the
parent's `assemble`. For joint review, `stage()` returns just the added
Lean source and expected stdout as a pair of byte strings. The parent,
stage and combined inventories reject duplicate commands and wrong counts.

The [verifier](../rational-diagnosis/replay.py) sends a single module to
`lean -j1 -DwarningAsError=true --stdin`. It requires exit zero, byte-exact
stdout and empty stderr. All eight private declarations and both public
theorems must report precisely `propext`, `Classical.choice` and `Quot.sound`.
The proof relies on the Lean kernel and the pinned libraries. The replay
also trusts local files, Python assembly and process transport.
The inherited process timeout is 600 seconds. On a busy host the full
replay may need more time. The validation run used a local 1,800-second
limit with the same verifier, Lean options and byte comparisons.

Each new evaluation checks both interface fluxes, the rounded difference
and step product, the final update and all three error bounds against
independent Python `Fraction` calculations. The
[rounding trace](../rational-operation-rounding/replay.py) normalizes by
repeated scaling and uses ties to even. The
[exact formulas](../rational-output-family/replay.py) bypass rounding.
The controls supply no proof premises.

* At 221 bits the zero triple tests `M = 0`. For `(1, −1/3, 1)` and
  `r = 1/4`, the exact update vanishes and the rounded update is nonzero.
* At 229 bits the triples `(−M, M/3, 5M/7)` use `M = 2^160` and
  `M = 2^(−160)`, both with `r M = 1/3`.
* At 221 bits the large pair uses `y = 10^32 − 6`, `x = y − 1`,
  `r = 1/(3y)` and triples `(−x, x, −x)` and `(−x, y, −x)`.
  Two more evaluations use both endpoints of
  [`operationPair 212`](../rational-operation-family/OperationFamily.lean)
  as inputs at 221 bits.

## Replay inventory

| Stream | Axiom reports | Evaluations | Source bytes | Transcript bytes |
| --- | ---: | ---: | ---: | ---: |
| Sharp prefix | 763 | 595 | 777,373 | 81,511 |
| Added stage | 10 | 8 | 21,354 | 1,107 |
| Complete replay | 773 | 603 | 798,727 | 82,618 |

| Stream | SHA-256 of source | SHA-256 of expected stdout |
| --- | --- | --- |
| Sharp prefix | `b90748489c458664eb786837406d1528b322db92966cfbbd5a51d6a6bb31fe64` | `5f330a00e6d446d5a28e661eb1babb057586251e4c1478db60a3be1cf6234f4d` |
| Added stage | `bff2741c23f149e2b475a9c595f594b34bd32f32a9dfd845ba8714144ca75e6a` | `250f4b474652de5eb9891d0d2a46c011aa433d485bddb0be9408250ae8498429` |
| Complete replay | `54c3b5552787c547f1499af34cff14e81f58214bc674deb0bb133b3cb010e090` | `0ffc0c5314259f9df4b15c7c52b3f73462393ada495503c849e01763fb603652` |
