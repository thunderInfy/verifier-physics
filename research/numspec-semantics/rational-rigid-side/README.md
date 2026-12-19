# Rigidity at one local Rusanov interface

[NumSpec.Edge.rigid_side](RigidSide.lean) concerns ordered rational centers
`p ≤ q` and one fixed neighbor `z`. Write `M = 10^32 − 1` for
[refutationLimit](../rational-refutation/Refutation.lean) and
`c = M/(3(M − 1))` for [heightProposal](../rational-probe-height/ProbeHeight.lean).
Assume `r > 0`, `r M ≤ 41/100`, and for each of the three states t,
`r |t| ≤ c` and the reduced numerator has magnitude at most M.

With [threeG](../rational-three/Three.lean) given by
`G(t,z) = max(|t|, |z|) (t − z)`, strict positivity of
`r (G(q,z) − G(p,z)) − (q − p)` forces one of two configurations.

* `0 < p`, `q = p + 1` and `z = −p`.
* `q < 0`, `p = q − 1` and `z = −q`.

This is a necessary condition for a single contribution. It imposes no
denominator bound or encoding requirement on r or the states. It makes
no assertion about combining interfaces, rounding or witness counts.

## Proof

Orient the centers as x and y so their speeds satisfy
`S = max(|x|, |z|) ≤ T = max(|y|, |z|)`. Put `D = T − S` and
`d = |y − x|`. As in the [drop bound](../rational-drop-envelope/DropEnvelope.lean),
`0 ≤ D ≤ d`. Expanding the difference as `T (y − x) + D (x − z)`
and keeping the exact distance to z gives

```text
(1 − r T) d < r |x − z| D.
```

Since `r T ≤ c < 1/2`, necessarily `D > 0`, so `T = |y|` exceeds
both `|x|` and `|z|`. Using `D ≤ d` gives `1 < r (T + |x − z|)`.
Also `r |x − z| ≤ 2 r T < 2 (1 − r T)`, so `d < 2 D ≤ 2 (T − |x|)`.

Now `1 < 3 r T` and `r M ≤ 41/100` imply `T > 3M/4`. The numerator
bound gives `T ≤ M`. Thus `T − 1 ≤ T (M − 1)/M`, and the height bound
gives `3 r (T − 1) ≤ 1`. Comparing with the strict inequality above
yields `|x − z| > 2T − 3`. Both `|x|` and `|z|` therefore exceed
`T − 3 > M/2`. By the [fraction identity](../rational-encoding/Encoding.lean),
each of x, y and z must have denominator one.

The integral magnitudes of x and z are at most `T − 1`. Their distance
must reach `2T − 2`, forcing both magnitudes to be `T − 1` and `z = −x`.
Then `0 < d < 2` forces a unit step. The order of p and q selects the sign.

## Offline replay and trust

From the repository root, use the installed [pinned Lean toolchain](../../../lean/lean-toolchain)
and point `LEAN_PACKAGES` at the absolute prebuilt package directory.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-rigid-side/replay.py
```

The [driver](replay.py) retains the [minimum replay](../rational-output-minimum/replay.py)
once as the exact module and transcript prefix with 601 reports, 404
evaluations and 62,173 transcript bytes. This gives access to private
declarations in the same module. The combined inventory rejects duplicates
and requires 608 reports and 408 evaluations. The six private helpers and
the public theorem each report only `propext`, `Classical.choice` and
`Quot.sound`. The verifier requires successful
`lean -j1 -DwarningAsError=true --stdin`, empty stderr and the exact
62,940-byte stdout transcript.

Four Lean evaluations and Python `Fraction` calculations check both signs
at the upper endpoint, a one-unit move of the neighbor toward zero that
makes the contribution exactly zero, and a scaled fractional step with
positive contribution outside the ratio cap. The controls supply no proof
premises.
