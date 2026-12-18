# Certifying both sides of the inferred CFL radius

For the bound-free local Rusanov input the replay returns **R = 1/3**.
For every real λ > 0 and c ≥ 0 the update is monotone on the CFL box
exactly when c ≤ R. For each c > R there is a strictly decreasing ordered
pair at that same λ. The box at zero is a singleton.

## Replay

Run in Bash from the repository root with the pinned Lean toolchain and
matching prebuilt Mathlib. Set `packages` to the absolute packages path.

```bash
packages="$PWD/lean/.lake/packages"
printf -v paths '%s:' "$packages"/*/.lake/build/lib/lean
export LEAN_PATH="${paths%:}"
uv run --offline --no-cache --no-project python -B research/numspec-semantics/sectors/check_sharp.py
uv run --offline --no-cache --no-project python -B -O research/numspec-semantics/sectors/test_sharp.py -v
```

[The driver](check_sharp.py) calls [ray discovery and serialization](../rays/check_rays.py)
and appends fixed Lean files. Only the original ten rational slots enter
the source. One `lean -j1 -DwarningAsError=true --stdin` run from `lean/`
checks the proofs. A separate `#guard` exercises the Boolean directly.
The driver requires exact axiom reports listing
`propext`, `Classical.choice` and `Quot.sound`.

## What Lean checks

For each interface orientation, [Check.lean](Check.lean) uses eight closed
cones given by the two signs and the order of the magnitudes. Each cone
gives two rational coefficients for the secant slope. For each first-slot
sign, [candidate](Sharp.lean) folds over the other sign, both orders and
both coefficients. A separate pass checks every coefficient against zero
and the candidate. Negative coefficients and unresolved branches fail.

For negative and positive signs respectively, the forward maxima are
(1, 2) and the reversed, negated flux gives (2, 1). For each sign the
sum times R must be at most one. [Glue.lean](Glue.lean) joins secants at
equal magnitudes and at zero. The hand bounds serve only as calibration.

`NumSpec.Sectors.certify` takes any typed `Flux` and `Rays.Certificate`.
It uses the same radius for both budgets and the [ray check](../rays/README.md).
`sharp` combines the lower proof with `Rays.sound`, and `step_iff` gives the
fixed-step equivalence. [Local.lean](Local.lean) applies `sharp` to
`Paper.localFlux` and `Rays.Local.cert` by kernel reduction. It identifies
the radius with 1/3 to recover both [independent targets](../../next-paper/independent-target/full/target.lean)
through [the bridge](../Bridge.lean).

[Examples](Examples.lean) include a ray certificate at 2/3 that fails the
budgets, negative and unresolved sectors with passing rays, and successful
certification of L|L| at 1/2. [Tests](test_sharp.py) cover corrupted reports,
malformed slots and kernel rejection of a wrong radius.

The JSON-to-`Paper.localFlux` translation is trusted and manual. The cone
partition is fixed and branch resolution can fail. Lean certifies the
returned value for this input independently of the Python search. This
does not establish optimizer correctness or completeness.
