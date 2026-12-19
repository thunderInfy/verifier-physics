# A positive-part Burgers interpolant

For any real observations A, B, C, W at (1, 0), (0, −1), (−1, 1), (1, −1),
respectively, set P(x) = max(x, 0). The flux in [Interpolation.lean](Interpolation.lean) is

```text
E = (P(p)² + P(−q)²)/2
R = P(p)P(−q)          Q = P(−p)P(q)
G = P(p − P(q))²       H = P(−q − P(−p))²
I(p,q) = E + (A − 1/2)(G − R) + (B − 1/2)(H − R) + C Q + (W − 1)R.
```

In `NumSpec.Rigidity.Interpolation`, `consistent` proves I(x,x) = x²/2
and `observations` proves all four equalities (`Matches`) without hypotheses.
We study this real function directly. The results concern order preservation
of the [three-state update](../rigidity/Rigidity.lean) on the CFL box.
They make no claims about parsing, compilation or numerical convergence.

## Exact CFL classification

Assume `Admissible`, meaning A, B ≥ 1/2, C ≤ 0 and W ≥ max(A,B). Write

```text
a = 2A − 1       b = 2B − 1       z = −2C
h = W − A − B    d = |A − B|      J = W + d − C
M = Four.M a b z W.
```

For c > 0, `underCFL_iff` proves that I satisfies `UnderCFL` exactly when
h ≥ 0 and c ≤ 1/J. For p ≥ 0 we have I(p,−1) = B + A p² + h p.
If h < 0, moving from 0 to p = −h/(2A) decreases this value by A p²
(`negative_h_loss`), contradicting left monotonicity.

Suppose h ≥ 0. Start with [`Joint.flux`](../rigidity/joint/Joint.lean)
at parameters (max(a,b), a, b, 0), with reciprocal bound 2 max(A,B).
Adding h R and (−C)(−Q) gives I. In a box of radius s each unscaled
correction has the required neighbor monotonicities and center loss at most

```text
s [(P(y) − P(x)) + (P(−x) − P(−y))] = s (y − x)    for x ≤ y.
```

We apply the [product bound](../four-data/Four.lean) twice. The second
application uses F(p,q) ↦ −F(q,p), which exchanges the update's neighbors
and takes R to −Q. The reciprocal bound is now 2 max(A,B) + h − C = J.

For necessity when A ≥ B, fix both neighbors at −1 and move the center
from 1 − ε to 1. The flux difference increases by ε(J − A ε). Reflection
exchanges A and B for the other case. If 1/c < J, taking
ε = min(1, (J − 1/c)/(2 max(A,B))) contradicts the center bound.

## Comparison with the optimum

For admissible data, `optimum_isGreatest` specializes
[`Four.radius_isGreatest`](../four-data/README.md) to unit scale. The
greatest radius over all consistent real fluxes matching the four values
is 1/M, with no regularity assumptions. For h ≥ 0, `radius_isGreatest`
gives 1/J for I. Expanding the maxima and subtracting gives

```text
M = max(2 max(A,B), W − C, W + d − 1/2)
g = J − M = min(d, h − C, 1/2 − C).
```

* `reciprocal_loss` proves the identity for g. By `optimal_iff`, I attains
  1/M exactly when A = B or both h = 0 and C = 0.
* Since J = 2 min(A,B) + 2d + h − C ≥ 1 + 3g, `three_mul_bound` gives
  3M ≥ 2J + 1 and `relative_bound` gives 1/J > (2/3)(1/M).
* For t ≥ 0, `family` takes (t + 1/2, 1/2, −t, t + 1), giving h = 0,
  J = 1 + 3t and M = 1 + 2t. For every r > 2/3, `sharpness` uses
  t = 1/(3r − 2) to get 1/J < r(1/M).
* `separation` gives the two greatest radii 2/5 and 1/2 at (1, 1/2, −1/2, 3/2).

## Focused offline replay

From the repository root with the pinned toolchain and cached dependencies, run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/interpolation/replay.py
```

[`replay.py`](replay.py) uses absolute library directories in `LEAN_PATH`
or defaults to `lean/.lake/packages/*/.lake/build/lib/lean`. It runs
`lean -j1 -DwarningAsError=true --stdin` on one assembled module and
requires exactly 83 inherited and 13 new axiom reports in order. Only
`propext`, `Classical.choice` and `Quot.sound` are allowed.
