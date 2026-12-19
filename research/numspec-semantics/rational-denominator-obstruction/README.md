# Step denominator for simultaneous rounded hits

[NumSpec.Edge.denominator_obstruction](DenominatorObstruction.lean) proves
`3799999999999999999999999999999945 ≤ r.den` for the two one-unit center
pairs below. The denominator is reduced. There is no numerator cap.

| First triple u | Second triple v |
| --- | --- |
| `(-x, x, -x)` | `(-x, x+1, -x)` |
| `(x, -x-1, x)` | `(x, -x, x)` |

Assume positive rational r, positive integral x, `3rx < 1`,
`r(x+1) ≤ heightProposal` and `1 < 2^108 (r(3x+1) − 1)`. The same row
must give a strictly smaller index at v than at u at both 106 and some
natural precision `p < 106`. The [local flux update](../Checker.lean)
uses exact arithmetic. Only its completed outputs are rounded on the
[uniform absolute grid](../rational-proposal-rounding/ProposalRounding.lean)
by `floor(2^(p+1) z + 1/2)`, with ties upward.

The result is conditional. It leaves the equality case `3rx = 1`, the
reduction from general triples and the derivation of integrality open
here. It proves no list minimum or upper bound.

## Proof

Write `D = 10^32 − 2`, `S = 2^108`, and `b₀ = 38D + 21`. The
[height proposal](../rational-probe-height/ProbeHeight.lean) is
`(D+1)/(3D)`. Write `r = n/b` in lowest terms and set `k = b − 3nx`.
Multiplication by b in the three inequalities gives

```text
1 ≤ k
(3n − k)D ≤ b < S(n − k).
```

If `b < b₀` then `3n − k ≤ 38`. Integer arithmetic forces `k = 1` and
`10 ≤ n ≤ 13`. At 13, `b = 39x + 1` and `b ≥ 38D`. The first integer
in that residue class at or above `38D` is already `b₀`.

For each remaining n put `C = 2/(9n)` and `L = (3n − 1)D`. Expanding
the [interface fluxes](../rational-three/Three.lean) gives the first row
outputs `A = x/3 + C − C/b` and `B = A − (n−1)/b`. The second row gives
`−B` and `−A`.

Each hit supplies a [separating boundary](../rational-output-comparison/OutputComparison.lean).
At scale S the coarser boundary is an even integer and the 106 boundary
is odd. Both lie in `[SB, SA]` after negating the boundaries for the
second row. Closing the endpoints preserves this necessary condition.

For any integer z there, `3z − Sx` is integral. Since `b ≥ L > 0`,

```text
F < 3S(C − (C+n−1)/L) ≤ 3z − Sx < 3SC < F+4.
```

| n | F |
| --- | ---: |
| 10 | 21634570243895115118877068038414 |
| 11 | 19667791130813741017160970944012 |
| 12 | 18028808536579262599064223365344 |

Lean checks the two outer strict inequalities by `decide +kernel`.
Only three consecutive integers remain. Distinct z values give images
at least three apart, which is impossible.

## Offline replay

From the repository root, use the [pinned toolchain](../../../lean/lean-toolchain)
and an absolute path to the prebuilt packages.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-denominator-obstruction/replay.py
```

The [driver](replay.py) keeps the [minimum replay](../rational-output-minimum/replay.py)
once as the exact module and transcript prefix with 601 reports, 404
evaluations and 62,173 transcript bytes. It checks inventories and
duplicates, then requires success from `lean -j1 -DwarningAsError=true --stdin`,
exact stdout and empty stderr. The total is 608 reports and 408 evaluations.
All six private helpers and the public theorem use only `propext`,
`Classical.choice` and `Quot.sound`.

Python checks the small candidate set, congruences and residual floors.
Independent `Fraction` calculations evaluate both fluxes and all indices
from 0 through 106 at the first eligible denominator for each numerator
and both signs. At 10 only 106 hits. At 11 and 12 only 105 hits.
At 13 with `b = b₀` and `x = (b₀−1)/39`, both 105 and 106 hit.
Four Lean evaluations check the exact outputs, denominator and last
two comparisons at 10 and 13. The controls supply no proof premises.
