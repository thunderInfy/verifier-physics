# Which Burgers defects can occur together?

Fix a CFL number 0 < c ≤ 1, put d = 1/c − 1 and choose any **one** scale t > 0.
[Joint.lean](Joint.lean) defines `Values F t a b z` by

```text
F(t,0) − t²/2 = a t²/2
F(0,−t) − t²/2 = b t²/2
      −F(−t,t) = z t²/2.
```

In `NumSpec.Rigidity.Joint`, `exists_iff` proves that such a flux satisfying
[`Consistent` and `UnderCFL F c`](../Rigidity.lean) exists exactly when

```text
0 ≤ a ≤ d,    0 ≤ b ≤ d,    0 ≤ z,    a + b + z ≤ 2d.
```

Thus the largest possible z for given axis errors is 2d − a − b. For example,
attaining both axis maxima forces z = 0. The theorem also covers c > 1,
where the region is empty. At t = 0 all three equations hold for every
consistent flux regardless of the coefficients.

`simultaneous` gives one explicit flux for each feasible triple that works
at **every** t ≥ 0. For nonnegative a, b, z, `radius_isGreatest` gives the
largest CFL number attainable among all consistent fluxes matching the
observations at the fixed positive scale,

```text
1 / (1 + max(a, b, (a + b + z)/2)).
```

Indeed, the maximum in the denominator is the least feasible d. This
optimization neither assumes homogeneity nor determines the actual radius
of an arbitrary matching flux.

## Proof

For necessity, `UnderCFL.defects_nonneg`, the two same-sign quadrant bounds
on the axes and `UnderCFL.defect_sum_le` give the six inequalities after
division by t²/2.

For sufficiency use [the positive part P and the flux E](../sharp/Sharp.lean).
Set u = min(z, d − a) and v = z − u. Both are nonnegative, a + u ≤ d
and b + v ≤ d, since b + z − d ≤ min(z, d − a). Define

```text
G(p,q)     = P(p − P(q))²/2
H(a,u,p,q) = a G(p,q) − u G(q,p)
F(p,q)     = E(p,q) + H(a,u,p,q) + H(b,v,−q,−p).
```

The corrections vanish on the diagonal and have the required monotonicity
in both arguments. At (t,0) and (0,−t) the corrections contribute a and b
in units of t²/2. At (−t,t) they contribute −u − v = −z.

For λ > 0 let s = c/λ. With outer states l,r and center x ≤ y in [−s,s],
write X = P(x), Y = P(y). The shifted square bounds from the
[sharpness proof](../sharp/README.md#proof) give

```text
G(y,r) − G(x,r) + G(l,x) − G(l,y)
  ≤ (Y² − X² + (s − X)² − (s − Y)²)/2 = s(Y − X).
```

Swapping l and r gives the same estimate for −G(q,p). Thus the first H
costs at most d s (P(y) − P(x)). Reflection gives d s (P(−x) − P(−y))
for the second H. These increments sum to y − x, and E costs at most
s(y − x). Multiplication by λ gives the desired bound y − x because
λ(1 + d)s = 1. Ordering the outer states can only improve the update.

## Offline replay

From the repository root with the pinned toolchain and prebuilt libraries, run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rigidity/joint/replay.py
```

[The driver](replay.py) uses `LEAN_PATH` if supplied (use absolute library
directories), defaulting to `lean/.lake/packages/*/.lake/build/lib/lean`.
It checks the checker, rigidity, sharpness and joint proofs in one module
with `lean -j1 -DwarningAsError=true --stdin`. Each expected axiom report
must occur exactly once. Only `propext`, `Classical.choice` and `Quot.sound`
are permitted.
