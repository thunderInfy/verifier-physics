# When does a sampled CFL certificate apply to the file?

For **any** `Pipeline.run bytes = .certified d v`,
[`NumSpec.Observations.transfer`](Observations.lean) recovers the proposal flag,
the parsed tree `t`, its [file specification](../pipeline/Pipeline.lean) and
a certificate `d'` returned by the fourteen-call policy. The reconstructed
flux equals `t.meaning` on every real pair. Each certificate passes
`Center.certify` on its own compilation. Their radii agree, and comparing
the proposal against `d'.radius` returns exactly `v`, including absence.

| Access | Guarantee | Scope |
| --- | --- | --- |
| [File bytes](../pipeline/README.md) | A certified result establishes the promise from the expression. | Two fixed layouts and the [arithmetic grammar](../text/Grammar.lean). |
| [Exact rational values](../optimal/README.md) | Fourteen fixed calls [reconstruct](../queryupper/Query.lean) the flux and yield a sharp certificate. | Fourteen is the optimal worst-case budget for deterministic adaptive positivity decisions over the promised class. |
| [Exact real values](../realprobes/README.md) | Eight points, one per sector with weights 1 and √2, identify the function. | Eight is the minimum set size for identification and for certifying positivity from the local Rusanov answers among promised matches. This gives no floating-point or executable real decoder. |
| [Finite values alone](../membership/README.md) | Even both sets together with arbitrary finite extra samples cannot certify membership. | Among consistent, degree-two homogeneous `Flux` terms for nonnegative scaling. |

The promise is Burgers consistency (F(x,x) = x²/2) and rational homogeneous
quadratic pieces on all eight closed cones. Resolution gives the pieces
and [homogeneity](../querylower/Lower.lean). The proof never assumes
`Language.Quadratic t.compile`. For each λ > 0 and c ≥ 0, both sharp
thresholds characterize the same `File.step t c λ`. Testing each endpoint
at λ = 1 proves equality of radii without equating ray coordinates.

`Transfer.identify` also shows that any consistent member matching the eight
real probes agrees with the file everywhere. It applies the [identification
theorem](../realprobes/Upper.lean) to representatives of both functions.

## Where transfer fails

`obstruction` fixes the same file and reconstruction before taking any finite
list of real pairs and ε > 0. [`Membership.close_sample`](../membership/Membership.lean)
applied with all eight real probes appended produces one admissible nonmember
`g` matching the list, the probes and all fourteen rational replies. Its error
is strictly below ε throughout the unit box, yet it differs from the file
somewhere. The policy returns the **same full** `d'` on `g` because it checks
the same reconstructed table. Direct `Discover.burgers g` returns `.unsupported`.

The sharp radius of `g` is zero. The reported radius is sharp for `g` exactly
when the file radius was already zero. Even then the observations fail to
establish equality of functions. The witness uses the broader `Flux` syntax.
We make no claim that it has a spelling in the file grammar.

## Offline replay

From the repository root with the [pinned toolchain](../../../lean/lean-toolchain)
and prebuilt packages, run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/observations/replay.py
```

[The driver](replay.py) defaults to `lean/.lake/packages/*/.lake/build/lib/lean`.
An absolute, path-separated `LEAN_PATH` overrides the default. It checks one
module with `lean -j1 -DwarningAsError=true --stdin` and allows only
`propext`, `Classical.choice` and `Quot.sound` in axiom reports.
