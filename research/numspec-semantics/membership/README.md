# Finite exact values cannot certify the eight-cone promise

[Fourteen values](../queryupper/Query.lean) determine a consistent rational
quadratic spline on the eight closed cones **given membership**. Even after
any finite number of additional adaptive queries, those values cannot
establish membership in the broader admissible syntax.

## Statement

In [`NumSpec.Membership`](Membership.lean), `InClass f` means
`Fan.ConeQuadratic (fun p q => eval p q f)`. On each closed cone a single
rational quadratic form must work at all nonnegative real weights.
[`Adaptive.Admissible`](../adaptive/Uniform.lean) requires consistency
`f(x,x) = x²/2` and homogeneity `f(ap,aq) = a² f(p,q)` for real `a ≥ 0`.

For every admissible member `f`, list `S` of real pairs and real `ε > 0`,
`close_sample hf cf S hε` produces one admissible `Flux` term `g` with all
of the following properties.

- `¬ InClass g` and [`Join.Sharp g 0`](../join/Positive.lean) hold. Every
  positive CFL bound admits a strict violation at every positive step ratio.
- `|g(p,q) − f(p,q)| < ε` throughout the unit box.
- Exact values agree throughout `S`, including samples outside the box.
- `replies f = replies g` as functions `Fin 14 → ℚ`. These are the rational
  evaluations at `QueryUpper.position`. By `replies_agree`, their real casts
  are the corresponding exact real observations.

`matching_run hf cf run hε` uses the ordered queries of any terminating
deterministic [policy](../adaptive/Protocol.lean) as `S`. Equal answers give
equal histories at every step by `RunFrom.replay`, so the same questions
and output occur on `g`. This includes empty runs and repeated questions.
The fourteen fixed points impose extra constraints on the construction
without adding questions to the run.

`SoundYes π` requires every run returning `true` on an admissible term to
imply membership. Then `no_sound_yes sound hf xs` excludes a `true` run
on **any** admissible input. Soundness would make that input a member,
and replay would imply membership of the matching nonmember. The argument
requires only the one finite run and only covers deterministic policies
whose access to the flux consists of exact point values.

## Why the nonmembership proof works at radius zero

`distinct_sample` first chooses a rational height `0 < t < ε/2` and a
rational [cut](../invisible/Finite.lean) `0 < e ≤ 1/2` avoiding all the
samples. The [perturbation](../density/Perturbation.lean) adds

```text
(4t/e²) · max(0, min(q, ep − q))²
```

to `f(p,q)`. This preserves admissibility, vanishes on the samples and
has height exactly `t` at `(1,e/2)`. Its size on the unit box is at most
`t`. Apply [`Density.close_sample`](../density/Samples.lean) to this altered
flux with tolerance `ε/2`, **including the peak in the sample list**.
This forces sharp radius zero while preserving the strict difference
from `f`. The triangle inequality gives the desired error.

`close_sample` includes all fourteen positions before either perturbation.
If `g` were also a member, `eq_of_replies` would reconstruct both functions
from the same vector via `QueryUpper.reconstruct`. Equality at the preserved
peak is impossible. This argument uses the functions' values and needs
no assumption on the radius or syntactic resolution of `f`.

## What discovery certifies

`same_discovery` gives the same `.accepted d` on both reply vectors,
including all certificate coordinates. The checker call is
`Center.certify (QueryUpper.flux (replies g)) d`. The compiled representative
agrees with `f` everywhere and differs from `g` at the peak. Direct symbolic
discovery `Discover.burgers g` returns `.unsupported` by `unsupported`,
since resolution would imply the cone formulas.

By `radius_zero_iff`, the shared certificate reports zero exactly when
`Join.Sharp f 0`. A positive reported radius is wrong for `g`. When `f`
already has radius zero, the number is correct for both by coincidence.
`central_example` proves this case for the [central flux](../identify/Examples.lean)
`(p² + q²)/4` with arbitrary extra samples and tolerance. Even here,
acceptance cannot establish equality between the queried term and the compiled
representative on all real inputs.

## Offline replay

From the repository root with the pinned toolchain and prebuilt packages, run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/membership/replay.py
```

The [replay](replay.py) defaults to `lean/.lake/packages/*/.lake/build/lib/lean`
and accepts an absolute path-separated `LEAN_PATH` override. It joins the
sources in one module, pins `lean/lean-toolchain`, runs
`lean -j1 -DwarningAsError=true --stdin`, and checks the diagnostics and
axiom reports using [the discovery replay](../discover/replay.py). The
only allowed axioms are `propext`, `Classical.choice` and `Quot.sound`.
