# Reconstructing a flux on eight signed cones

In `NumSpec.Fan`, [Samples.lean](Samples.lean) defines
`samples : (ℚ → ℚ → ℚ) → Table` and `sampleFlux : Flux → Table`.
The first takes just a rational function. The second uses rational
`eval` as that function. Both are executable.

## Sample positions

Write `s true = 1` and `s false = −1`. For signs `i, j`, let
`d = (s i, s j)`. The axis vector `a` is `(s i, 0)` for `first = true`
and `(0, s j)` otherwise. The [compiler](../fan/Compile.lean) evaluates
to `A x² + B xy + D y²` at `x a + y d` for nonnegative weights.

| Weights | Position | Entry recovered |
| --- | --- | --- |
| (1, 0) | a | A = g(a) |
| (0, 1) | d | D = g(d) |
| (1, 1) | a + d | B = g(a + d) − A − D |

The axes and diagonals each contribute four distinct points. The sums
have magnitudes (2, 1) or (1, 2), each with four sign choices. This counts
16 distinct positions. Computing multiple entries can revisit a position.

`sampleFlux_compile` proves `sampleFlux (compile t) = t` for every table.
It uses `eval_cast` to transport the three real identities to ℚ and
`Table.ext` to combine the entries. By `eval_compile_iff`, two compiled
tables agree on all real inputs exactly when their tables are equal.

## When reconstruction is exact

`ConeQuadratic G` is the hypothesis of [represent](../fan/Represent.lean).
On **each closed cone**, one triple of rational coefficients must give
the homogeneous quadratic formula for every pair of nonnegative real
weights, including both rays and the origin. If this holds and `g` agrees
with `G` on rational inputs after casting, `eval_compile_samples` proves
that `compile (samples g)` evaluates to `G` everywhere. The proof recovers
the table provided by `represent`. The computation never needs that witness.

**Finite samples alone cannot establish membership.** In
[Normalize.lean](Normalize.lean), `resolved_coneQuadratic` obtains the
formulas from the forward orientation of `Language.Resolved` via
`Rays.quadratic_sound`. If resolution fails, using
`eval_normalize_of_coneQuadratic` requires an independent proof of the
formulas for the flux.

For any flux, `normalize f = compile (sampleFlux f)` belongs to
`Language.Quadratic` (`normalize_mem`) and normalizing twice gives the same
syntax (`normalize_idempotent`). For resolved inputs the following also hold.

- `eval_normalize` preserves evaluation at every real input.
- `H_normalize` preserves the update for every real triple and step ratio.
- `monotoneUnderCFL_normalize_iff` preserves monotonicity at every real bound.
- `sampleFlux_eq_iff` characterizes equality everywhere by table equality
  for two resolved fluxes.

## Focused replay

With the pinned dependencies already built, run from the repository root

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/reconstruct/replay.py
```

[replay.py](replay.py) accepts an absolute, path-separated `LEAN_PATH`
or uses `lean/.lake/packages/*/.lake/build/lib/lean`. It feeds a single
module to the pinned Lean in `lean/` with `-j1` and warnings as errors.
Axiom reports may contain only `propext`, `Classical.choice` and
`Quot.sound`. [Tests.lean](Tests.lean) checks asymmetric coefficients,
a normalized flux away from the sample positions, and a square with an
added literal zero whose formulas can be proved despite failed resolution.
