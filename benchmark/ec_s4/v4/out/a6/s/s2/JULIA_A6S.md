# A6 single-method toys: Julia's dispatch beside A6's

Julia 1.10.14, which() as in julia_a6.py (entry 20261211T223154Z, part 6): every A6 decision, every single-method call A6 judged yes ('single-yes': read as before) and the call the entry names. Types: E1D -> E1D{Float64}, SVector -> SVector{3, Float64}, Int, Float64, unknown -> Any. Regenerate: `uv run python benchmark/ec_s4/v4/julia_a6s.py [--out DIR]` (after run_toys_a6s.py).

**Soundness failures (A6 picked, or judged a single method yes, where Julia picks another method or none): 0.**

| toy | entry | load | call (reader types) [phase] | A6 | Julia | agree |
|---|---|---|---|---|---|---|
| key_abstract_state | S13 | ok | cons2prim(AbstractVector, CompressibleEulerEquations1D) [scan] | refused | error: no unique matching method found for the specified argument types | - |
| shadowed_tabled_name | S14 | ok | axis_weight(Integer) [scan] | refused | src/equations.jl:14 | - |
| shadowed_tabled_name | S14 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | single-yes src/equations.jl:5 | src/equations.jl:5 | yes |

## The call each toy's entry line names: expected pick vs Julia

| toy | entry | call | expected (entry) | Julia | as expected |
|---|---|---|---|---|---|
| key_abstract_state | S13 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u::SVector, equations::CompressibleEulerEquations1D) | src/equations.jl:5 | yes |
| shadowed_tabled_name | S14 | axis_weight(Int) | error | error: no unique matching method found for the specified argument types | yes |

Expected picks met: 2 of 2; loads: 2 of 2.

