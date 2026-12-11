# A6 single-method toys: Julia's dispatch beside A6's

Julia 1.10.14, which() as in julia_a6.py (entry 20261211T223154Z, part 6): every A6 decision, every single-method call A6 judged yes ('single-yes': read as before) and the call the entry names. Types: E1D -> E1D{Float64}, SVector -> SVector{3, Float64}, Int, Float64, unknown -> Any. Regenerate: `uv run python benchmark/ec_s4/v4/julia_a6s.py [--out DIR]` (after run_toys_a6s.py).

**Soundness failures (A6 picked, or judged a single method yes, where Julia picks another method or none): 0.**

| toy | entry | load | call (reader types) [phase] | A6 | Julia | agree |
|---|---|---|---|---|---|---|
| k1_narrowed | S1 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | error: no unique matching method found for the specified argument types | - |
| k1_bounded_float32 | S2 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | error: no unique matching method found for the specified argument types | - |
| diagonal_where | S3 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | error: no unique matching method found for the specified argument types | - |
| bounded_where_applies | S4 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | single-yes src/equations.jl:5 | src/equations.jl:5 | yes |
| bounded_where_applies | S4 | ok | cons2prim(SVector, CompressibleEulerEquations1D) [evaluation] | single-yes src/equations.jl:5 | src/equations.jl:5 | yes |
| abstract_param_applies | S5 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | single-yes src/equations.jl:5 | src/equations.jl:5 | yes |
| abstract_param_applies | S5 | ok | weight(Int, CompressibleEulerEquations1D) [scan] | single-yes src/equations.jl:12 | src/equations.jl:12 | yes |
| abstract_param_applies | S5 | ok | cons2prim(SVector, CompressibleEulerEquations1D) [evaluation] | single-yes src/equations.jl:5 | src/equations.jl:5 | yes |
| unknown_argument_single | S6 | ok | velocity(None, CompressibleEulerEquations1D) [scan] | refused | error: no unique matching method found for the specified argument types | - |
| unknown_argument_single | S6 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | single-yes src/equations.jl:7 | src/equations.jl:7 | yes |
| state_typed_single | S7 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | error: no unique matching method found for the specified argument types | - |
| float64_single | S8 | ok | half(None) [scan] | refused | error: no unique matching method found for the specified argument types | - |
| float64_single | S8 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | single-yes src/equations.jl:5 | src/equations.jl:5 | yes |
| no_method_single | S9 | ok | (no A6 decision, no single-method yes) | - | - | - |
| two_line_declaration_single | S10 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | single-yes src/equations.jl:8 | src/equations.jl:8 | yes |
| two_line_declaration_single | S10 | ok | cons2prim(SVector, CompressibleEulerEquations1D) [evaluation] | single-yes src/equations.jl:8 | src/equations.jl:8 | yes |
| two_line_declaration_two_methods | S11 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | picked src/equations.jl:8 | src/equations.jl:8 | yes |
| two_line_declaration_two_methods | S11 | ok | cons2prim(SVector, CompressibleEulerEquations1D) [evaluation] | picked src/equations.jl:8 | src/equations.jl:8 | yes |
| two_line_declaration_qualified | S12 | load error: LoadError: ParseError: | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | error: ToyPkg.cons2prim not defined | - |

## The call each toy's entry line names: expected pick vs Julia

| toy | entry | call | expected (entry) | Julia | as expected |
|---|---|---|---|---|---|
| k1_narrowed | S1 | cons2prim(SVector, CompressibleEulerEquations1D) | error | error: no unique matching method found for the specified argument types | yes |
| k1_bounded_float32 | S2 | cons2prim(SVector, CompressibleEulerEquations1D) | error | error: no unique matching method found for the specified argument types | yes |
| diagonal_where | S3 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u::AbstractVector{T}, equations::CompressibleEulerEquations1D{T}) where {T} | src/equations.jl:5 | yes |
| bounded_where_applies | S4 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::T) where {T <: CompressibleEulerEquations1D} | src/equations.jl:5 | yes |
| abstract_param_applies | S5 | weight(Int, CompressibleEulerEquations1D) | src/equations.jl|@inline weight(k::Integer, equations::CompressibleEulerEquations1D) = 0.5 | src/equations.jl:12 | yes |
| unknown_argument_single | S6 | velocity(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline velocity(u::SVector, equations::CompressibleEulerEquations1D) = u[2] / u[1] | src/equations.jl:5 | yes |
| state_typed_single | S7 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u::SVector, equations::CompressibleEulerEquations1D) | src/equations.jl:5 | yes |
| float64_single | S8 | half(Float64) | src/equations.jl|@inline half(x::Float64) = 0.5 * x | src/equations.jl:12 | yes |
| no_method_single | S9 | cons2prim(SVector, CompressibleEulerEquations1D) | error | error: no unique matching method found for the specified argument types | yes |
| two_line_declaration_single | S10 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | src/equations.jl:8 | yes |
| two_line_declaration_two_methods | S11 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | src/equations.jl:8 | yes |
| two_line_declaration_qualified | S12 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | error: ToyPkg.cons2prim not defined | NO |

Expected picks met: 11 of 12; loads: 11 of 12.

