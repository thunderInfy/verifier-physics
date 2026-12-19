# Finite flux samples can miss a zero CFL radius

`NumSpec.Invisible.finite_sample S` takes any list of real pairs, including
the empty list. It pairs `Join.Examples.local_third` with the existence of
a rational-coefficient `Flux` term that agrees with `Paper.localFlux` at
every entry of `S`, satisfies `g(x,x) = x²/2`, is positively homogeneous
of degree two, and has `Join.Sharp g 0`. Neither the list nor the new term
needs a sector certificate.

## Construction

[Finite.lean](Finite.lean) chooses a rational `0 < e ≤ 1/2` by induction.
Start with `1/2`. For each sample with `p,q > 0`, take the minimum of the
current cut and a positive rational strictly below `q/p`. All previous
upper bounds survive. [Flux.lean](Flux.lean) defines the syntax and proves
the following real evaluation formula in `formula`.

```text
F(p,q) = (p² + q²)/4 − max(|p|,|q|) (q − p)/2
g(p,q) = F(p,q) + max(0, min(q, e p − q))² / e
```

The added term vanishes outside `0 < q < e p`, which excludes every sample
and the diagonal. The peak at `q = e p/2` for `p > 0` adds `e p²/4`.
This cancels the negative term in the local flux change, leaving
`g(p,e p/2) − g(p,0) = p² e²/16` by `gap`.

For any real `c, λ > 0`, put `p = c/λ`. The ordered triples `(0,p,0)` and
`(0,p,e p/2)` lie in the box. The incoming flux stays fixed, so the
outgoing increase makes `H` strictly smaller on the second triple.
`drop` proves this directly. `sharp_zero` combines it with
`Sectors.monotone_zero` to cover the whole nonnegative CFL range.

## What the sixteen values determine

[Examples.lean](Examples.lean) checks the case `e = 1/2` by kernel
evaluation over the rationals. `sixteen` gives equality on all signed
unit axes and diagonals and on all sign choices of `(2,1)` and `(1,2)`.
`unit_gap` gives the increase `1/64` from `(1,0)` to `(1,1/4)`.
These rational evaluations transfer to the reals by `NumSpec.eval_cast`.

Within the class resolved as a homogeneous quadratic on each of the eight
cones, these values determine the flux and hence the optimal radius.
In each cone the table supplies both generators and their sum. In generator
coordinates, the values of `A u² + B u v + D v²` there are `A`, `D` and
`A + B + D`. The altered term switches branches inside the cone
`p ≥ q ≥ 0`. Indeed, `unresolved` proves that the forward coefficient
query returns `none`, so the sector check cannot accept that cone.

## Consequence for deterministic queries

Suppose a deterministic procedure learns about a general flux only by
querying exact values at real pairs. Assume there is no known restriction
on internal cut positions that excludes arbitrarily small positive cuts.
Run it on the local flux and suppose it stops after finitely many queries.
Apply `finite_sample` to the list of queried pairs. On the resulting flux,
each identical prefix of answers forces the same next query or stopping
decision. Induction gives the same transcript and output, even for
adaptive queries. Any positive lower bound returned on the local flux
would therefore be unsound on the altered flux.

This transcript argument is a consequence in prose. It leaves open
symbolic methods that inspect the term and makes no general claim about
randomized protocols.

## Replay

From the repository root, run

```bash
bash research/numspec-semantics/invisible/check.sh
```

The script uses prebuilt packages under `lean/.lake/packages` by default.
Set `LEAN_PACKAGES` to another prebuilt packages directory to override it.
It reads the pinned toolchain from `lean/lean-toolchain`, concatenates the
dependencies and proofs into one module, and runs
`lean -j1 -DwarningAsError=true --stdin`. It compares the full output with
the expected diagnostics and axiom reports for `propext`, `Classical.choice`
and `Quot.sound`.
