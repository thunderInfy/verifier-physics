# Step nine at 427 bits

[`compactDyadic_next_nine_verdict`](NineNext.lean) proves that
`checkRounded 427` and `check` give the same Boolean for
`Paper.localFlux` on every compact dyadic witness with step
`r = 9/2^109` and guard `c ≤ 801/2000`. This includes equality at
the upper endpoint. The theorem makes no claim about other steps,
other precisions or the largest possible guard.

## Why a changed output cannot change the verdict

Both checks use the same step, box and order tests.
[Outer monotonicity](../rational-outer-order/OuterOrder.lean) rules out
a strict drop in either check when the centers agree. For increasing
centers, `nineNextDrop` compares the two strict drops directly.

Suppose they disagree. At least one endpoint has a changed output.
Since `801/2000 < 13/32`, [wide localization](../rational-427-wide-arithmetic/WideArithmetic427.lean)
gives a field of magnitude below `5/4` at that endpoint. Write its
triple as `(a,b,d)` and let `M = (801/2000)/r`. All three magnitudes
are at most `M`. The small one is at most `M/1000`, so
`|b−a| + |b−d| ≤ 3001 M/1000` whichever field is small.

In the [flux difference](../rational-three/Three.lean) the center
squares cancel. The remaining difference of squares has magnitude
at most `M²` and each speed is at most `M`. For either sign of the
center, `nineNextDiff` and `nineNextHigh` bound the correction by

```text
|r · center214Delta(a,b,d)|
  ≤ r (M²/4 + M (3001 M/1000)/2)
  ≤ r (1751/1000) M² < 2^104.
```

The wide arithmetic proof gives exact faces and an exact difference
on the mesh `2^(-214)`. The correction and final subtraction both
lie on the mesh `2^(-323)`. The [fixed-point bound](../rational-427-arithmetic/Arithmetic427.lean)
at `323 + 104 = 427` makes the correction exact. A changed final
subtraction therefore requires an exact output of magnitude above
`2^104`.

For the gap, `nineNextGap` uses the larger radius
`S = (13/32)/r = 13·2^106/36`. It satisfies `19 S/32 < 2^104` and
`49 S/10 < 2/r − 1/11`. The small field and large output at the
same endpoint now give the [two-neighbor estimate](../rational-427-eleven/Eleven427.lean)
`eleven427_sum`, which takes a general step. [Center spacing](../rational-verdict-margins/VerdictMargins.lean),
[the center secant](../rational-427-secant/Secant427.lean) and outer
monotonicity give an exact increase of at least `2^(-219)`.
But the wide error bound is `2^(-300)` per endpoint, so
[`threeLocGap`](../rational-three-localization/ThreeLocalization.lean)
limits the absolute gap under disagreement to `2^(-299)`.
These bounds contradict each other.

## Rational controls

[replay.py](replay.py) uses the [Fraction operation trace](../rational-operation-rounding/replay.py)
through the [step-nine endpoint check](../rational-79-verdict/replay.py).
The evaluations are diagnostics only. Set `B = 2^106`, `U = 2^(-109)`,
`q = 2^(-323)` and `T = 28846093658526820158502757384557`.
The two compact pairs have lower triple `(X/B,T−1,k/2−T)` and upper
triple `((X+5)/B,T,k/2−T)`.

| k | X | Upper minus lower update in units of q |
| --- | --- | --- |
| 2 | −18028808536579262599064223365351 | −85 |
| 4 | −99158446951185944294853228509410 | 365 |

The driver tests each pair at 427, 428 and 429 bits, both directly
and after reversing the endpoints and mapping `(a,b,d)` to
`(−d,−b,−a)`. Both updates are exact in these twelve cases.
Two more evaluations at 427 bits use `(T−1,T−1,1/B)` and
`(T−1/2,T−1/2,1/B)` in both orientations. Each final subtraction
moves by `q` in the direct pair and by `−q` after reflection.
The verdict stays false.

Lean checks compactness, order, both exact and rounded outputs,
signed gaps, both boxes and both verdicts against the rational
calculations. Each case tests the product
`rT = first428E + 6U`, one cell `2^(-215)` below it and `801/2000`.
Just below the product one endpoint of each near tie fails its box.
At the product and the closed guard both pass, and the negative
gap gives a strict drop.

## Offline replay

Use the [pinned toolchain](../../../lean/lean-toolchain) and
[locked dependencies](../../../lean/lake-manifest.json) already built.
Set `LEAN_PATH` to the absolute package library directories. From the
repository root the full integration command is

```sh
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-nine-next/replay.py
```

The driver loads [its sole parent](../rational-next-verdict/replay.py)
once and calls its replay once. It appends the proof, five axiom
reports and fourteen evaluations to the same Lean module.
[`check_prefix`](../rational-outer-order/replay.py) checks distinct
commands, counts, byte lengths and SHA-256 digests.
[`checked_stage`](../rational-shared-precision/replay.py) rebuilds
the suffix and checks both concatenated streams.
The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 3600-second timeout.
It requires exit zero, empty stderr and byte-exact stdout.

The four private helpers and the public theorem report only
`propext`, `Classical.choice` and `Quot.sound`. The inventories below
describe the assembled source and expected output. Full combined
Lean execution is deferred to integration.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | --- | --- | --- | --- |
| Parent | 1486 | 3493 | 6883645 | 171295 |
| Suffix | 5 | 14 | 67321 | 595 |
| Combined | 1491 | 3507 | 6950966 | 171890 |

| Part | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a` | `47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a` |
| Suffix | `e5f45ddc7bf132a297bb91f38f43405e41da6f3d1022b1f4a4773549c00f3256` | `286e2816b6e1fcb975f9f688a62390c40e0ca58a3b3c348d421ce1411ed75f95` |
| Combined | `f5f5bfc3851c076a9d1b5a2a7c4b9899ae819ab84f46c01cea2b081d27859732` | `a761ed0fcfd57fcad50829854fdfbb7c081426a0bcf9f087a5f862bd58c30eb5` |
