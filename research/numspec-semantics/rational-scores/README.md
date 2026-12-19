# Rational flux scores at the maximal CFL ratio

[Scores.lean](Scores.lean) extends [Search.lean](../rational-search/Search.lean)
in `NumSpec.Edge`. Fix a claim with flux `F` and bound `c`, and increase one
coordinate from `x` to `y` with `x < y`. The [candidate](../rational-search/Search.lean)
uses `c / M`, where `M = max(max(|x|, |y|), max(|a|, |b|))` is positive.
For `c > 0`, [boxes_iff](../rational-edge/Edge.lean) makes this the largest
admissible ratio for the pair. The [checker](../Checker.lean) rejects every
candidate with `c ≤ 0`.

The executable scores are `L(a) = F(a,x) − F(a,y)` (`leftScore`) and
`R(b) = F(y,b) − F(x,b)` (`rightScore`). At the candidate ratio, acceptance
is equivalent to `c > 0` together with the corresponding strict inequality.

| Theorem | Endpoints | Inequality |
| --- | --- | --- |
| `center_iff` | `(a,x,b) → (a,y,b)` | `(y − x) M < c (L(a) + R(b))` |
| `left_iff` | `(x,a,b) → (y,a,b)` | `F(y,a) < F(x,a)` |
| `right_iff` | `(a,b,x) → (a,b,y)` | `F(b,x) < F(b,y)` |

By `center_dominates`, an accepted center candidate stays accepted with
neighbors `p,q` whenever `L(a) ≤ L(p)`, `R(b) ≤ R(q)` and
`max(|p|, |q|) ≤ max(|a|, |b|)`. The new pair uses its own maximal ratio.

## Offline replay

From the repository root, set `LEAN_PATH` to the colon-separated absolute
library directories of the [pinned](../../../lean/lean-toolchain) prebuilt
packages and run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-scores/replay.py
```

[replay.py](replay.py) runs `lean -j1 -DwarningAsError=true --stdin` and
requires exactly the 13 inherited axiom reports followed by the six new
reports in declaration order. Each lists only `propext`, `Classical.choice`
and `Quot.sound`. Kernel examples check all three placements, a center tie
and a zero bound.
