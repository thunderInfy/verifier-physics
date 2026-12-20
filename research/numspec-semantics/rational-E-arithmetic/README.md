# Step-three update errors at E

[The Lean proof](EArithmetic.lean) establishes
`NumSpec.Edge.compactDyadic_E_arithmetic` for every precision $p\ge427$.
Let $B=2^{106}$, $S=86538280975580460475508272153669$,
$r=3/2^{109}$ and $q=2^{-323}$. The
[guard](../rational-first-428/First428.lean) is $E=rS$.
Since $15S=16B+11$, the guard includes both signs of $S$ beyond the
[earlier limit](../rational-427-arithmetic/Arithmetic427.lean) of $2/5$.

For one compact dyadic triple $z=(a,b,d)$ in this box, the rounded
local update differs from the exact update by at most $32q$ in absolute
value. A nonzero difference requires
$|a|<5/2$ or $|b|<5/2$ or $|d|<5/2$. Each endpoint can use the theorem
independently. The corresponding triangle inequality budget for a gap
is $64q$. The [verdict proof](../rational-E-verdict/README.md) combines this
bound with exact gap estimates for the changed endpoint.

## Proof

A value at scale $k$ is an integer multiple of $2^{-k}$. If its magnitude
is strictly below $2^m$ and $m+k\le p$, the
[scaled integer rule](../rational-scaled-integer/ScaledInteger.lean)
makes rounding exact. The same rule fixes the constants $1/4$ and $1/2$.

* The box bounds each magnitude by $S$. Starting from the
  [compact state grids](../rational-dyadic-exact/DyadicExact.lean),
  `eArithFlux` checks each operation and uses
  [the sharp face bound](../rational-dyadic-sharp/DyadicSharp.lean)
  $3S^2/2<2^{213}$. Each face has scale at most 214.
* `eArithFaces` uses the [two difference estimates](../rational-high-arithmetic/HighArithmetic.lean).
  If either neighbor has magnitude below $5/4$, the difference is at
  most $(7S^2+4S+4)/4<2^{213}$ in magnitude at scale 214. Otherwise
  [both neighbors](../rational-penultimate-arithmetic/PenultimateArithmetic.lean)
  have scale 105. The center square cancels, giving scale 213 and a
  magnitude bound $2S^2<2^{214}$. Both cases fit in 427 bits.
* Widening $E$ to $1/2$ gives [strict bounds](../rational-dyadic-guard/DyadicGuard.lean)
  of $2^{107}$ on the exact correction and update. The
  [relative error](../rational-round-bounds/RoundBounds.lean) uses
  $2^{-p}\le2^{-427}$, so rounding the correction costs at most $8q$.
  The input to the last rounding has magnitude at most $2^{108}$ and
  costs at most $16q$ to round. Their sum fits the stated $32q$ bound.
* If all magnitudes are at least $5/2$, the compact numerator limit
  gives scale 104 even at equality. Both faces and their difference
  have scale 210. The step has scale 109, so the correction and update
  have scale 319. Since $319+107\le427$, both round exactly.

The proof compares bounds across precisions and assumes no monotonicity
of rounded values or decisions.

## Diagnostic cases

[The driver](replay.py) uses exact fractions and an independent
[nearest-even trace](../rational-operation-rounding/replay.py).
Lean evaluates each guard, the step and precision tests, the reduced
field limits and power-of-two denominators, both faces, their difference,
the correction and the final update. It checks the size and strict
small-field tests directly. The 44 cases include each reflection
$(-d,-b,-a)$, the coordinates $S-1$, $S$ and the rejected $S+1$,
coarse fields, a fine center and equality at $5/4$ and $5/2$.

For $e=1/B$, the table gives the signed errors in units of $q$ as
(correction, final subtraction, update). The first two entries subtract
the exact operation on its actual inputs from its rounded result.
The last entry compares the complete rounded update with the exact one.

| Triple | 427 bits | 428 bits | 429 and 450 bits |
| --- | --- | --- | --- |
| $(S,S,e)$ | $(0,-1,-1)$ | $(0,-1,-1)$ | $(0,0,0)$ |
| $(e,S,-S)$ | $(-1,0,1)$ | $(-1,0,1)$ | $(0,0,0)$ |
| $(-S,S,e)$ | $(1,0,-1)$ | $(1,0,-1)$ | $(0,0,0)$ |
| $(e,S,S)$ | $(-1,0,1)$ | $(0,1,1)$ | $(0,0,0)$ |

At 426 bits the face difference at $(e,S,-S)$ rounds up by $2^{-214}$.
This control and its reflection fall outside the precision hypothesis.
The specific signs and changes with precision are diagnostics.

## Offline replay

Use the [pinned toolchain](../../../lean/lean-toolchain) and
[locked dependencies](../../../lean/lake-manifest.json). Run from the
repository root with absolute prebuilt package directories.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project python3 -B research/numspec-semantics/rational-E-arithmetic/replay.py
```

The driver loads the [sole parent](../rational-428-directions/replay.py)
once. It checks the distinct command inventories and both byte streams
for each part. `checked_stage` reconstructs the suffix using the cached
combined replay. The three new reports cover both private helpers and
the public theorem, each with only `propext`, `Classical.choice` and
`Quot.sound`. The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1` with warnings as errors and a 3600 second timeout. Success
requires exit zero, empty stderr and byte-exact stdout.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1294 | 2573 | 4698121 | 145229 |
| Suffix | 3 | 44 | 140902 | 528 |
| Combined | 1297 | 2617 | 4839023 | 145757 |

| Part | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `ff1c1301880f62a68dfb1cc03d738f02a83a7502f9435f658bfc6810a343eaa6` | `cd67216883435257e76060b7dacfb96a18cd364ed82b88e00bd586573978f9e7` |
| Suffix | `251217394f1ecb150751e0d4078bf74ac757115a9c53f5a3d2d3456c37b28101` | `fe98a4d2e0bf7cfe121242a7c03fe31003fadf4e3b64cbeb81de1f4d2e7d38b5` |
| Combined | `b92478a983459b9400f449aee3853007bb41efed3018e609600ba66a376332ca` | `741138d3aebf518d4fbdd14122edc0d880a05a541de987604504f690409942a4` |
