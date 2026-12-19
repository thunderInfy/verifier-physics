# Forward error for the local Rusanov flux and update

[VerdictErrors.lean](VerdictErrors.lean) compares the
[operation-rounded evaluation](../rational-operation-rounding/OperationRounding.lean)
with the [exact rational evaluation](../Checker.lean) at the same inputs.
The four theorems in `NumSpec.Edge` assume the following relative
error bound for every rational operand.

```text
|RN p z − z| ≤ 2^(−p) |z|
```

Write `E = 2^(−k)`. Each row assumes `k ≤ p` and uses a common bound `M`.

| Theorem | k | Inputs | Absolute error bound |
| --- | ---: | --- | --- |
| `verdict_flux_pre_error` | 219 | `abs x, abs y ≤ M` | `(81/16) E M²` |
| `verdict_update_pre_error` | 219 | `abs a, abs b, abs c ≤ M`, `0 < r`, `r M ≤ 1/3` | `(27/4) E M` |
| `verdict_flux_error` | 221 | `abs x, abs y ≤ M` | `8 E M²` |
| `verdict_update_error` | 221 | `abs a, abs b, abs c ≤ M`, `0 < r`, `r M ≤ 1/3` | `9 E M` |

The first two compare `verdictFluxPre` and `verdictUpdatePre` with the
exact flux and update. Applying `RN p` to each of these expressions gives
the corresponding executable result by definition. The last two bounds
include that rounding.

The inputs and step are exact rationals. No field size or dyadic restriction
is required. The relative bound remains a premise. These are pointwise
error bounds only. They establish neither sharpness nor agreement of
verdicts. They make no claim about hardware behavior or file acceptance.
The [compact verdict proof](../rational-verdict-upper/README.md) discharges
the relative bound and compares the values before rounding.

## Proof

For an exact value `z` and a computed value `w`, the private predicate
`VerdictBound k n B z w` records two inequalities, with `η = 9 E / 8`
for any cap `219 ≤ k ≤ p`.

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
Their difference before the last rounding has count three and error
at most `3 η (3 M²/2) = (81/16) E M²`.
Rounding it gives count four and error at most
`4 η (3 M²/2) = (27/4) E M² ≤ 8 E M²`.

The update reuses the count-four bound for each interface. Rounding the
flux difference and the step product gives count six with magnitude
bound `3 r M² ≤ M`. Subtracting this product from the exact center
before the last rounding leaves the error at most `6 η M = (27/4) E M`. The exact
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
parent's `assemble`. The function `stage()` returns just the added
Lean source and expected stdout as a pair of byte strings. The parent,
stage and combined inventories reject duplicate commands and wrong counts.

The [verifier](../rational-diagnosis/replay.py) sends a single module to
`lean -j1 -DwarningAsError=true --stdin`. It requires exit zero, byte-exact
stdout and empty stderr. All ten private declarations and six public
declarations must report precisely `propext`, `Classical.choice` and `Quot.sound`.
The proof relies on the Lean kernel and the pinned libraries. The replay
also trusts local files, Python assembly and process transport.
The driver sets a 1,800-second timeout.

Each new evaluation checks both interface fluxes, the rounded difference
and step product, the pre-rounded values, their final roundings and
all four error bounds against independent Python `Fraction` calculations. The
[rounding trace](../rational-operation-rounding/replay.py) normalizes by
repeated scaling and uses ties to even. The
[exact formulas](../rational-output-family/replay.py) bypass rounding.
The controls supply no proof premises.

* At 219 bits the controls use `r = 1/3` with `(1, −1/3, 1)` and
  `r = 2^−108` with `(19·2^102, 91·2^−106, −19·2^102)`.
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
| Added stage | 16 | 10 | 33,426 | 1,725 |
| Complete replay | 779 | 605 | 810,799 | 83,236 |

| Stream | SHA-256 of source | SHA-256 of expected stdout |
| --- | --- | --- |
| Sharp prefix | `b90748489c458664eb786837406d1528b322db92966cfbbd5a51d6a6bb31fe64` | `5f330a00e6d446d5a28e661eb1babb057586251e4c1478db60a3be1cf6234f4d` |
| Added stage | `a645872c5c4d039cfefdb4b6686eabf38f1c55b8a76340191ca03db6e5b26868` | `6ff98be4e14994cf388b5ef8f8e0db3d0b0510b16013b5d9d0191f14e020b6a9` |
| Complete replay | `3542ddb9f0dfeab4c267f3c435a44c098aa5cf27383c42c5801495704f5c453f` | `d19f82ea91489fe8a07384a764dcbe706432e028fd02f917679207278d23d1f9` |
