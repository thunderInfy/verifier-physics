# An explicit optimal flux for four Burgers observations

For real a, b, z ≥ 0 and k ≥ max(α, β), [`Explicit.flux_spec`](Explicit.lean)
proves consistency and `UnderCFL` at 1/M for the particular function
`NumSpec.Rigidity.Explicit.flux a b z k`. The same function satisfies

```text
F(t, 0) = α t²     F(0, −t) = β t²     F(−t, t) = −z t²/2     F(t, −t) = k t²
```

for every t > 0. By [`Four.radius_isGreatest`](../four-data/Four.lean),
even a real competitor matching at just one such scale cannot exceed 1/M.

## Formula

```text
α = (1 + a)/2    β = (1 + b)/2    S = α + β
D = max(a, b, (a + b + z)/2)      m = max(z, |a − b| − 1)
U = 1 + D − m/2                   M = max(1 + D, k + m/2)
j = min(k, U)    e = k − j        δ = 2(j − S)

P(x) = max(x, 0)                  X = P(p)    Y = P(−q)
K(p, q) = (Y² − P(Y − X)²)/2
J(a, b, p, q) = Joint.flux D a b z p q

core(p, q) = J(a, b, p, q) − (S − j) min(X, Y)²     if j ≤ S
             J(a, b, p, q) + δ K(p, q)               if j > S and b ≤ a
             J(b, a, −q, −p) + δ K(−q, −p)           otherwise

F(p, q) = core(p, q) + e X Y
```

All branch decisions use parameters alone. The minimum compares atoms
before squaring and can be written as −max(−X, −Y). Its only switch inside
p > 0 > q is p = −q. Together with [`Joint.flux`](../rigidity/joint/Joint.lean)
and K, this uses only the axes and p = ±q as sector boundaries.
This is a real construction for later synthesis. No executable or
equivalence with compiled syntax is proved here.

## Why the bound holds

When j ≤ S, γ = S − j lies in [0, min(α, β)]. In the shock quadrant
p ≥ 0 ≥ q the lowered flux equals

```text
(α − γ) X² + (β − γ) Y² + γ max(X, Y)².
```

Each term increases weakly with p and with −q. Comparisons entering this
quadrant pass through an axis where the correction vanishes. The subtracted
term also increases weakly in each of these directions, so it can only
reduce the center loss. For (a, b, z, k) = (2, 0, 1, 3/2), `asymmetric`
proves F(1/2, −1) = 3/4 while `Fourth.optimalFlux 2 0 1 1` gives 1/2.

When j > S, 0 < δ ≤ min(1, 2D − a − b − z) forces D = max(a, b).
The [raised flux estimate](../fourth-value/Slack.lean) then applies
directly or by reflection. Both branches attain j at radius 1/(1 + D).
The product adds e t² on the fourth ray and vanishes on the other three
and the diagonal. Its center loss for x ≤ y in a box of radius s is at
most e s(y − x), giving the required reciprocal bound 1 + D + e = M.

## Focused offline replay

From the repository root with the pinned toolchain and cached dependencies,
run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/four-explicit/replay.py
```

The [driver](replay.py) uses absolute library directories in `LEAN_PATH`
or discovers them under `lean/.lake/packages`. It checks one module with
`lean -j1 -DwarningAsError=true --stdin`, so private helpers remain available.
It requires the 83 inherited axiom reports followed by `flux_spec` and
`asymmetric` once each in order. Extra output and axioms outside
`propext`, `Classical.choice` and `Quot.sound` fail the replay.
