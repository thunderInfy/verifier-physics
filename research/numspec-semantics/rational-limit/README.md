# The sharp real CFL radius

[Limit.lean](Limit.lean) recovers the real radius of every semantically
nonconstant flux from [executable finite optima](../rational-optimum/Optimum.lean).

The [enumeration](../rational-search/Search.lean) decodes the natural numbers
below `B` as rationals, using zero for failed decodings. The lists are nested,
may contain repeats and eventually include every rational. At each prefix,
`none` means every rational bound works on those levels. A result `some (0, w)`
means the sharp bound there is zero. Once a finite value appears, every
[refinement](../rational-refine/Refine.lean) returns a finite value at most
as large.

`finiteRadii f` collects those finite values as reals. By `real_lower_bounds_iff`,
a real bound works exactly when it is a lower bound of this set. Above a
finite optimum we can choose a strictly intermediate rational and rebuild
the witness at that bound. Conversely, a [real failure](../rational-real/Real.lean)
gives a smaller rational refutation, so every sufficiently late optimum
lies strictly below the failed bound.

By `finiteRadii_empty_iff`, the set is empty exactly when the flux has the
same value on all real inputs. For a nonempty set, let `R = sInf (finiteRadii f)`.
Then `R ≥ 0` and `real_radius_iff` gives the full admissible range `c ≤ R`,
including the endpoint. Failure at `R + ε` puts all sufficiently late values
in `[R, R + ε)` for every positive ε.

A prefix attains `R` exactly when the values eventually stabilize. Witnesses
may change. The proof gives no computable rate or finite stopping certificate.
It assumes no rationality of `R` and establishes no irrational example.

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories of the
[pinned](../../../lean/lean-toolchain) prebuilt packages. From the repository root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-limit/replay.py
```

[The replay](replay.py) appends the real and limit fragments to the
[refinement module](../rational-refine/replay.py). It requires exactly 51
inherited axiom reports, three additional real reports, seven limit reports
and the nine inherited evaluations in order.
