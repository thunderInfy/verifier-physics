# Certified Burgers synthesis from four rational values

`NumSpec.Rigidity.Synthesis.synthesize A B C W` takes the values at
`(1,0), (0,-1), (-1,1), (1,-1)`, in that order. The scale is fixed at one.
It returns `Option (Flux × Rays.Certificate)`. For
`A,B ≥ 1/2`, `C ≤ 0` and `W ≥ max A B`, it compiles a rational expression
and returns the certificate selected by `Discover.burgers`.

[Synthesis.lean](Synthesis.lean) normalizes to `a = 2A-1`, `b = 2B-1`,
`z = -2C`, `k = W`. It uses the [inverse compiler](../rigidity/inverse/)
and its joint corrections, a squared minimum for lowering, and a difference
of squares for raising in either orientation. A product covers excess above
the [explicit construction's cap](../four-explicit/). Theorems
`compile_quadratic` and `eval_compile` prove grammar membership and equality
to that construction for every real input pair.

`synthesize_complete` and `synthesize_sound` give a `Solution` with exact
rational observations, consistency, checker acceptance and real monotonicity
at the discovered positive radius. Its normalized formula is

```
D = max(a, b, (a+b+z)/2)
m = max(z, |a-b|-1)
radius = 1 / max(1+D, W+m/2)
```

Equivalently the denominator is `max(2A, 2B, A+B-C, W-C, W+|A-B|-1/2)`.
The [four-value bound](../four-data/) applies to every real consistent flux
matching those four values. `rejected_iff` equates rejection with absence of
any such flux with a positive CFL number. Text expressibility in a
digit grammar remains a separate question.

## Offline replay

From the repository root, with the pinned Lean toolchain and prebuilt
dependencies available, run

```sh
uv run --offline --no-project python research/numspec-semantics/four-synthesis/replay.py
```

Set `LEAN_PATH` to absolute library directories if the prebuilt packages
are outside `lean/.lake/packages`. The driver checks 178 inherited and 11
new axiom reports in order and compares the nine [evaluations](Examples.lean)
exactly. Each success prints the radius, checker result, observation match
and a probe at `(1/2,-1)`. The first five use three measured local Rusanov
values. The final four exercise unequal axes, both orientations of raising
and a raise combined with a product.
