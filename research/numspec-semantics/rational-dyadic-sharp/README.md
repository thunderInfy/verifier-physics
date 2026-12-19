# Exactly 538 bits for compact dyadic local updates

[DyadicSharp.lean](DyadicSharp.lean) proves the least uniform precision
for the [operation-rounded](../rational-operation-rounding/OperationRounding.lean)
local Rusanov update. The three public theorems are in `NumSpec.Edge`.

* `compactDyadic_update_iff` proves that `HRounded p` equals
  [`H`](../Checker.lean) at `Paper.localFlux` for every compact dyadic step
  and triple if and only if `538 ≤ p`. This includes negative and zero
  steps. There are no CFL, order or positivity guards on this equality.
* `compactDyadic_verdict` gives `checkRounded p s w = check s w` whenever
  `538 ≤ p`, `s = ⟨Paper.localFlux, c⟩` and `w` is a compact dyadic witness.
  The bound `c` can be any rational. The exact guards are shared and
  the two updates agree separately.
* `compactDyadic_sound` applies [`sound`](../Checker.lean) to the transferred
  verdict. Under those same hypotheses a true rounded verdict implies
  `¬ s.holds` over the reals.

The [field predicates](../rational-dyadic-exact/DyadicExact.lean) use reduced
rationals. Every denominator must be a power of two, including one.
For a state, the absolute numerator and denominator are each below
`10^32`. For a step they are each below `10^33`. A witness has one such
step and two such triples.

## Why 538 bits suffice

Set `M = 10^32 − 1` and `N = 10^33 − 1`. By `abs_fraction` and the positive
integer denominator, every state has magnitude at most `M`.
[Signed scaled integer exactness](../rational-scaled-integer/ScaledInteger.lean)
supplies the rounding premise of the dyadic grid lemmas. The private
`dyadic_localFlux` now takes `429 ≤ p` explicitly in place of the section
hypothesis `650 ≤ p`. Its proof is unchanged. The two earlier calls derive
the bound by `omega`, preserving all public statements.

On the common state grid of scale 106, each interface flux is exact
and has `DyadicBound 214 215`. Subtraction gives `DyadicBound 214 216`
for the difference `d`, so rounding it needs at most 430 bits.
Write `d = m / 2^214` with integral `m`. To bound the last two operations
more closely, use the flux formula and the triangle inequality.

```text
F(x,y) = (x² + y²)/4 − max(|x|,|y|) (y−x)/2
|F| ≤ M²/2 + M (2M)/2 = 3M²/2
|d| ≤ 3M²
|m| ≤ 3M² 2^214
```

Keep the actual reduced denominator `r.den = 2^k` with `k ≤ 109`.
Since `r 2^k = r.num`, the product `r d` at scale `j = 214 + k`
has integer numerator `a = r.num m`. Padding the step denominator
before multiplying could enlarge this numerator. Widen the center
`b` from scale 106 to scale `j` to get the integer `B = b 2^j`.

```text
|a| ≤ N (3M² 2^214)
|B| ≤ M 2^323
|B−a| ≤ |B| + |a| ≤ M 2^323 + N (3M² 2^214) < 2^538
```

Lean verifies the last strict inequality by `decide +kernel`. Both `a`
and `B−a` fit, so `RN_fixed_scaled_int` fixes the product and the
final subtraction at every precision from 538 onward.

## Why fewer bits fail

The [lower example](../rational-dyadic-lower/DyadicLower.lean) takes
`r = N` and `u = (−1/2^106, M, −M)`. The exact output has denominator
`2^214` and odd numerator of magnitude strictly between `2^537` and
`2^538`. By `dyadicLower_ne`, the last rounding alone excludes this value
at every smaller precision, including zero. The fields satisfy the
compact dyadic predicates by `dyadicLower_fields`.

Sharpness concerns update equality. The example has a positive step
but a CFL product of `NM`, far above the [true local threshold](../rational-gap/Gap.lean)
of `1/3`. It fails the box guard at every true proposal. No minimum
precision for verdict agreement follows here.

The [reversal at every precision](../rational-operation-reversal/README.md)
uses a varying pair for `p ≥ 3`. The first center of `operationPair p`
is `−(2^(p−1) + 1) / 2^(2p−1)`. Its numerator is odd, so the denominator
is already reduced. From `p = 54` it is at least `2^107 > 10^32`, outside
the state domain.

## Offline replay and trust

From the repository root, point `LEAN_PACKAGES` at the absolute prebuilt
package directory for the [pinned toolchain](../../../lean/lean-toolchain).

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-dyadic-sharp/replay.py
```

The [driver](replay.py) runs the full [reversal driver](../rational-operation-reversal/replay.py)
once, caching its [law replay](../rational-operation-law/replay.py).
It compares the common source and transcript against the reversal prefixes.
[`checked_stage`](../rational-shared-precision/replay.py) compares each
complete sibling replay with the same common pair plus its independently
assembled suffix. Only the suffixes are appended, in the order below.
The driver checks both combined parent hashes and rejects unexpected
counts or duplicate commands.

| Stream | Axiom reports | Evaluations | Transcript bytes |
| --- | ---: | ---: | ---: |
| Law prefix within reversal | 700 | 508 | 73,375 |
| Complete reversal | 726 | 559 | 77,666 |
| [Scaled integer suffix](../rational-scaled-integer/replay.py) | 2 | 3 | 221 |
| [Dyadic exact suffix](../rational-dyadic-exact/replay.py) | 20 | 15 | 2,042 |
| [Lower bound suffix](../rational-dyadic-lower/replay.py) | 8 | 4 | 806 |
| Combined parents | 756 | 581 | 80,735 |
| Sharp stage | 7 | 14 | 776 |
| Complete replay | 763 | 595 | 81,511 |

| SHA-256 | Combined parents | Complete replay |
| --- | --- | --- |
| Module | `a98350810b0c969a4f207ef9eace0790c1e702bff3f16dcfa32bf3943df609d5` | `b90748489c458664eb786837406d1528b322db92966cfbbd5a51d6a6bb31fe64` |
| Transcript | `e380143c9314fb918309e3956a4b81d1c51cdab84b91db916e9bffa92dd712c8` | `5f330a00e6d446d5a28e661eb1babb057586251e4c1478db60a3be1cf6234f4d` |

The [verifier](../rational-diagnosis/replay.py) sends one module to
`lean -j1 -DwarningAsError=true --stdin`. It requires success, byte-exact
stdout and empty stderr. All seven new declarations, including the four
private helpers, must report exactly `propext`, `Classical.choice` and
`Quot.sound`.

At 537 and 538 bits Lean compares against independent Python `Fraction`
calculations for the lower triple with steps `N`, `N/2^109` and `−N/2^109`.
These check both fluxes, the difference, product, output and box guard.
Verdict controls include a strict drop, a failed box, a zero step with
negative bound and ordered mixed-scale states. These checks supply no
proof premises.

The model uses binary nearest rounding with ties to even, unbounded
exponents and separate operations. It makes no claims about IEEE
conformance, hardware behavior or file acceptance.
