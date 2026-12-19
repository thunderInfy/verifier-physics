# First decoded prefix refuting the local Rusanov CFL bound

For [`Paper.spec`](../Checker.lean) at `c = 1/2`, the minimum state height
is **3** and the first successful prefix has **12** entries.
[`paper_height_and_prefix_iff`](First.lean) pairs two independent thresholds
for natural numbers `H` and `B`.

* [`paper_min_height_iff`](../rational-height/Height.lean) gives a failing
  list of height at most `H` exactly when `3 ≤ H`. Height bounds the numerator
  magnitude and positive denominator of each state. We can choose the states
  freely. Every list of height at most 2 is safe.
* [`paper_first_prefix_iff`](First.lean) says that
  `searchQuadratic Paper.spec (levels B)` returns a witness accepted by
  `check Paper.spec` exactly when `12 ≤ B`. This threshold depends on the
  [pinned decoder](../../../lean/lake-manifest.json).

## Why the twelfth entry matters

[`levels B`](../rational-search/Search.lean) decodes indices `0` through
`B − 1`, replacing failed decodes with zero. Repetitions count toward `B`.

```text
index   0  1  2   3  4     5  6  7    8  9    10   11
state   0  0  0  −1  0  −1/2  0  1  1/2  0  −1/3  1/3
```

At `B = 11`, index 10 has supplied `−1/3`. The magnitudes `1/3` and
`1/2` have ratio `2/3`, so the [spacing bound](../rational-spacing/Spacing.lean)
only guarantees safety through `1/(1 + 2·(2/3)) = 3/7`. It loses the sign
information that `+1/3` is still missing. A kernel computation checks the
six distinct states at `1/2`. By
[`searchQuadratic_none_iff`](../rational-levels/Levels.lean), absence of a
witness proves order preservation for every positive real step ratio
satisfying both box conditions. This covers all shorter prefixes by
[restriction](../rational-refine/Refine.lean).

Index 11 supplies `+1/3`, completing `[−1/3, 1/3, 1/2]`. All three states
fit height 3. By [`local_three_iff`](../rational-three/Three.lean) their
sharp cutoff is `(1/2)/(1/2 + 2·(1/3)) = 3/7 < 1/2`. Every longer prefix
contains the same three states, so each search succeeds.

## An ordered move by hand

Take `λ = 1` and hold both neighbors at `a = −1/3`. Raising the center gives

```text
u = (−1/3, 1/3, −1/3) ≤ v = (−1/3, 1/2, −1/3).
```

Both triples satisfy the box condition since every magnitude is at most
`1/2`. In the local flux
`F(p,q) = (p² + q²)/4 − max(|p|,|q|)·(q − p)/2`, the square terms cancel
in `F(b,a) − F(a,b)`. For both centers the maximum magnitude is `b`, giving

```text
H(a,b,a) = b − (F(b,a) − F(a,b)) = b − b·(b + 1/3)
H(u)     = 1/3 − (1/3)·(2/3) = 1/9
H(v)     = 1/2 − (1/2)·(5/6) = 1/12.
```

The update drops by `1/36`. This move exhibits the failure. The theorem
leaves open which accepted witness the [search](../rational-quadratic/Quadratic.lean)
returns first.

## Offline replay

Set `LEAN_PATH` to the absolute library directories of the pinned prebuilt
packages, separated by colons. From the repository root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-first/replay.py
```

[The replay](replay.py) appends [Refine](../rational-refine/Refine.lean)
and [First](First.lean) to the [height module](../rational-height/replay.py)
and runs `lean -j1 -DwarningAsError=true --stdin`. It checks the entire
transcript in order, including 80 inherited axiom reports, four refinement
reports, both new reports and all ten inherited evaluations. Mapping
`check Paper.spec` over the two boundary searches gives `none` at 11 and
`some true` at 12.
