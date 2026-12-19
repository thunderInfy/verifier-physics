# Sharp CFL cost of one quadratic on the shock quadrant

Fix real a, b, z ≥ 0 and real k. Write

```text
A = (1+a)/2      B = (1+b)/2      C = −z/2
h = k − A − B    d = |A − B|      D = max(a, b, (a+b+z)/2)
S = 1 + D + h = max(2A, 2B, A+B−C) + h.
```

For each c > 0, [`Sector.exists_iff`](Sector.lean) proves that a match
exists **if and only if h ≥ 0 and S ≤ 1/c**.

## What counts as a match

`Sector.Matches a b z k c` asks for a function F from two reals to a real
satisfying all four conditions below.

1. Burgers consistency holds for every x, so F(x,x) = x²/2.
2. For every step ratio λ > 0, the update x − λ(F(x,r) − F(l,x))
   preserves componentwise order between any two triples (l,x,r) in
   the box λ|l|, λ|x|, λ|r| ≤ c. This is [`UnderCFL`](../rigidity/Rigidity.lean).
3. The unit observations are F(1,0) = A, F(0,−1) = B, F(−1,1) = C
   and F(1,−1) = k. The first three are
   [`Joint.Values F 1 a b z`](../rigidity/joint/Joint.lean).
4. There exist real α, β, γ such that for **every** p,r ≥ 0,
   F(p,−r) = αp² + βr² + γpr. The same coefficients apply throughout
   the closed quadrant, including both axes.

There is no further restriction on F elsewhere. Competitors need only
match at scale one. For h ≥ 0, `radius_pos` and `radius_isGreatest`
give the positive greatest c as 1/S. Moreover, `simultaneous` supplies
one flux satisfying all four conditions at c = 1/S and the following
equalities for every t > 0.

```text
F(t,0) = At²    F(0,−t) = Bt²    F(−t,t) = Ct²    F(t,−t) = kt².
```

For h < 0, `positive_iff` excludes every positive c.

## Comparing the optima

Dropping condition 4 gives the [four-data problem](../four-data/README.md).
When h ≥ 0 we have k ≥ max(A,B), so `unrestricted_isGreatest` gives the
unrestricted optimum 1/M. Theorems `gap` and `ratio` give the exact
difference of reciprocal radii and the sharp guarantee for the radii.

```text
M = Four.M a b z k = max(1 + D, k + max(z, |a−b|−1)/2)
S − M = min(h, max(0, d+C), 1/2)
(1/S) / (1/M) ≥ 4/5.
```

| (A, B, C, k) | h | Greatest restricted c | Greatest unrestricted c | Theorem |
| --- | --- | --- | --- | --- |
| (1, 1/2, 0, 2) | 1/2 | 2/5 | 1/2 | `ratio_sharp` |
| (3/4, 3/4, −1/2, 3/4) | −3/4 | No positive c | 1/2 | `separation` |

The first row has S = 5/2 and M = 2, giving equality at 4/5.
The second row shows why the ratio guarantee requires h ≥ 0.

## Proof sketch

The two axes and (1,−1) force α = A, β = B and γ = h.
Outer monotonicity gives F(0,−1) ≤ F(ε,−1) for every 0 < ε ≤ 1,
so −h ≤ Aε. The center move from 1−ε to 1 with neighbors 0 and −1
in the unit box gives

```text
ε (2A + h − Aε) = F(1,−1) − F(1−ε,−1) ≤ ε/c.
```

The omitted term F(0,1−ε) − F(0,1) is nonnegative by outer order.
Both bounds use the same elementary argument. If x ≤ Aε for every
such ε and x > 0, choose ε = min(1,x/(2A)) to contradict x ≤ x/2.
Hence h ≥ 0 and 2A+h ≤ 1/c. Applying the center argument to
F(−q,−p) as a function of (p,q) gives 2B+h ≤ 1/c.
[`Fourth.upper_bound`](../fourth-value/Interval.lean) gives
k−C ≤ 1/c, completing the three bounds in S.

For attainment, put P(x) = max(x,0) and take

```text
F(p,q) = Joint.flux D a b z p q + h P(p) P(−q).
```

The base flux works at 1/(1+D) and equals Ap² + Br² at (p,−r)
for p,r ≥ 0. The product vanishes on the diagonal and at the first
three observations. On the shock quadrant it adds exactly hpr.
[`Four.addProduct_underCFL`](../four-data/Four.lean) bounds the extra
center increment by h s (y−x) for x ≤ y in a box of radius s.
This yields 1/S for all step ratios. Box inclusion gives every smaller c.

To compute the gap, use 2 max(A,B) = A+B+d. Then

```text
S = k + max(d, −C)
M = k + max(d−h, −C, d−1/2).
```

Equivalently, subtract the two entries of the maximum defining M from S.
The first difference is h. For the second, the endpoint identity in
`Four` gives min(1,δ)/2 with δ = 2D−a−b−z = 2 max(0,d+C).
Taking the smaller difference gives the gap formula.
Write g = S−M. Since C ≤ 0, g ≤ d. Also g ≤ h and g ≤ 1/2.
Using 2 min(A,B) ≥ 1 gives S ≥ 1+2d+h ≥ 1+3g ≥ 5g.
Thus M/S ≥ 4/5. This compares the greatest attainable radii over the
two classes for these four observations.

## Focused offline replay

With the pinned Lean toolchain and cached dependencies, run from the repository root

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/four-sector/replay.py
```

The [driver](replay.py) takes absolute library directories in `LEAN_PATH`
or discovers them in `lean/.lake/packages/*/.lake/build/lib/lean`.
It assembles the earlier sources and `Sector.lean` into one module and runs
`lean -j1 -DwarningAsError=true --stdin`. It checks the 83 inherited and
12 new public theorem reports once each by name in order. Extra output
or axioms outside `propext`, `Classical.choice` and `Quot.sound` fail the check.
