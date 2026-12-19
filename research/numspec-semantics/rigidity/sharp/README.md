# Sharp constants for Burgers CFL rigidity

[Sharp.lean](Sharp.lean) uses `Consistent`, `UnderCFL` and `reflect` from
[Rigidity.lean](../Rigidity.lean). For real 0 < c ≤ 1 put d = 1/c − 1 and define

```text
P(z)     = max(z, 0)
E(p,q)   = (P(p)² + P(−q)²)/2
A_d(p,q) = E(p,q) + d P(p − P(q))²/2
B_d(p,q) = E(p,q) − d P(−p) P(q).
```

For each t ≥ 0 the following maxima range over all consistent fluxes satisfying
`UnderCFL F c` and all pairs in the indicated region with |p|, |q| ≤ t.

| Closed region | Reference value | Maximum absolute error | Attaining flux and pair | Theorem in `NumSpec.Rigidity.Sharp` |
| --- | --- | --- | --- | --- |
| p, q ≥ 0 | p²/2 | d t²/2 | A_d at (t, 0) | `nonneg_isGreatest` |
| p, q ≤ 0 | q²/2 | d t²/2 | reflect A_d at (0, −t) | `nonpos_isGreatest` |
| p ≤ 0 ≤ q | 0 | d t² | B_d at (−t, t) | `mixed_isGreatest` |

At t = 1 this proves the [three uniform constants](../README.md#bounds)
1/2, 1/2 and 1 are optimal for every c < 1 in the stated range. At c = 1
all errors vanish. The axes belong to the closed regions. These maxima
give no pointwise sharpness claim at arbitrary pairs or bound in p > 0 > q.
`B_values` gives zero excess on both axes and B_d(−t,t) = −d t², so
`B_defect_sum` also attains equality in `UnderCFL.defect_sum_le`.

## Proof

Both corrections vanish on the diagonal. Each flux increases weakly in its
first argument and decreases weakly in its second. For λ > 0 set s = c/λ.
With outer states a, r fixed and center x ≤ y in the box, the loss to bound is
F(y,r) − F(x,r) + F(a,x) − F(a,y). The nonnegative increments
P(y) − P(x) and P(−x) − P(−y) sum to y − x. For E, factoring the squares
bounds each contribution by s times its increment. For the correction
−P(−p) P(q) the multipliers P(r) and P(−a) are also at most s.

For the correction in A put X = P(x), Y = P(y). Factoring and using that P
is monotone and 1-Lipschitz gives P(v−w)² − P(u−w)² ≤ v² − u² for
0 ≤ u ≤ v and w ≥ 0. Apply this with (u,v,w) = (X,Y,P(r)) and
(s−Y,s−X,s−a). Adding gives a loss at most

```text
(Y² − X² + (s−X)² − (s−Y)²)/2 = s(Y−X) ≤ s(y−x).
```

Thus the full loss times λ is at most λ(1+d)s(y−x) = y−x. Reflection
preserves both hypotheses. Each of `A_radius`, `reflect_A_radius` and
`B_radius` proves `UnderCFL F r ↔ r ≤ c`. Smaller boxes are included,
even at r = 0. For r > c the corresponding regional bound at t = 1
would imply 1/c ≤ 1/r, contradicting strict decrease.

## Offline replay

From the repository root with the pinned toolchain and prebuilt packages, run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rigidity/sharp/replay.py
```

[The driver](replay.py) defaults to `lean/.lake/packages/*/.lake/build/lib/lean`.
Override with a path-separated `LEAN_PATH` of absolute library directories.
It runs `lean -j1 -DwarningAsError=true --stdin` on the checker and both proofs,
checks each expected axiom report by name and permits only `propext`,
`Classical.choice` and `Quot.sound`.
