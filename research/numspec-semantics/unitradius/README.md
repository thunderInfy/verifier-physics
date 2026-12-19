# Burgers fluxes attaining CFL one on eight cones

For a rational [fan table](../fan/Compile.lean) with
`D true true = D false false = 1/2`, the three-point update is monotone
at CFL one exactly when the compiled flux has the following form for
a unique rational θ in [0, 1].

```text
U = max(p, 0)²      V = max(-q, 0)²
F(p,q) = (max(U,V) + θ min(U,V)) / 2
θ = 2 F(1,-1) - 1
```

This is the segment from Burgers Godunov (θ = 0) to Engquist–Osher
(θ = 1), since max(U,V) + min(U,V) = U + V. The formula includes
the axes, the diagonals and the origin. The [discovery bound](../discover/Burgers.lean)
gives a sharp radius of at most one for every consistent compiled table.

## Statements

All names below are in `NumSpec.UnitRadius`.

* [Bounds.lean](Bounds.lean) proves `consistent_iff`, equating the two
  specified entries with `eval x x (Fan.compile t) = x ^ 2 / 2` for every
  real x. The inequalities `forward_iff` and `reverse_iff` express both
  center checks in the original cone indices.
* [Segment.lean](Segment.lean) proves `mono_iff`. Given `Consistent t`,
  `MonotoneUnderCFL (Fan.compile t) 1` holds iff there is a unique rational
  θ in [0, 1] with `t = segment θ`. The theorem `parameter` recovers θ
  from a single sample. Given `Discover.burgers (Fan.compile t) = .accepted d`,
  `radius_iff` gives exactly the same characterization of `d.radius = 1`.
* [Formula.lean](Formula.lean) proves `eval_segment` on all real pairs,
  `table_iff_formula` by injectivity of the compiler's semantics and
  `formula_iff` for monotonicity at one.
* [Transfer.lean](Transfer.lean) proves `accepted_iff_formula` for every
  expression accepted by discovery via [normalization](../reconstruct/Normalize.lean).
  For any `Pipeline.run bytes = .certified d v`, `certified_file` gives
  the decoded flag and tree and the equivalent condition on its real
  meaning for `d.radius = 1`. The [pipeline's layouts and grammar](../pipeline/README.md)
  delimit this file result.
* [Examples.lean](Examples.lean) proves `segment_radius` for every θ in
  the interval. In `interior`, θ = 1/3 gives F(2,-1) = 13/6 and radius
  one. In `mixed_matters`, changing just `B true false true` from 1 to
  1/2 preserves all eight ray values and loses monotonicity at one.

## Coordinates and proof

The signs i and j and the order of the magnitudes select a closed cone.
The flag k is true on a left-dominant cone and false on a right-dominant
cone. Either order applies on a tie. With axis weight x = ||p| − |q||
and diagonal weight y = min(|p|, |q|), the piece is A x² + B xy + D y².
Here A is `t.A k (if k then i else j)`, B is `t.B i j k` and D is `t.D i j`.
The characterization fixes every entry.

| Entry | Value |
| --- | --- |
| A left +, A right − | 1/2 |
| A left −, A right + | 0 |
| D ++, D −− | 1/2 |
| D −+ | 0 |
| D +− | (1 + θ)/2 |
| B on each cone | twice its A |

Assume monotonicity at one. Sharpness and the upper bound force the
discovered radius to be one. The lower check then supplies nonnegative forward
and reverse bounds M,N whose sum is at most one for each center sign
at unit magnitude. Reversing exchanges the two signs, flips dominance
and negates the polynomial. On ++ with left dominance, the diagonal
slopes are B and B − 1. Nonnegativity forces B ≥ 1, so M(+,1) = 1 and
N(+,1) = 0. On −− with right dominance the reverse slope saturates,
giving M(−,1) = 0 and N(−,1) = 1.

On the first of these cones the axis inequalities give 2A ≤ 1 and
2A − B ≥ 0, fixing A = 1/2. The remaining same-sign tests fix the
other axes. On −+ the two diagonal slopes vanish, so D = 0. On +−
with left dominance the axis and diagonal inequalities give B ≥ 1
and B ≤ 1, then 0 ≤ 2D − 1 ≤ 1. Applying the slope tests in both
orders fixes all mixed terms. No symmetry or splitting is assumed.

For sufficiency, take the same four unit bounds and set every
zero-center bound to zero. Both checks reduce to the parameter bounds,
so `Center.glue` proves monotonicity. The formula follows by the closed
cone cover and `Fan.eval_compile`.

The class consists of rational homogeneous quadratic pieces agreeing
on the shared rays of this partition. Monotonicity uses the signed CFL
box and all positive real step ratios in [Checker.lean](../Checker.lean).
The result makes no assertion for unrestricted fluxes, other partitions
or convergence of a scheme.

## Replay

From the repository root with the [pinned Lean](../../../lean/lean-toolchain)
and matching dependencies already built, run

```sh
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/unitradius/replay.py
```

[The replay](replay.py) reuses discovery's source assembly and axiom
allowlist. It uses an existing `LEAN_PATH` of absolute library paths
or the package libraries under `lean/.lake/packages`. One
`lean -j1 -DwarningAsError=true --stdin` invocation checks the in-memory
module. The driver checks every axiom report, requires the named results,
and allows only `propext`, `Classical.choice` and `Quot.sound`.
