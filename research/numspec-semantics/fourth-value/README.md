# Minimum fourth value for three Burgers observations

An optimal match can disagree with local Rusanov. For the [three
observations](../rigidity/joint/README.md), local Rusanov gives coefficients
`a = b = 1/2`, `z = 1`. Two consistent real fluxes attain the optimal
CFL number 1/2 and match those observations at every positive scale.
At (1, −1) one gives the local Rusanov value 3/2 and the other gives 3/4,
the minimum.

For t > 0 set A = (1 + a)t²/2 and B = (1 + b)t²/2. In
[`NumSpec.Rigidity.Fourth`](Fourth.lean), `lower_bound` proves
F(t, −t) ≥ max(A, B) by comparison with the two axis observations.
This holds at any positive CFL number, even without consistency.
For nonnegative a, b, z, `simultaneous_minimum` proves
that a single flux attains the minimum at every positive scale
and achieves the greatest matching CFL number

```text
c = 1 / (1 + max(a, b, (a + b + z)/2)).
```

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

The proof leaves open the full range of possible values and whether
the θ = 0 value is maximal. The fluxes
are real functions with no compilation to flux syntax.

## Focused offline replay

With the pinned toolchain and prebuilt libraries, run from the repository root

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/fourth-value/replay.py
```

[The driver](replay.py) uses absolute library directories in `LEAN_PATH`
or defaults to `lean/.lake/packages/*/.lake/build/lib/lean`. It checks
47 inherited and 13 new axiom reports exactly once each, allowing only
`propext`, `Classical.choice` and `Quot.sound`. This replay is separate
from the combined inventory.
