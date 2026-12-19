# A compact dyadic update requires at least 538 bits

[DyadicLower.lean](DyadicLower.lean) proves `NumSpec.Edge.dyadicLower_ne`.
For every natural precision `p < 538`, including zero, the
[operation-rounded update](../rational-operation-rounding/OperationRounding.lean)
differs from the [exact local Rusanov update](../Checker.lean) on one fixed input.

```text
D = 2^106            M = 10^32 − 1
dyadicLowerStep   = S = 10^33 − 1
dyadicLowerTriple = (−1/D, M, −M)
```

Both evaluations take the same rational states and step. The rounded
evaluation rounds flux coefficients and each arithmetic operation to
nearest with ties to even. Absolute value and maximum are exact. Binary
exponents are unbounded. Precision zero uses the executable definition
of `RN`.

The result concerns equality of these two values. It imposes no CFL
guard and makes no claim about checker decisions, files, solvers or
hardware. It gives a necessary precision and leaves sufficiency open
in this module.

## Why the last rounding is enough

`dyadicLower_fields` verifies the [compact state bounds](../rational-compact/Compact.lean)
on absolute numerators and denominators (each below `10^32`), the analogous
step bounds below `10^33`, and all four reduced denominators.

At both interfaces the local speed is `M`. Substituting into the flux
gives the following exact calculation.

```text
F(x,y)     = (x² + y²)/4 − max(|x|, |y|) (y − x)/2
F(M,−M)    = 3M²/2
F(−1/D,M)  = (1/D² − M² − 2M/D)/4
H          = M − S (F(M,−M) − F(−1/D,M)) = N / (4D²)
N          = 4D²M − S (7D²M² + 2DM − 1)
```

Since `D` is even and `S` is odd, `N` is odd. The denominator `4D² = 2^214`
survives reduction. On the actual evaluation of `H`, `dyadicLower_exact`
establishes this denominator, a negative odd numerator and
`2^537 < |N| < 2^538`. Both concrete theorems use `decide +kernel`.

Whatever happened at earlier operations, the last result is `RN p t`
for some rational `t`. It has the form `i · 2^k` for integers `i, k`
with `|i| ≤ 2^p`. Zero uses index zero. For nonzero input, the
[exponent bounds and nearest-integer rule](../rational-operation-law/OperationLaw.lean)
give `|t| < 2^(e+1)` and a rounding error of at most half a unit
after division by `2^k`, where `k = e + 1 − p`. Thus the scaled input
has magnitude below `2^p`, and the integer index can reach at most
`2^p` even with a carry.

Equality with the exact update would force `N = i · 2^j` for
`j = k + 214`. If `j ≤ 0`, then `|N| ≤ |i| ≤ 2^p ≤ 2^537`.
If `j > 0`, the product is an even integer. These contradictions
cover the entire range without enumerating precisions in the proof.

## Offline replay

From the repository root, use the [pinned toolchain](../../../lean/lean-toolchain)
and set `LEAN_PACKAGES` to the absolute directory of prebuilt dependencies.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-dyadic-lower/replay.py
```

The [driver](replay.py) includes the [parent replay](../rational-operation-law/replay.py)
once as the exact module and transcript prefix. The single module keeps
private lemmas in scope. The driver checks the parent transcript length
and SHA-256, checks inventories and rejects duplicate commands.
All eight new declarations, including three private lemmas, must report
only `propext`, `Classical.choice` and `Quot.sound`. The
[verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` and requires success, byte-exact
stdout and empty stderr.

| Replay | Axiom reports | Evaluations | Transcript bytes |
| --- | ---: | ---: | ---: |
| Parent | 700 | 508 | 73,375 |
| Added stage | 8 | 4 | 806 |
| Combined | 708 | 512 | 74,181 |

Independent Python controls compare the [exact flux calculation](../rational-output-family/replay.py)
with the formula above and apply [rounding after each operation](../rational-operation-rounding/replay.py)
using `Fraction` and integer ties-to-even `round`. They check disagreement
at 0 through 537 bits and agreement at 538 and 650 bits. At 0, 537, 538
and 650 bits, Lean also compares the inputs, exact result, both rounded
fluxes, rounded difference, scaled change and final result with Python.
These evaluations supply no proof premises.
