# Exact fourth-value interval for optimal local Rusanov matches

For any t > 0, consider consistent real Burgers fluxes F that match local
Rusanov at (t, 0), (0, −t) and (−t, t). Their greatest matching CFL number
is 1/2. Among fluxes attaining it, the possible fourth values are exactly

```text
3t²/4 ≤ F(t, −t) ≤ 3t²/2.
```

The three observations at that single scale suffice for both bounds.
For each k in [3/4, 3/2], one fixed optimal flux matches all three and
gives F(t, −t) = k t² at **every** t > 0. Local Rusanov's own fourth
value is the upper endpoint. Matching the three observations at optimal
CFL therefore leaves room for disagreement at the fourth point.

## General observations and scope

Write the [three observations](../rigidity/joint/README.md) as
`Joint.Values F t a b z`,

```text
F(t, 0) = A = (1 + a)t²/2,    F(0, −t) = B = (1 + b)t²/2,
F(−t, t) = −z t²/2.
```

At any c > 0, `UnderCFL F c` and these observations imply, even without
consistency, for t ≥ 0,

```text
max(A, B) ≤ F(t, −t) ≤ t²/c − z t²/2.
```

For nonnegative a, b, z and t > 0, the greatest matching CFL number
among consistent fluxes is

```text
c = radius a b z = 1 / (1 + max(a, b, (a + b + z)/2)).
```

When the sum constraint binds, a + b + z = 2(1/c − 1), the upper bound
equals A + B. The exact interval is then [max(A, B), A + B]. Local
Rusanov has a = b = 1/2 and z = 1, so the constraint binds.

With strict slack, a + b + z < 2(1/c − 1), the construction still
attains every value from max(A, B) through A + B. The upper bound is
then larger than A + B. Whether it is attainable and which values above
A + B are possible remain open here. The witnesses are real functions
with no compilation to flux syntax.

## Bounds from monotonicity

Outer monotonicity gives the lower bound by comparing the fourth value
with each axis value. For the upper bound set W(t) = F(t, −t) − F(−t, t).
For 0 ≤ x ≤ y and y > 0, use two center moves in the box of radius y at
step ratio c/y. Hold both neighbors at −y as the center moves from x to y,
then use both neighbors x for the move from −y to −x. Respectively,
`UnderCFL.center` gives

```text
c [F(y, −y) − F(x, −y) + F(−y, x) − F(−y, y)] ≤ y(y − x),
c [F(−x, x) − F(−y, x) + F(x, −y) − F(x, −x)] ≤ y(y − x).
```

Adding cancels both F(x, −y) and F(−y, x), giving
c [W(y) − W(x)] ≤ 2y(y − x). This also holds at x = y = 0.
Thus g(t) = c W(t) − t² satisfies g(y) − g(x) ≤ (y − x)².
Bisection via [`quadratic_increment`](../rigidity/Rigidity.lean) yields
g(t) ≤ g(0) = 0 without any regularity assumption. Substituting the
third observation gives the stated upper bound.

## Construction

For any feasible d = 1/c − 1, let S = `Joint.flux d a b z`,
P(x) = max(x, 0), U(p) = (1 + a)P(p)²/2 and V(q) = (1 + b)P(−q)²/2.
For 0 ≤ θ ≤ 1 take

```text
T(p,q) = S(p,q) − θ min(U(p), V(q)).
T(t,−t) = A + B − θ min(A, B).
```

The correction vanishes outside p > 0 > q, preserving consistency and
all three observations. On p > 0 > q we have S = U + V, so at θ = 1 the result is
max(U, V). Globally, `T_one` expresses this endpoint as
max(S(p, max(q, 0)), S(min(p, 0), q)). Both terms have the required
outer monotonicity, which interpolation preserves. With the outer states
fixed, the correction can only decrease the flux increment as the center
increases. Together these facts give `T_underCFL`.

At the optimal c, choose θ = (A + B − w)/min(A, B) for any
max(A, B) ≤ w ≤ A + B. Both A and B are strictly positive for t > 0
and nonnegative a, b. Hence 0 ≤ θ ≤ 1. The same θ gives the fourth
value (w/t²)s² at every scale s > 0.

## Theorem map

All names below are in `NumSpec.Rigidity.Fourth`.

| Source | Results |
| --- | --- |
| [Fourth.lean](Fourth.lean) | `lower_bound`, `optimal`, `simultaneous_minimum`, `minimum` give the lower bound and optimal witnesses. |
| [Fourth.lean](Fourth.lean) | `rusanov_data` evaluates the original expression. `rusanov_optimal` gives the family of matches. |
| [Interval.lean](Interval.lean) | `W_step` and `W_upper` bound the difference for arbitrary fluxes under positive CFL. |
| [Interval.lean](Interval.lean) | `upper_bound` uses the third observation. `upper_bound_of_binding` simplifies it to A + B. |
| [Interval.lean](Interval.lean) | `simultaneous_interval` constructs a fixed flux across scales. `interval_iff` gives necessity and sufficiency when the sum binds at the optimum. |
| [Interval.lean](Interval.lean) | `rusanov_interval_iff` gives the exact range at one scale. `rusanov_simultaneous` realizes each coefficient at all positive scales. |

## Focused offline replay

With the pinned toolchain and prebuilt libraries, run from the repository root

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/fourth-value/replay.py
```

[The driver](replay.py) uses absolute library directories in `LEAN_PATH`
or defaults to `lean/.lake/packages/*/.lake/build/lib/lean`. It checks
all 60 previous and 8 new axiom reports exactly once each, allowing only
`propext`, `Classical.choice` and `Quot.sound`. Warnings and unexpected
output fail the replay. This replay is separate from the combined inventory.
