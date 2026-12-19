# Sharp Burgers radius for four observations

Fix any real a, b, z, k and any t > 0. We prescribe

```text
F(t, 0)  = (1 + a)t²/2     F(0, −t) = (1 + b)t²/2
F(−t, t) = −z t²/2         F(t, −t) = k t².
```

The first three equations are [`Joint.Values F t a b z`](../rigidity/joint/Joint.lean).
We use [`Rigidity.Consistent` and `Rigidity.UnderCFL`](../rigidity/Rigidity.lean).
Consistency means F(x, x) = x²/2 for every real x. For every step ratio
λ > 0, the update x − λ(F(x, r) − F(l, x)) must preserve componentwise
order on triples (l, x, r) with λ|l|, λ|x|, λ|r| ≤ c.

## Exact conditions

Set

```text
D = max(a, b, (a + b + z)/2)      m = max(z, |a − b| − 1)
L = max((1 + a)/2, (1 + b)/2)     M = max(1 + D, k + m/2).
```

For every c > 0 and t > 0, `exists_iff` proves

```text
(∃ F : ℝ → ℝ → ℝ, Consistent F ∧ UnderCFL F c ∧
    Values F t a b z ∧ F(t, −t) = k t²)
  ↔  a ≥ 0 ∧ b ≥ 0 ∧ z ≥ 0 ∧ k ≥ L ∧ M ≤ 1/c.
```

Whenever the first three observations are feasible at c, namely a, b, z ≥ 0
and 1 + D ≤ 1/c, `interval_iff` gives the exact closed interval

```text
L ≤ k ≤ 1/c − m/2.
```

Thus the fourth value itself ranges from L t² to (1/c − m/2)t² inclusive.
At each t > 0, `positive_iff` says that **some** c > 0 admits a match
exactly when a, b, z ≥ 0 and k ≥ L. If any of these inequalities fails,
every positive c is impossible.

For admissible data, `radius_pos` and `radius_isGreatest` give, for each t > 0,

```text
0 < 1/M,
IsGreatest {c ∈ ℝ | ∃ F, Consistent F ∧ UnderCFL F c ∧
    Values F t a b z ∧ F(t, −t) = k t²} (1/M).
```

Competitors need only match at that t. The witness in `simultaneous`
has the stronger quantifier order

```text
∃ F, Consistent F ∧ UnderCFL F (1/M) ∧
    ∀ t > 0, Values F t a b z ∧ F(t, −t) = k t².
```

All results concern real functions at these four locations. We assume
no regularity, homogeneity or prior optimality of competitors. Compilation
to solver syntax and interpolation at arbitrary locations are outside the scope.

## Examples at t = 1

For a = b = 1/2 and z = 1, the first three values are 3/4, 3/4 and −1/2.
Here L = 3/4 and M = max(2, k + 1/2).

| k | Result | Theorem |
| --- | --- | --- |
| 2 | Greatest c is 2/5 | `two_radius` |
| 3/2 | Greatest c is 1/2 | `three_halves_radius` |
| 1/2 | No positive c | `half_impossible` |

All nine theorems are in [`NumSpec.Rigidity.Four`](Four.lean).

## Proof sketch

`Joint.necessary` yields the three sign constraints and 1 + D ≤ 1/c.
[The fourth-value bounds](../fourth-value/README.md) give k ≥ L by outer
monotonicity and k ≤ 1/c − z/2 by bounding F(t, −t) − F(−t, t).
Hold the neighbors at t and −t in the box of radius t. Apply
`UnderCFL.center` first from 0 to t and then from −t to 0. Using
consistency at both diagonal points and dividing by t² gives

```text
k ≤ 1/c + (b − a + 1)/2,
k ≤ 1/c + (a − b + 1)/2.
```

Together the three upper bounds give k + m/2 ≤ 1/c.

For attainment let c₀ = 1/(1 + D) and δ = 2D − a − b − z.
Since 2 max(a, b) = a + b + |a − b|, we have
δ = max(0, |a − b| − z). Splitting at |a − b| − 1 = z gives

```text
U = 1 + D − m/2 = (1 + a)/2 + (1 + b)/2 + min(1, δ)/2 ≥ L.
```

Use [`Fourth.simultaneous_coefficient`](../fourth-value/Slack.lean) at
min(k, U) to get F₀ at c₀. Set e = k − min(k, U) ≥ 0 and P(x) = max(x, 0).
Take

```text
F(p, q) = F₀(p, q) + e P(p) P(−q).
```

The correction vanishes on the diagonal and at the first three locations.
It adds e t² at the fourth. It increases weakly in p and decreases weakly
in q, preserving both outer monotonicities. For fixed neighbors l, r and
a center move x ≤ y in a box of radius s > 0, the extra flux increment is

```text
e [(P(y) − P(x)) P(−r) + P(l) (P(−x) − P(−y))]
  ≤ e s [(P(y) − P(x)) + (P(−x) − P(−y))]
  = e s (y − x).
```

The base increment is at most s(y − x)/c₀. Since 1/c₀ + e = M,
the total is at most M s(y − x). For every λ > 0 choose s = (1/M)/λ.
Multiplication by λ bounds the update loss by y − x, proving
`UnderCFL F (1/M)`. Box inclusion covers every smaller positive c.

## Focused offline replay

With the pinned toolchain and prebuilt dependencies, run from the repository root

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/four-data/replay.py
```

[The driver](replay.py) accepts absolute library directories in `LEAN_PATH`
and otherwise uses `lean/.lake/packages/*/.lake/build/lib/lean`. It assembles
one module with the parent imports and runs
`lean -j1 -DwarningAsError=true --stdin`. It checks the 74 inherited reports
followed by nine new reports in order, once each. Unexpected output or axioms
outside `propext`, `Classical.choice` and `Quot.sound` fail the replay.
