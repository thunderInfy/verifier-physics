# A6 mutation round 2: Julia's dispatch beside A6's, per round-2 toy

Julia 1.10.14, which() as in julia_a6.py (entry 20261211T204516Z, part 4). Regenerate: `uv run python benchmark/ec_s4/v4/julia_a6r2.py` (after run_toys_a6r2.py).

**Soundness failures (A6 picked a method Julia does not pick): 0.**

| toy | entry | load (expected) | call (reader types) [phase] | A6 | Julia | agree |
|---|---|---|---|---|---|---|
| two_line_declaration | R1 | ok (ok) | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | src/equations.jl:8 | - |
| qualified_definition | R2 | ok (ok) | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | src/equations.jl:5 | - |
| interpolated_quote | R3 | ok (ok) | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | src/equations.jl:5 | - |
| macro_definition | R4 | ok (ok) | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | src/equations.jl:5 | - |
| eval_other_name | R5 | ok (ok) | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | src/equations.jl:5 | - |
| macro_call_names | R6 | ok (ok) | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | src/equations.jl:5 | - |
| one_line_declaration | R7 | ok (ok) | cons2prim(None, CompressibleEulerEquations1D) [scan] | picked src/equations.jl:7 | src/equations.jl:7 | yes |
| one_line_declaration | R7 | ok (ok) | cons2prim(SVector, CompressibleEulerEquations1D) [evaluation] | picked src/equations.jl:7 | src/equations.jl:7 | yes |
| interpolated_signature | R8 | load error: LoadError: syntax: "$" expression outside quote around /tmp/a6jl_o60rqtm1/src/equations.jl:16 (error) | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | src/equations.jl:5 | - |
| bounded_variable_disjoint | R9 | ok (ok) | cons2prim(None, CompressibleEulerEquations1D) [scan] | picked src/equations.jl:7 | src/equations.jl:7 | yes |
| bounded_variable_disjoint | R9 | ok (ok) | cons2prim(SVector, CompressibleEulerEquations1D) [evaluation] | picked src/equations.jl:7 | src/equations.jl:7 | yes |
| diagonal_variable | R10 | ok (ok) | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | error: no unique matching method found for the specified argument types | - |
| float_specific_declared | R11 | ok (ok) | cons2prim(None, CompressibleEulerEquations1D) [scan] | picked src/equations.jl:5 | src/equations.jl:5 | yes |
| float_specific_declared | R11 | ok (ok) | kinetic(Float64, CompressibleEulerEquations1D) [scan] | refused | src/equations.jl:24 | - |
| unknown_argument | R12 | ok (ok) | velocity(None, CompressibleEulerEquations1D) [scan] | refused | error: no unique matching method found for the specified argument types | - |
| abstract_declared_below | R13 | ok (ok) | velocity(AbstractVector, CompressibleEulerEquations1D) [scan] | refused | error: no unique matching method found for the specified argument types | - |
| unknown_supertype_chain | R14 | ok (ok) | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | src/equations.jl:5 | - |
| no_method | R15 | ok (ok) | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | error: no unique matching method found for the specified argument types | - |
| picked_then_unknown | R16 | ok (ok) | cons2prim(None, CompressibleEulerEquations1D) [scan] | picked src/equations.jl:5 | src/equations.jl:5 | yes |

## The call each toy's entry line names: expected pick vs Julia

| toy | entry | call | expected (entry) | Julia | as expected |
|---|---|---|---|---|---|
| two_line_declaration | R1 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | src/equations.jl:8 | yes |
| qualified_definition | R2 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | src/equations.jl:5 | yes |
| interpolated_quote | R3 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | src/equations.jl:5 | yes |
| macro_definition | R4 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | src/equations.jl:5 | yes |
| eval_other_name | R5 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | src/equations.jl:5 | yes |
| macro_call_names | R6 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | src/equations.jl:5 | yes |
| one_line_declaration | R7 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | src/equations.jl:7 | yes |
| interpolated_signature | R8 | cons2prim(SVector, CompressibleEulerEquations1D) | error | src/equations.jl:5 | NO |
| bounded_variable_disjoint | R9 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | src/equations.jl:7 | yes |
| diagonal_variable | R10 | cons2prim(SVector, CompressibleEulerEquations1D) | error | error: no unique matching method found for the specified argument types | yes |
| float_specific_declared | R11 | kinetic(Float64, CompressibleEulerEquations1D) | src/equations.jl|@inline kinetic(v::AbstractFloat, equations::CompressibleEulerEquations1D) = 0.5 * v^2 | src/equations.jl:24 | yes |
| unknown_argument | R12 | velocity(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline velocity(u::SVector, equations::CompressibleEulerEquations1D) = u[2] / u[1] | src/equations.jl:9 | yes |
| abstract_declared_below | R13 | velocity(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline velocity(u::SVector, equations::CompressibleEulerEquations1D) = u[2] / u[1] | src/equations.jl:9 | yes |
| unknown_supertype_chain | R14 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | src/equations.jl:5 | yes |
| no_method | R15 | cons2prim(SVector, CompressibleEulerEquations1D) | error | error: no unique matching method found for the specified argument types | yes |
| picked_then_unknown | R16 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | src/equations.jl:5 | yes |

Expected picks met: 15 of 16; loads as expected: 16 of 16.

