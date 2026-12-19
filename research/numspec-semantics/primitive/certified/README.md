# Prefix contacts from a certified Burgers file

`NumSpec.Primitive.Certified.certified_file` takes only
`Pipeline.run bytes = .certified d v` and `d.radius = 1`. It returns the
decoded flag and tree with the decoder equality. For the tree's real
semantics `F`, `Solver` gives consistency, CFL-one monotonicity and the
unique rational `θ ∈ [0,1]` with `F = UnitRadius.flux θ`. The formula uses
the certified expression language.

Fix any `λ > 0`. For summable rows on ℤ with `λ |u j| ≤ 1` at every site,
`Solver.evolution` gives `Cumulative.Evolution` at every finite step. This
includes summability of rows and interface fluxes, the CFL bound, conserved
mass, the prefix update identity and preservation in both directions of
all prefix lower bounds and suffix upper bounds.

For any initial prefix lower bound `r`, `Solver.eq_lower_iff` says the next
prefix equals `r` at a site exactly if it already did, or both neighbors
equaled `r`, the site equaled `r + 1/λ` and `θ = 1`. No minimum needs to
be attained. With `R = 1/λ`, the corner flux is `(1 + θ) R² / 2`.
Thus `Solver.lt_iff_stable` characterizes `θ < 1` by unchanged contacts for
every such row, time, bound and site. At `θ = 1`, `Solver.endpoint_peak`
uses the row `R, -R` at sites 0 and 1 and zero elsewhere. Its prefix is
`R` at 0 and zero elsewhere, then identically zero after one step.

Run `uv run --offline --no-sync python3 research/numspec-semantics/primitive/certified/replay.py`
from the repository root with prebuilt packages in `lean/.lake/packages`
or an absolute `LEAN_PATH`. The replay assembles one module, runs the
pinned Lean with warnings as errors and checks exact declaration names
and axiom reports.
