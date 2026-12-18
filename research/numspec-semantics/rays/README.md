# Two rational segments certify every larger bound

`NumSpec.Rays.sound` in [Certificate.lean](Certificate.lean) proves that for
any `NumSpec.Flux` and any accepted certificate of radius R, every real c > R
and every real λ > 0 admit two componentwise ordered states in the signed
CFL box with a strict decrease of `NumSpec.H`. Both states use the original
flux at both interfaces.

For local Rusanov, `NumSpec.Rays.Local.above` proves
[`IndependentTargetFull.target_ii`](../../next-paper/independent-target/full/target.lean)
at R = 1/3 via [`Paper.update_eq`](../Bridge.lean). This is the upper
direction only. The proof leaves monotonicity at and below the radius open.

## Reproduce

Use Bash from the repository root, Python 3.11+, the toolchain pinned in
`lean/` and an existing matching Mathlib build. Set `packages` to the
absolute path of its packages directory. For a local cache use

```bash
packages="$PWD/lean/.lake/packages"
printf -v paths '%s:' "$packages"/*/.lake/build/lib/lean
export LEAN_PATH="${paths%:}"
uv run --offline --no-project python -B research/numspec-semantics/rays/check_rays.py
```

Run the focused tests with the same environment.

```bash
uv run --offline --no-project python -B -O research/numspec-semantics/rays/test_rays.py -v
```

[check_rays.py](check_rays.py) runs [discovery](../../numspec-sharp/infer.py)
and [replay](../../numspec-sharp/verify.py) on `example("local")` after deletion
of the claim bound. It takes the minimizing vertex z and strict interior
point g from the returned anchor. Along its selected axis i, set
h = min slack(g)/(2 |rowᵢ|) over rows with nonzero i coefficient, and use
l = g − h eᵢ and r = g + h eᵢ. Here i is the center, g = (2/5, −4/5, 2/5)
and h = 1/10. The entire certificate is

```
R = 1/3
z = 1, -1, 1
l = 2/5, -9/10, 2/5
r = 2/5, -7/10, 2/5
```

## Why it works

[Evaluate.lean](Evaluate.lean) interprets a pair (a,b) as xa + yb for
arbitrary nonnegative real weights x,y. Linear terms support L, R, addition,
subtraction, rational scaling, absolute value and maximum. A maximum
requires one argument to dominate at both endpoints, allowing ties.
Absolute value uses the maximum of a term and its negative. Products
of linear terms and their squares give triples of coefficients in the
basis (x², xy, y²). Quadratics support addition, subtraction and scaling.
Other cases, including literal nodes and unresolved branch changes,
fail. Induction proves agreement with [`eval`](../Checker.lean) on success.

Let P be incoming flux minus outgoing flux. For u = xz + yl and v = xz + yr,
`delta` computes the coefficients of P(v) − P(u). The checker requires
(0, A, D) with A < 0, R ≥ 0 and gap + RA = 0, where gap is the center of r
minus the center of l. It also checks the unit box for all three triples
and l ≤ r. In this example Lean computes (0, −3/5, −2/5) and gap = 1/5.

With s = c/λ, x = s(1−t), y = st and B = D − A, expansion gives

```
P(v) − P(u)   = s² t (A + Bt)
Hλ(v) − Hλ(u) = s t (gap + c (A + Bt)).
```

Since c > R, m = −(gap + cA) is positive. Take t = m/(m + 1 + |cB|).
Then 0 < t < 1 and cBt < m, so the update difference is strictly negative.
Order follows from y ≥ 0. Each coordinate has magnitude at most x + y = s,
giving both box memberships. This argument needs no derivative at z.

## Replay and trust

The driver runs `lean -j1 -DwarningAsError=true --stdin` from `lean/`.
It combines the fixed checker, ray proofs, verbatim target, bridge and
[local harness](Local.lean.in). Only ten exact fractions enter the harness
through fixed integer numerator and denominator slots. Lean checks
`Paper.localFlux` by kernel reduction and proves the radius equals 1/3.
The proof uses neither a previous refutation nor any Python flux identity.
The driver requires the axiom reports for `sound`, `Local.accepted` and
`Local.above` to list only `propext`, `Classical.choice` and `Quot.sound`.

The harness checks rejection of corrupt data and unsupported syntax, plus a
zero-radius example. [Tests](test_rays.py) check the actual slots, malformed
inputs and missing output, and send a changed radius through to the kernel
to confirm failure of the acceptance proof.

Trust the fixed sources, Lean kernel and pinned dependencies. The match
between the pinned JSON flux spelling and `Paper.localFlux` is manual.
Parsing, serialization, cell coverage and optimization are outside the Lean
proof. This experiment makes no claim of optimality, novelty or a complete
proof-producing system.
