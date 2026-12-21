# Step-three endpoint bounds at 428 bits

[ThreeRangeEndpoint.lean](ThreeRangeEndpoint.lean) proves two theorems
in `NumSpec.Edge`. Write `B = 2^106`, `r = first428Step = 3/(8B)` and
`q = 2^(-323)`. Let `H` denote the [exact local Rusanov update](../Checker.lean)
at step `r`.

## Exact magnitude

`compactDyadic_three_range_endpoint` assumes a center `B ≤ b ≤ 11B/10`.
One neighbor has magnitude at most `B/10` and the other lies in
`[−11B/10,−B]`. It proves `|H| < B` for both `(a,b,d)` and
`(−d,−b,−a)`. The inputs may be arbitrary rationals in these ranges.

Write `H = b − rD`. The [face formula](../rational-three/Three.lean)
cancels the center squares and gives

```text
G(b,z) = max(|b|,|z|) (b − z)
D = (d² − a²)/4 + (G(b,a) + G(b,d))/2.
```

Both speeds lie in `[B,11B/10]`. The jump to the small neighbor lies
in `[9B/10,12B/10]` and the jump to the far neighbor in `[2B,22B/10]`.
Multiplying the nonnegative bounds puts the sum of the two products
between `29B²/10` and `374B²/100`. Each neighbor square lies between
zero and `121B²/100`. Thus

```text
459B²/400 ≤ D ≤ 869B²/400
1377B/3200 ≤ rD ≤ 2607B/3200.
```

Subtracting this correction from the center gives the strict bound.
[Exact reflection](../rational-high-geometry/HighGeometry.lean)
negates the update and preserves its magnitude.

## Rounding error

`compactDyadic_three_range_error` assumes compact dyadic states,
`inBox first428Step (1/2) u` and `|H| < B`. It bounds the absolute
difference between the [operation-by-operation update](../rational-operation-rounding/OperationRounding.lean)
at 428 bits and the exact result by `q`. This applies separately to
either orientation whenever the premises hold.

The [endpoint formula](../rational-half-split/HalfSplit.lean) splits
on the correction magnitude. Up to and including `2^105`, the result
is `RN 428 H`. The [power bound](../rational-round-binade/RoundBinade.lean)
gives error at most `2^(106−428−1) = q`. Above that threshold the formula
rounds `H` to a grid of spacing `2q` and then applies `RN 428`.
[Grid stability and the nearest point bound](../rational-cross-round/CrossRound.lean)
remove the outer rounding and bound the remaining error by half the
spacing. The proof uses reflection only for exact magnitude.

## Diagnostic controls

[replay.py](replay.py) checks both neighbor orders `(X/B,b,−b)` and
`(−b,b,X/B)` and their reversed negations for `X ∈ {1,2}` and
`b ∈ {B,first428Lower}`. The [second center](../rational-first-428/First428.lean)
is `86538280975580460475508272153669`. These 16 evaluations supply
diagnostics only.

The Python controls compare the exact Fraction update with an integer
formula. Set `c = bB` and take `s = 1` for small left and `s = −1` for
small right. Before reflection the exact value in units of `q` is

```text
32 B² c − 3 [s (c² − X²) + 2c (3c − X)].
```

The [Fraction trace](../rational-operation-rounding/replay.py) rounds
each operation independently of Lean. Lean checks compactness, the half
box, strict magnitude, the scaled exact result, the flux difference and
the signed errors in both operations. Each evaluation returns the signed
output error in units of `q` and a Boolean for the checks.

For `X = 1` the following entries give rounded minus exact in units of
`q` before reflection. The correction is subtracted, so its error enters
the output with opposite sign.

| Center | Small field | Correction | Last subtraction | Output |
| --- | --- | --- | --- | --- |
| `B` | Left | −1 | 0 | +1 |
| `B` | Right | 0 | −1 | −1 |
| `first428Lower` | Left | −1 | 0 | +1 |
| `first428Lower` | Right | +1 | 0 | −1 |

The reversed negations give the opposite signs. At `X = 2` all three
errors vanish in every case.

## Offline replay

Use the [pinned toolchain](../../../lean/lean-toolchain) and previously
built [dependencies](../../../lean/lake-manifest.json). From the repository
root, set `LEAN_PATH` to the absolute package library directories and run

```sh
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-three-range-endpoint/replay.py
```

The driver loads and replays its [sole parent](../rational-next-verdict/replay.py)
once. It appends the proof, four axiom reports and 16 evaluations in the
same module. [Prefix checks](../rational-outer-order/replay.py) verify
lengths, SHA-256 digests and distinct command counts for all three pairs.
[Stage reconstruction](../rational-shared-precision/replay.py) checks
both concatenated streams. The [verifier](../rational-diagnosis/replay.py)
runs `lean -j1 -DwarningAsError=true --stdin` with a 3600-second timeout
and requires exit zero, empty stderr and byte-exact stdout.

The two private helpers and both public theorems report only
`propext`, `Classical.choice` and `Quot.sound`. The combined pins
describe assembly with the verified parent capture. Full Lean replay
is deferred to integration.

| Pair | Reports | Evaluations | Source bytes | Expected stdout bytes |
| --- | --- | --- | --- | --- |
| Parent | 1486 | 3493 | 6883645 | 171295 |
| Suffix | 4 | 16 | 20289 | 595 |
| Combined | 1490 | 3509 | 6903934 | 171890 |

| Pair | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Parent | `a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a` | `47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a` |
| Suffix | `4db02fe6474ccfe53294e2cec2295e24821426e55a4b314380e14e28267ddc85` | `316ed492ecc5d43207c26b0ff293da0eea0495d56478664d86e835230a5f731a` |
| Combined | `585679f759f6ef90e3f62604e7f7a2b526d39d9aa896a20e6e69ebd1b3953f79` | `f0243e1db896bd13db926a445031803bf92b302bdd9d6cae277f7ba8951d057c` |
