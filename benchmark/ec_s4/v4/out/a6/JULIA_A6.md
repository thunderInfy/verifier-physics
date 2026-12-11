# A6 [dispatch:unique]: Julia's dispatch beside A6's, per toy

Julia 1.10.14, which() on each toy package with stub StaticArrays / MuladdMacro / imported packages, ext/ loaded (entry 20261211T105456Z, part 9). Argument types: same-source struct S -> S{Float64} (one type parameter) or S; SVector -> SVector{3, Float64}; Int; Float64; unknown -> Any; a declared type as is. Regenerate: `uv run python benchmark/ec_s4/v4/julia_a6.py` (after run_toys_a6.py).

**Soundness failures (A6 picked a method Julia does not pick): 0.**

| toy | entry | load | call (reader types) [phase] | A6 | Julia | agree |
|---|---|---|---|---|---|---|
| two_dims | T1 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | picked src/equations.jl:5 | src/equations.jl:5 | yes |
| two_dims | T1 | ok | cons2prim(SVector, CompressibleEulerEquations1D) [evaluation] | picked src/equations.jl:5 | src/equations.jl:5 | yes |
| two_dims_swapped_1d | T2 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | picked src/equations.jl:5 | src/equations.jl:5 | yes |
| two_dims_swapped_1d | T2 | ok | cons2prim(SVector, CompressibleEulerEquations1D) [evaluation] | picked src/equations.jl:5 | src/equations.jl:5 | yes |
| other_dimension_swapped | T3 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | picked src/equations.jl:5 | src/equations.jl:5 | yes |
| other_dimension_swapped | T3 | ok | cons2prim(SVector, CompressibleEulerEquations1D) [evaluation] | picked src/equations.jl:5 | src/equations.jl:5 | yes |
| split_files | T4 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | picked src/equations.jl:5 | src/equations.jl:5 | yes |
| split_files | T4 | ok | cons2prim(SVector, CompressibleEulerEquations1D) [evaluation] | picked src/equations.jl:5 | src/equations.jl:5 | yes |
| other_arity | T5 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | picked src/equations.jl:5 | src/equations.jl:5 | yes |
| other_arity | T5 | ok | cons2prim(SVector, CompressibleEulerEquations1D) [evaluation] | picked src/equations.jl:5 | src/equations.jl:5 | yes |
| sibling_abstract | T6 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | picked src/equations.jl:8 | src/equations.jl:8 | yes |
| sibling_abstract | T6 | ok | cons2prim(SVector, CompressibleEulerEquations1D) [evaluation] | picked src/equations.jl:8 | src/equations.jl:8 | yes |
| free_type_parameter | T7 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | picked src/equations.jl:5 | src/equations.jl:5 | yes |
| free_type_parameter | T7 | ok | cons2prim(SVector, CompressibleEulerEquations1D) [evaluation] | picked src/equations.jl:5 | src/equations.jl:5 | yes |
| scalar_helper | T8 | ok | pressure(None, None, None, CompressibleEulerEquations1D) [scan] | picked src/equations.jl:16 | src/equations.jl:16 | yes |
| scalar_helper | T8 | ok | pressure(Float64, Float64, Float64, CompressibleEulerEquations1D) [evaluation] | picked src/equations.jl:16 | src/equations.jl:16 | yes |
| int_literal_int64 | T9 | ok | weight(Int, CompressibleEulerEquations1D) [scan] | picked src/equations.jl:16 | src/equations.jl:16 | yes |
| muladd | T10 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | picked src/equations.jl:7 | src/equations.jl:7 | yes |
| muladd | T10 | ok | cons2prim(SVector, CompressibleEulerEquations1D) [evaluation] | picked src/equations.jl:7 | src/equations.jl:7 | yes |
| evalpoly | T11 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | picked src/equations.jl:5 | src/equations.jl:5 | yes |
| evalpoly | T11 | ok | cons2prim(SVector, CompressibleEulerEquations1D) [evaluation] | picked src/equations.jl:5 | src/equations.jl:5 | yes |
| reading_s | T12 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | picked src/equations.jl:5 | src/equations.jl:5 | yes |
| reading_s | T12 | ok | cons2prim(SVector, CompressibleEulerEquations1D) [evaluation] | picked src/equations.jl:5 | src/equations.jl:5 | yes |
| fragment | T13 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | picked src/equations.jl:5 | src/equations.jl:5 | yes |
| fragment | T13 | ok | cons2prim(SVector, CompressibleEulerEquations1D) [evaluation] | picked src/equations.jl:5 | src/equations.jl:5 | yes |
| float_claim | T14 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | picked src/equations.jl:5 | src/equations.jl:5 | yes |
| float_claim | T14 | ok | cons2prim(SVector, CompressibleEulerEquations1D) [evaluation] | picked src/equations.jl:5 | src/equations.jl:5 | yes |
| two_applicable | M1 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | src/equations.jl:5 | - |
| untyped_fallback | M2 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | src/equations.jl:5 | - |
| float_specialised | M3 | ok | (no A6 decision) | - | - | - |
| narrowed_type_parameter | M4 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | src/equations.jl:12 | - |
| bounded_type_parameter | M5 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | src/equations.jl:5 | - |
| default_argument | M6 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | src/equations.jl:12 | - |
| vararg | M7 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | src/equations.jl:5 | - |
| keyword_method | M8 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | src/equations.jl:5 | - |
| ext_method | M9 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | src/equations.jl:5 | - |
| macro_method | M10 | ok | (no A6 decision) | - | - | - |
| eval_method | M11 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | src/equations.jl:5 | - |
| julia_ambiguous | M12 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | src/equations.jl:5 | - |
| abstract_declared_argument | M13 | ok | velocity(AbstractVector, CompressibleEulerEquations1D) [scan] | refused | src/equations.jl:6 | - |
| dimension_in_type_parameter | M14 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | src/equations.jl:11 | - |
| val_orientation | M15 | ok | flux_toy(None, None, None, CompressibleEulerEquations1D) [scan] | refused | error: no unique matching method found for the specified argument types | - |
| imported_name | M16 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | src/equations.jl:5 | - |
| key_name_several | M17 | ok | (no A6 decision) | - | - | - |
| same_signature_two_files | M18 | ok | cons2prim(None, CompressibleEulerEquations1D) [scan] | refused | src/extra.jl:1 | - |
| single_method_narrowed | K1 | ok | (no A6 decision) | - | - | - |

