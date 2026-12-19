# Where the Burgers CFL radius is lost

For a real flux F, take the four unit observations

```text
A = F(1,0)    B = F(0,−1)    C = F(−1,1)    W = F(1,−1).
```

Assume [`Interpolation.Admissible`](../interpolation/Interpolation.lean),
so A,B ≥ 1/2, C ≤ 0 and W ≥ max(A,B). Put h = W − A − B and d = |A − B|.
The radius c measures order preservation of the update
x − λ(F(x,r) − F(l,x)) on the box λ|l|, λ|x|, λ|r| ≤ c for every λ > 0,
as in [`UnderCFL`](../rigidity/Rigidity.lean).

## Three nested classes

All fluxes satisfy Burgers consistency F(x,x) = x²/2 for every real x
and match the four observations. When **h ≥ 0**, [`Comparison.radii`](Comparison.lean)
gives three attained greatest radii in increasing order.

| Allowed fluxes | Greatest c | Reciprocal |
| --- | --- | --- |
| The [positive-part interpolant I](../interpolation/README.md) alone | 1/J | J = W + d − C |
| All matches with one homogeneous quadratic on the closed shock quadrant | 1/S | S = W + max(d,−C) |
| All real matches | 1/M | M = max(2 max(A,B), W − C, W + d − 1/2) |

For all admissible data, the [unrestricted reciprocal](../four-data/README.md) is
M = max(2A, 2B, A + B − C, W − C, W + |A − B| − 1/2).
When h ≥ 0, W ≥ A + B, so W − C ≥ A + B − C. The table drops
A + B − C and combines 2A and 2B as 2 max(A,B).

The middle class requires F(p,−r) = αp² + βr² + γpr for all p,r ≥ 0,
including both axes. There is no shape restriction elsewhere, no global
homogeneity requirement and no additional matching condition at other scales.
The observations force (α,β,γ) = (A,B,h) by
[`Sector.coefficients`](../four-sector/Sector.lean). For I the positive
parts reduce directly to I(p,−r) = Ap² + Br² + hpr
(`shock_formula`, `quadratic`). This proves the first inclusion.
Dropping the quadrant condition gives the second.

In Lean, J and M come from `Interpolation`, and `Comparison.S` is
`Sector.S` evaluated at (2A−1, 2B−1, −2C, W). The proof translates
`Sector.Matches` at unit scale to `Interpolation.Matches` together with
consistency, the CFL condition and `Sector.Quadratic`.

For **h < 0**, neither I nor any match in the middle class has a positive
radius. The unrestricted class still attains its positive greatest radius
1/M with the full M (`negative_h`). For (3/4, 3/4, −1/2, 3/4), h = −3/4
and A + B − C = 2, so M = 2. The table’s reduced formula would give 3/2.
The unrestricted radius is therefore 1/2, while neither restricted class
admits a positive radius ([`Sector.separation`](../four-sector/Sector.lean#L251)).

## Exact losses in reciprocal radius

For h ≥ 0 the two costs are nonnegative. Theorems `formula_gap`,
`sector_gap` and `decomposition` give

```text
J − S = min(d,−C)
S − M = min(h, max(0,d+C), 1/2)
J − M = min(d,−C) + min(h, max(0,d+C), 1/2).
```

The first difference follows by replacing max(d,−C) in S with d + (−C)
in J. Thus J = S exactly when A = B or C = 0 (`formula_eq_iff`).
The second difference specializes [`Sector.gap`](../four-sector/Sector.lean).

Both costs can occur for the same data. For (5/4, 1/2, −1/4, 2), we have
d = 3/4 and h = 1/4. The reciprocal radii J = 3, S = 11/4 and M = 5/2
show that each restriction adds 1/4.

## Two sharp examples

* **Quadrant restriction.** The bound (1/S)/(1/M) ≥ 4/5 from
  `Sector.ratio` is attained precisely at (1, 1/2, 0, 2) and its swap
  (1/2, 1, 0, 2) by `ratio_eq_iff`. Here J = S = 5/2 and M = 2.
  Choosing I costs nothing further.
* **Interpolant choice.** For (t + 1/2, 1/2, −t, t + 1) with t ≥ 0,
  `family` gives h = 0, S = M = 1 + 2t and J = 1 + 3t.
  The quadrant restriction costs nothing. The ratio (1/J)/(1/S)
  equals (1 + 2t)/(1 + 3t), approaching 2/3. For every admissible
  observation with h ≥ 0, `Interpolation.relative_bound` and 1/S ≤ 1/M
  imply 1/J > (2/3)(1/S) (`formula_relative_bound`). For each r > 2/3,
  `formula_sharpness` takes t = 1/(3r − 2) to obtain 1/J < r(1/S)
  while S = M.

To see why the first example exhausts equality, put g = S − M.
Equality gives S = 5g. The gap formula and C ≤ 0 give g ≤ h, g ≤ d
and g ≤ 1/2. Hence

```text
S ≥ 2 min(A,B) + 2d + h ≥ 1 + 2d + h ≥ 1 + 3g ≥ 5g.
```

Each inequality must be tight, so g = d = h = 1/2 and min(A,B) = 1/2.
This fixes max(A,B) = 1 and W = 2. Since max(0,d+C) ≥ 1/2, we get
C = 0. Conversely those values give g = 1/2 and S = 5/2.

## Focused offline replay

From the repository root with the pinned toolchain and cached dependencies,
run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/four-comparison/replay.py
```

The [driver](replay.py) uses absolute library directories in `LEAN_PATH`
or discovers them under `lean/.lake/packages/*/.lake/build/lib/lean`.
It selects `lean/lean-toolchain`, assembles the common sources once, then
appends the sector, interpolation and comparison proofs. It runs
`lean -j1 -DwarningAsError=true --stdin` and checks 83 common, 12 sector,
13 interpolation and 12 comparison reports exactly once each by name in order.
Warnings, extra output and axioms outside `propext`, `Classical.choice` and
`Quot.sound` fail the replay.
