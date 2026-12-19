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

For nonnegative a, b, z and t > 0, set

```text
d = max(a, b, (a + b + z)/2),    δ = 2d − a − b − z.
```

The greatest matching CFL number among consistent fluxes is
c = `radius a b z` = 1/(1 + d). At this optimum the exact interval is

```text
max(A, B) ≤ F(t, −t) ≤ A + B + min(1, δ)t²/2.
```

For every k in the scale-one interval, one optimal flux matches the
observations and gives F(t, −t) = k t² at every t > 0. The witnesses are
real functions. We make no claim about compilation to flux syntax or the
exact interval at suboptimal CFL numbers.

Local Rusanov has a = b = 1/2 and z = 1, so δ = 0. Two examples at
t = 1 show how the upper bound changes with positive slack.

| (a, b, z) | c | δ | Exact interval | W upper bound |
| --- | --- | --- | --- | --- |
| (2, 0, 1) | 1/3 | 1 | [3/2, 5/2] | 5/2 |
| (5, 0, 1) | 1/6 | 4 | [3, 4] | 11/2 |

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

At the optimum the W bound is A + B + δt²/2. If δ > 0, then d = a
or d = b. Fix the neighbors at t and −t in the box of radius t. When
d = a, move the center from 0 to t. By consistency,

```text
F(t, −t) − B + A − t²/2 ≤ (1 + a)t².
```

When d = b, moving from −t to 0 gives
B − t²/2 + F(t, −t) − A ≤ (1 + b)t². Either inequality yields
F(t, −t) ≤ A + B + t²/2. This improves the W bound exactly when δ > 1.

## Construction through A + B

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

## Construction above A + B

For d = a and 0 < e ≤ min(1, δ), use S = `Joint.flux a a b z` and set

```text
K(p,q) = (P(−q)² − P(P(−q) − P(p))²)/2,
F(p,q) = S(p,q) + e K(p,q).
```

K vanishes outside p > 0 > q and K(t, −t) = t²/2. It increases weakly
with p. Decreasing q also increases K weakly, since shifting two ordered
nonnegative inputs down by P(p) and clipping at zero can only reduce
the difference of their squares. This preserves outer monotonicity.

Fix neighbors l, r and a center move x ≤ y in a box of radius s. Write
X = P(x), Y = P(y), N = P(−x), M = P(−y). The center increment of K satisfies

```text
K(y,r) − K(x,r) + K(l,x) − K(l,y)
  ≤ ((s − X)² − (s − Y)²)/2 + (N² − M²)/2.
```

For the outgoing term, shift s − Y ≤ s − X down by s − P(−r) and clip.
For the incoming term, drop the subtracted difference of clipped squares.
Since e ≤ 1, the first term scaled by e plus (Y² − X²)/2 from `Sharp.E`
is at most s(Y − X). The second term is at most s(N − M). Including the
negative part of `Sharp.E` and both `Joint.H` bounds gives a total at most

```text
(1 + a)s(Y − X) + (1 + b + z + e)s(N − M) ≤ (1 + a)s(y − x).
```

Here b + z + e ≤ a since e ≤ δ. This proves the center bound at c.
For d = b, swap a and b and reflect the flux by (p,q) ↦ (−q,−p).
Choosing e = 2(w − A − B)/t² realizes w and fixes the same coefficient
at every positive scale. `Joint.radius_isGreatest` certifies optimality
against all consistent matches at each scale.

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
| [Slack.lean](Slack.lean) | `optimal_upper_bound` combines the center and W bounds. `full_interval_iff` gives the exact interval for all nonnegative data. |
| [Slack.lean](Slack.lean) | `simultaneous_full_interval` normalizes a value at any positive scale. `simultaneous_coefficient` takes the coefficient directly. |
| [Slack.lean](Slack.lean) | `slack_one_interval` and `slack_four_interval` evaluate the two examples above. |

## Focused offline replay

With the pinned toolchain and prebuilt libraries, run from the repository root

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/fourth-value/replay.py
```

[The driver](replay.py) uses absolute library directories in `LEAN_PATH`
or defaults to `lean/.lake/packages/*/.lake/build/lib/lean`. It checks
all 68 previous and 6 new axiom reports exactly once each, allowing only
`propext`, `Classical.choice` and `Quot.sound`. Warnings and unexpected
output fail the replay. This replay is separate from the combined inventory.
