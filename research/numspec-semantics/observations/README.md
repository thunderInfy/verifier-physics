# One sharp CFL certificate from a file and two observation methods

For every `Pipeline.run bytes = .certified d v`,
[`NumSpec.Observations.agreement`](Agreement.lean) recovers the actual decoded
flag and tree `t`. Both observation methods return **the file certificate
`d`**, including its rational radius and all nine ternary coordinates of
`d.z`, `d.l` and `d.r`. Comparing the proposal with that certificate gives
`v`, including absence. A sharp radius of zero is covered.

| Input | What Lean proves |
| --- | --- |
| [File bytes](../pipeline/README.md) | `Transfer.file` gives the decode, resolution, consistency and checker result for `t.compile`. For every λ > 0 and c ≥ 0, `File.step t c λ` holds exactly when c ≤ `d.radius`. The decoder covers two fixed layouts and the [arithmetic grammar](../text/Grammar.lean). |
| [Fourteen rational values](../queryupper/README.md) | `Transfer bytes d v flag t d` includes the ordered policy run and `QueryUpper.discover (Membership.replies t.compile) = .accepted d`. |
| [Eight exact pairs](../paired/README.md) | `Agreement t d r` gives the unique vector satisfying `Paired.Realizes t.compile r` at the [eight probes](../realprobes/README.md). It proves `Paired.compatible r = true` and `Paired.discover r = .accepted d`. |

The reconstructions compile to identical `Flux` syntax. Both evaluate to
`t.meaning` on every real pair and pass `Center.certify` with `d`. Each
paired reply supplies (u, v) for u + v√2, hence **16 exact rational
coordinates** in total. There is no decoder for floats or arbitrary reals.
[Query counts](../optimal/README.md) depend on the observation model.

## Why the certificates agree

The earlier [`transfer`](Observations.lean) compares the two sharp thresholds
at λ = 1 to prove equality of radii. That argument alone leaves the ray
coordinates open. `Transfer.certificate_eq` uses resolution in both
orientations. Evaluating each quadratic at weights (1,0), (0,1) and (1,1)
fixes its coefficients. The solver therefore makes identical choices,
including ties. `Transfer.paired` recovers the same table from the pairs.

The file establishes Burgers consistency F(x,x) = x²/2 and rational
homogeneous quadratic pieces on all eight closed cones. The proof needs
no `Language.Quadratic t.compile` hypothesis. It uses the grammar proof for
the reconstructed table. `Transfer.identify` also gives agreement everywhere
for any consistent member matching the eight real probes.

## What observations cannot establish

Checking the reconstruction cannot establish that an unknown source belongs
to the class. For any finite list of additional real probes and ε > 0,
`paired_obstruction` uses the [same nonmember](Observations.lean) as
`obstruction`. This consistent `Flux` term `g` is homogeneous of degree two
under nonnegative scaling. It matches the list, the fourteen replies and
the eight pairs, with error strictly below ε on the unit box. Both
reconstructions still return `d`, yet `Discover.burgers g = .unsupported`.
The sharp radius of `g` is zero. The file radius is sharp for `g` exactly
when it too is zero. Even then the functions differ. There is no claim
that the file grammar can express `g`.

## Offline replay

From the repository root with the [pinned toolchain](../../../lean/lean-toolchain)
and prebuilt packages, run the combined proof replay or check a single file.

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/observations/replay.py
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/pipeline/check.py papers/sclit-2027/local.json
```

[The replay](replay.py) assembles one module and runs
`lean -j1 -DwarningAsError=true --stdin`. It checks named axiom reports and
allows only `propext`, `Classical.choice` and `Quot.sound`. The default
library paths are `lean/.lake/packages/*/.lake/build/lib/lean`. Set
`LEAN_PATH` to a path-separated list of absolute directories to override them.
