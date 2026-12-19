# Burgers fluxes at CFL one

[Shock.lean](Shock.lean) proves an equivalence for **every** real two-state
flux `F : ℝ → ℝ → ℝ`. There is no assumption of symmetry, homogeneity,
regularity or representation by a flux expression. The results are in
`NumSpec.Shock`. We make no priority claim.

## Characterization

We use the predicates from [Rigidity](../rigidity/Rigidity.lean).
`Consistent F` means `F(t,t) = t²/2` for all real t. For each λ > 0,
`UnderCFL F 1` requires that the three-point update

```text
(a,b,d) ↦ b − λ (F(b,d) − F(a,b))
```

preserves componentwise order on the closed box λ|state| ≤ 1.

Write G(x,y) = F(x,−y) (`quadrant F`), X = max(p,0) and Y = max(−q,0).
The theorem `characterize` says that consistency and this update property
hold together if and only if all three conditions below hold.

1. **Exterior.** F(p,q) = G(X,Y) for every real pair.
2. **Axes.** G(t,0) = G(0,t) = t²/2 for t ≥ 0.
3. **Slots.** For 0 ≤ a ≤ b and y ≥ 0, both G(b,y) − G(a,y) and
   G(y,b) − G(y,a) lie in [0, max(b,y) (b−a)].

The last two conditions are exactly `Envelope.Axes` and `Envelope.Slots`
from [Envelope](../envelope/Envelope.lean). For any G satisfying them,
`lift` gives both properties of the real flux `liftFlux G`, defined by
(p,q) ↦ G(X,Y). Only the nonnegative quadrant of G is used.

### Why the two slot estimates suffice

In the forward direction, `UnderCFL.rigidity` forces the exterior and axes.
The signs of the increments follow from `left_mono` and `right_anti`.
With R = max(b,y) > 0, apply `UnderCFL.center` with outer states (y,−y)
to the moves a → b and −b → −a. Each comparison bounds the desired
increment plus another nonnegative increment by R(b−a). If R = 0 then
a = b = 0. This proves `slots` using update monotonicity alone.

Conversely, `lift_consistent` uses the axes according to the sign of the
state. For `lift_underCFL`, let R = 1/λ and write z⁺ = max(z,0),
z⁻ = max(−z,0). Each clipped coordinate is at most R. When the center
moves from b to b′ ≥ b with the outer states fixed, the increase in
F(b,d) − F(a,b) is bounded above by

```text
R ((b′)⁺ − b⁺) + R (b⁻ − (b′)⁻) = R (b′ − b).
```

The two terms use different slots. The identity follows from z⁺ − z⁻ = z
even across zero. Increasing either outer state can only decrease the
flux difference or leave it unchanged. Multiplication by λ now gives
the update comparison. No bound by the square increment (b²−a²)/2
is required.

## Bounds without a prescribed shock diagonal

For all real p,q, `bounds hf h p q` takes `hf : Consistent F` and
`h : UnderCFL F 1` and gives the Godunov and Engquist–Osher bounds

```text
max(X,Y)²/2 ≤ F(p,q) ≤ (X² + Y²)/2.
```

The corresponding result for G is `quadrant_bounds`.
`Envelope.axis_bound` supplies the lower bound. For the upper bound,
moving from (a,a) through (b,a) to (b,b) costs at most 2b(b−a).
Thus the increment of G(t,t) − t² is at most (b−a)². Bisection via
`Rigidity.quadratic_increment` on [0,t] gives G(t,t) ≤ t²
(`diagonal_upper`), since G(0,0) = 0.

For 0 ≤ m ≤ M, the first slot on [m,M] bounds increments of
G(t,m) − t²/2 by (b−a)²/2. Bisection again gives
G(M,m) − M²/2 ≤ G(m,m) − m²/2 ≤ m²/2. Swapping the arguments of G
preserves both slot and axis conditions, giving the same estimate for
G(m,M).

## Sharp bounds with a prescribed shock diagonal

`WithDiagonal θ F` packages consistency, CFL one and
F(t,−t) = (1+θ)t²/2 for every t ≥ 0. This last condition is on the shock
diagonal, distinct from F(t,t). For 0 ≤ θ ≤ 1 put M = max(X,Y) and
m = min(X,Y). The two explicit fluxes are

```text
liftFlux (Envelope.L θ) p q = max(M²/2, XY − (1−θ)M²/2),
liftFlux (Envelope.U θ) p q = (M² + θm²)/2.
```

* `WithDiagonal.bounds` applies `Envelope.bounds` to G and evaluates at
  (X,Y). Every flux in the class lies between these two values.
* `lift_diagonal` takes any `Envelope.Admissible θ G` to a flux in the
  class. Applying it to L and U proves `endpoints`. Each of the two
  fluxes achieves its bound simultaneously at all real pairs. The theorem
  `extrema` gives the least and greatest attainable values at each pair.
* `attainable_iff` identifies the full closed interval at a fixed pair.
  For bounds l < u and a target v between them, `Admissible.mix` with
  weight (v−l)/(u−l) gives a global witness after lifting. At v = l
  the lower flux suffices, including when l = u.
* At (p,q) = (2,−1) the values are 2 and 2 + θ/2. The theorem `gap`
  proves strict separation whenever 0 < θ ≤ 1.

The interval result concerns one pair at a time. Choosing values
independently at different pairs need not respect the slot inequalities.
Pointwise bounds alone do not certify update monotonicity.

## Offline replay

From the repository root with the pinned toolchain and prebuilt packages, run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/shock/replay.py
```

[The driver](replay.py) defaults to `lean/.lake/packages/*/.lake/build/lib/lean`.
To override it, set `LEAN_PATH` to a path-separated list of absolute library
directories. It reads `lean/lean-toolchain`, hoists the imports and checks
Checker, Rigidity, Envelope and Shock together in one invocation of
`lean -j1 -DwarningAsError=true --stdin`. It requires exactly the expected
48 axiom reports, each listing `propext`, `Classical.choice` and `Quot.sound`.
The two existing replay scripts supply their theorem lists. No ExtraCut
proof or polynomial classification is needed.
