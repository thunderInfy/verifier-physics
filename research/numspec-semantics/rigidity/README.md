# Rigidity of a consistent Burgers flux near CFL one

[The proof](Rigidity.lean) in `NumSpec.Rigidity` takes any function
`F : ℝ → ℝ → ℝ` and any real `c > 0`. It assumes just two properties.

* `Consistent F` means `F(x,x) = x²/2` for every real x.
* `UnderCFL F c` means that for every real λ > 0 the update
  `b − λ (F(b,d) − F(a,b))` preserves componentwise order between
  triples (a,b,d) in the box λ|state| ≤ c.

The second property uses `Triple`, `inBox` and `ordered` from
[Checker.lean](../Checker.lean). For `F p q = eval p q f`,
`underCFL_eval_iff` identifies it with `MonotoneUnderCFL f c`. The results
require no representation or regularity assumptions on F.

## Bounds

`UnderCFL.cfl_le_one` proves **c ≤ 1**. Write M = max(|p|, |q|) and
D = (1/c − 1) M². The following bounds hold for every admissible c > 0.

| Region | Value at c = 1 | Absolute error from that value | Theorem under `UnderCFL` |
| --- | --- | --- | --- |
| p, q ≥ 0 | p²/2 | ≤ D/2 | `nonneg_bound` |
| p, q ≤ 0 | q²/2 | ≤ D/2 | `nonpos_bound` |
| p ≤ 0 ≤ q | 0 | ≤ D | `mixed_bound` |

`UnderCFL.rigidity` gives all three identities at c = 1. The regions include
their boundary axes. We make no assertion about the value in the open shock
quadrant p > 0 > q or about optimality of the error constants.

## Proof idea

Choose λ = c/R for R > 0. A large enough R lets us vary either outer
state in isolation, so F is nondecreasing in its first argument and nonincreasing
in its second (`left_mono` and `right_anti`). Moving the center
from x to y ≥ x with all four states in [−R,R] gives `center`,

```text
c (F(y,d) − F(x,d) + F(a,x) − F(a,y)) ≤ R (y − x).
```

For 0 ≤ x ≤ y, take R = y and outer states (−y,0). Also move the center
from −y to −x with outer states (0,x). The y = 0 case is equality.
Adding cancels F(−y,x), giving `J_step` for the function

```text
J(t) = F(t,0) + F(0,−t) − F(−t,t),
c (J(y) − J(x)) ≤ 2y (y − x).
```

Thus g(t) = c J(t) − t² has increments bounded above by (y − x)².
The lemma `quadratic_increment` bisects every subinterval n times.
Adding the bounds on the pieces divides the original quadratic bound
by 2ⁿ. Since powers of two are unbounded, g cannot increase.
With J(0) = 0 this gives c J(t) ≤ t² for t ≥ 0 (`J_upper`).

By consistency and outer monotonicity, the three terms

```text
F(t,0) − t²/2,    F(0,−t) − t²/2,    −F(−t,t)
```

are nonnegative (`defects_nonneg`). Their sum is J(t) − t², so
J(t) ≥ t² (`J_lower`) and the sum is at most (1/c − 1)t²
(`defect_sum_le`). Taking t = 1 gives the CFL bound. For p ≤ 0 ≤ q,
F(−M,M) ≤ F(p,q) ≤ 0 gives the mixed estimate.

For 0 ≤ p ≤ q fix the outer states (p,0). The center inequality with
R = y now bounds increments of g(t) = c (F(t,0) − F(p,t)) − t²/2
on [p,q] by (y − x)²/2. Bisection gives g(q) ≤ g(p). Applying this
first on [0,p] with left state zero and using F(0,p) ≤ 0 gives
c F(p,0) ≤ p²/2 (`axis_upper`). Substituting this and F(q,0) ≥ q²/2
into g(q) ≤ g(p) yields c (p²/2 − F(p,q)) ≤ (1 − c) q²/2.
Here F(p,q) ≤ F(p,p) by outer monotonicity. For 0 ≤ q ≤ p, use p²/2 ≤ F(p,q) ≤ F(p,0) directly.
Reflection sends F to (p,q) ↦ F(−q,−p) and preserves both hypotheses,
giving the nonpositive estimate.

## Offline replay

From the repository root, with the pinned toolchain and prebuilt packages, run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rigidity/replay.py
```

[The driver](replay.py) defaults to `lean/.lake/packages/*/.lake/build/lib/lean`.
Set `LEAN_PATH` to a path-separated list of absolute library directories to
override it. It combines the imports, checker, proof and axiom queries into
one module and runs the pinned `lean -j1 -DwarningAsError=true --stdin`.
It checks every expected report by name and allows only `propext`,
`Classical.choice` and `Quot.sound`.