## The call each toy's entry line names: Julia's expected pick (entry) vs Julia

| toy | entry | call | expected (entry) | Julia | as expected |
|---|---|---|---|---|---|
| two_dims | T1 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | src/equations.jl:5 | yes |
| two_dims_swapped_1d | T2 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | src/equations.jl:5 | yes |
| other_dimension_swapped | T3 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | src/equations.jl:5 | yes |
| split_files | T4 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | src/equations.jl:5 | yes |
| other_arity | T5 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | src/equations.jl:5 | yes |
| sibling_abstract | T6 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::AbstractEulerEquations) | src/equations.jl:8 | yes |
| free_type_parameter | T7 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D{RealT}) where {RealT} | src/equations.jl:5 | yes |
| scalar_helper | T8 | pressure(Float64, Float64, Float64, CompressibleEulerEquations1D) | src/equations.jl|@inline pressure(rho, rho_v1, rho_e, equations::CompressibleEulerEquations1D) = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1^2 / rho) | src/equations.jl:16 | yes |
| int_literal_int64 | T9 | weight(Int, CompressibleEulerEquations1D) | src/equations.jl|@inline weight(k::Int64, equations::CompressibleEulerEquations1D) = 0.5 | src/equations.jl:16 | yes |
| muladd | T10 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | src/equations.jl:7 | yes |
| evalpoly | T11 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | src/equations.jl:5 | yes |
| reading_s | T12 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | src/equations.jl:5 | yes |
| fragment | T13 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | src/equations.jl:5 | yes |
| float_claim | T14 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | src/equations.jl:5 | yes |
| two_applicable | M1 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u::AbstractVector, equations::CompressibleEulerEquations1D) | src/equations.jl:12 | yes |
| untyped_fallback | M2 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | src/equations.jl:5 | yes |
| float_specialised | M3 | half(Float64) | src/equations.jl|@inline half(x::Float64) = 0.5 * x | src/equations.jl:12 | yes |
| narrowed_type_parameter | M4 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations) | src/equations.jl:12 | yes |
| bounded_type_parameter | M5 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D{RealT}) where {RealT <: AbstractFloat} | src/equations.jl:5 | yes |
| default_argument | M6 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D, scale = 1) | src/equations.jl:12 | yes |
| vararg | M7 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | src/equations.jl:5 | yes |
| keyword_method | M8 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D; scale = 1) | src/equations.jl:5 | yes |
| ext_method | M9 | cons2prim(SVector, CompressibleEulerEquations1D) | ext/ToyExt.jl|@inline function ToyPkg.cons2prim(u::SVector, equations::ToyPkg.CompressibleEulerEquations1D) | ext/ToyExt.jl:6 | yes |
| macro_method | M10 | cons2prim(SVector, CompressibleEulerEquations1D) | src/extra.jl|        @inline function cons2prim(u, equations::$T) | src/extra.jl:3 | yes |
| eval_method | M11 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | src/equations.jl:5 | yes |
| julia_ambiguous | M12 | cons2prim(SVector, CompressibleEulerEquations1D) | error | error: no unique matching method found for the specified argument types | yes |
| abstract_declared_argument | M13 | velocity(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline velocity(u::SVector, equations::CompressibleEulerEquations1D) = u[2] / u[1] | src/equations.jl:5 | yes |
| dimension_in_type_parameter | M14 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::AbstractEulerEquations{1}) | src/equations.jl:11 | yes |
| val_orientation | M15 | flux_toy(SVector, SVector, =Val{1}, CompressibleEulerEquations1D) | src/flux.jl|@inline function flux_toy(u_ll, u_rr, ::Val{1}, equations::CompressibleEulerEquations1D) | src/flux.jl:3 | yes |
| imported_name | M16 | cons2prim(SVector, CompressibleEulerEquations1D) | src/equations.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | src/equations.jl:5 | yes |
| key_name_several | M17 | flux_toy(SVector, SVector, Int, CompressibleEulerEquations1D) | src/flux.jl|@inline function flux_toy(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D) | src/flux.jl:1 | yes |
| same_signature_two_files | M18 | cons2prim(SVector, CompressibleEulerEquations1D) | src/extra.jl|@inline function cons2prim(u, equations::CompressibleEulerEquations1D) | src/extra.jl:1 | yes |
| single_method_narrowed | K1 | cons2prim(SVector, CompressibleEulerEquations1D) | error | error: no unique matching method found for the specified argument types | yes |

Entry's Julia expectations met: 33 of 33.

