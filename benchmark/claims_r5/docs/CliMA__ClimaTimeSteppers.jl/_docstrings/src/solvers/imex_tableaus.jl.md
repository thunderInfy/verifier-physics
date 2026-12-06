# Docstrings from src/solvers/imex_tableaus.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: IMEXTableau (src/solvers/imex_tableaus.jl, line 35)]
signature: struct IMEXTableau{AE <: SPCO, BE <: SPCO, CE <: SPCO, AI <: SPCO, BI <: SPCO, CI <: SPCO}

    IMEXTableau(; a_exp, a_imp, [b_exp], [b_imp], [c_exp], [c_imp])

A pair of Butcher tableaux for IMEX (implicit-explicit) Runge-Kutta methods.

The explicit tableau must be strictly lower triangular and the implicit tableau
lower triangular (DIRK). Usually constructed indirectly via an algorithm name
such as [`ARS343`](@ref).

# Keyword Arguments
- `a_exp`: explicit Butcher matrix (strictly lower triangular, required)
- `a_imp`: implicit Butcher matrix (lower triangular / DIRK, required)
- `b_exp`: explicit weights (default: last row of `a_exp`, i.e. FSAL)
- `b_imp`: implicit weights (default: last row of `a_imp`)
- `c_exp`: explicit abscissae (default: row sums of `a_exp`)
- `c_imp`: implicit abscissae (default: row sums of `a_imp`)

# Fields
- `a_exp`: explicit Butcher matrix ``a^{\\mathrm{exp}}``.
- `b_exp`: explicit weight vector ``b^{\\mathrm{exp}}``.
- `c_exp`: explicit abscissa vector ``c^{\\mathrm{exp}}``.
- `a_imp`: implicit Butcher matrix ``a^{\\mathrm{imp}}``.
- `b_imp`: implicit weight vector ``b^{\\mathrm{imp}}``.
- `c_imp`: implicit abscissa vector ``c^{\\mathrm{imp}}``.

[docstring: is_fsal (src/solvers/imex_tableaus.jl, line 59)]
signature: is_fsal(tableau::IMEXTableau) =

    is_fsal(tableau::IMEXTableau)
    is_fsal(alg::IMEXAlgorithm)

Return `true` iff the tableau is **FSAL** ("First Same As Last") /
strictly stiffly-accurate: `b == a[end, :]` on **both** the explicit
**and** implicit sides, in which case the final assembled step value
`u_new` equals the last stage value `U_s`.

The IMEX-ARK integrator uses this trait to skip the post-Newton
`cache!` / `constrain_state!` firing at end of stage `s` for FSAL
tableaux: since `u ≡ U_s` at end of step, the end-of-step firing
(`EndOfStepSignal`) subsumes the redundant end-of-stage-`s` call.

[docstring: IMEXAlgorithm (src/solvers/imex_tableaus.jl, line 124)]
signature: struct IMEXAlgorithm{

    IMEXAlgorithm(name, newtons_method, [constraint]; cast_tableau_to_state_eltype)
    IMEXAlgorithm(tableau, newtons_method, [constraint]; cast_tableau_to_state_eltype)

An implicit-explicit Runge-Kutta algorithm.

The preferred constructor takes an algorithm name (e.g. [`ARS343`](@ref)) which
determines the tableau and default constraint automatically. A raw
[`IMEXTableau`](@ref) can also be passed directly.

# Arguments
- `name`: an algorithm name such as `ARS343()`, `SSP333()`, etc.
- `newtons_method`: a [`NewtonsMethod`](@ref) for the implicit stages
  (`nothing` if the algorithm is purely explicit)
- `constraint`: [`Unconstrained`](@ref) (default) or [`SSP`](@ref)

# Keyword Arguments
- `cast_tableau_to_state_eltype::Bool`: when `true`, tableau coefficients are
  cast to `eltype(u0)` (e.g. truncated to Float32 for a Float32 state). When
  `false` (the default for named methods), the tableau's original eltype is
  preserved — typically Float64 for all built-in named methods. Higher-order
  methods (order ≥ 3) are sensitive to roundoff in the Butcher weights and
  will show visible drift or order loss if cast to Float32, so leave this as
  `false` for them. Set to `true` only for low-order methods where Float32
  coefficients are acceptable.

# Example
```julia
alg = IMEXAlgorithm(ARS343(), NewtonsMethod(; max_iters = 2))
```

[docstring: ARS111 (src/solvers/imex_tableaus.jl, line 192)]
signature: struct ARS111 <: IMEXARKAlgorithmName end

    ARS111

An IMEX ARK algorithm from [ARS1997](@cite), section 2, with 1 implicit stage,
1 explicit stage and 1st order accuracy. Also called *IMEX Euler* or
*forward-backward Euler*.

[docstring: ARS121 (src/solvers/imex_tableaus.jl, line 204)]
signature: struct ARS121 <: IMEXARKAlgorithmName end

    ARS121

An IMEX ARK algorithm from [ARS1997](@cite), section 2, with 1 implicit stage, 2
explicit stages, and 1st order accuracy. Also called *IMEX Euler* or
*forward-backward Euler*.

[docstring: ARS122 (src/solvers/imex_tableaus.jl, line 219)]
signature: struct ARS122 <: IMEXARKAlgorithmName end

    ARS122

An IMEX ARK algorithm from [ARS1997](@cite), section 2, with 1 implicit stage, 2
explicit stages, and 2nd order accuracy. Also called *IMEX midpoint*.

[docstring: ARS233 (src/solvers/imex_tableaus.jl, line 235)]
signature: struct ARS233 <: IMEXARKAlgorithmName end

    ARS233

An IMEX ARK algorithm from [ARS1997](@cite), section 2, with 2 implicit stages,
3 explicit stages, and 3rd order accuracy.

[docstring: ARS232 (src/solvers/imex_tableaus.jl, line 260)]
signature: struct ARS232 <: IMEXARKAlgorithmName end

    ARS232

An IMEX ARK algorithm from [ARS1997](@cite), section 2, with 2 implicit stages,
3 explicit stages, and 2nd order accuracy.

[docstring: ARS222 (src/solvers/imex_tableaus.jl, line 285)]
signature: struct ARS222 <: IMEXARKAlgorithmName end

    ARS222

An IMEX ARK algorithm from [ARS1997](@cite), section 2, with 2 implicit stages,
2 explicit stages, and 2nd order accuracy.

[docstring: ARS343 (src/solvers/imex_tableaus.jl, line 309)]
signature: struct ARS343 <: IMEXARKAlgorithmName end

    ARS343

An IMEX ARK algorithm from [ARS1997](@cite), section 2, with 3 implicit stages,
4 explicit stages, and 3rd order accuracy.

[docstring: ARS443 (src/solvers/imex_tableaus.jl, line 347)]
signature: struct ARS443 <: IMEXARKAlgorithmName end

    ARS443

An IMEX ARK algorithm from [ARS1997](@cite), section 2, with 4 implicit stages,
4 explicit stages, and 3rd order accuracy.

[docstring: IMKG232a (src/solvers/imex_tableaus.jl, line 415)]
signature: struct IMKG232a <: IMEXARKAlgorithmName end

    IMKG232a

An IMEX ARK algorithm from [SVTG2019](@cite), Table 3, with 2 implicit stages,
3 explicit stages, and 2nd order accuracy.

[docstring: IMKG232b (src/solvers/imex_tableaus.jl, line 426)]
signature: struct IMKG232b <: IMEXARKAlgorithmName end

    IMKG232b

An IMEX ARK algorithm from [SVTG2019](@cite), Table 3, with 2 implicit stages,
3 explicit stages, and 2nd order accuracy.

[docstring: IMKG242a (src/solvers/imex_tableaus.jl, line 437)]
signature: struct IMKG242a <: IMEXARKAlgorithmName end

    IMKG242a

An IMEX ARK algorithm from [SVTG2019](@cite), Table 3, with 2 implicit stages,
4 explicit stages, and 2nd order accuracy.

[docstring: IMKG242b (src/solvers/imex_tableaus.jl, line 452)]
signature: struct IMKG242b <: IMEXARKAlgorithmName end

    IMKG242b

An IMEX ARK algorithm from [SVTG2019](@cite), Table 3, with 2 implicit stages,
4 explicit stages, and 2nd order accuracy.

[docstring: IMKG243a (src/solvers/imex_tableaus.jl, line 467)]
signature: struct IMKG243a <: IMEXARKAlgorithmName end

    IMKG243a

An IMEX ARK algorithm from [SVTG2019](@cite), Table 3, with 3 implicit stages,
4 explicit stages, and 2nd order accuracy.

[docstring: IMKG252a (src/solvers/imex_tableaus.jl, line 483)]
signature: struct IMKG252a <: IMEXARKAlgorithmName end

    IMKG252a

An IMEX ARK algorithm from [SVTG2019](@cite), Table 3, with 2 implicit stages,
5 explicit stages, and 2nd order accuracy.

[docstring: IMKG252b (src/solvers/imex_tableaus.jl, line 498)]
signature: struct IMKG252b <: IMEXARKAlgorithmName end

    IMKG252b

An IMEX ARK algorithm from [SVTG2019](@cite), Table 3, with 2 implicit stages,
5 explicit stages, and 2nd order accuracy.

[docstring: IMKG253a (src/solvers/imex_tableaus.jl, line 513)]
signature: struct IMKG253a <: IMEXARKAlgorithmName end

    IMKG253a

An IMEX ARK algorithm from [SVTG2019](@cite), Table 3, with 3 implicit stages,
5 explicit stages, and 2nd order accuracy.

[docstring: IMKG253b (src/solvers/imex_tableaus.jl, line 529)]
signature: struct IMKG253b <: IMEXARKAlgorithmName end

    IMKG253b

An IMEX ARK algorithm from [SVTG2019](@cite), Table 3, with 3 implicit stages,
5 explicit stages, and 2nd order accuracy.

[docstring: IMKG254a (src/solvers/imex_tableaus.jl, line 545)]
signature: struct IMKG254a <: IMEXARKAlgorithmName end

    IMKG254a

An IMEX ARK algorithm from [SVTG2019](@cite), Table 3, with 4 implicit stages,
5 explicit stages, and 2nd order accuracy.

[docstring: IMKG254b (src/solvers/imex_tableaus.jl, line 560)]
signature: struct IMKG254b <: IMEXARKAlgorithmName end

    IMKG254b

An IMEX ARK algorithm from [SVTG2019](@cite), Table 3, with 4 implicit stages,
5 explicit stages, and 2nd order accuracy.

[docstring: IMKG254c (src/solvers/imex_tableaus.jl, line 575)]
signature: struct IMKG254c <: IMEXARKAlgorithmName end

    IMKG254c

An IMEX ARK algorithm from [SVTG2019](@cite), Table 3, with 4 implicit stages,
5 explicit stages, and 2nd order accuracy.

[docstring: IMKG342a (src/solvers/imex_tableaus.jl, line 590)]
signature: struct IMKG342a <: IMEXARKAlgorithmName end

    IMKG342a

An IMEX ARK algorithm from [SVTG2019](@cite), Table 4, with 2 implicit stages,
4 explicit stages, and 3rd order accuracy.

[docstring: IMKG343a (src/solvers/imex_tableaus.jl, line 615)]
signature: struct IMKG343a <: IMEXARKAlgorithmName end

    IMKG343a

An IMEX ARK algorithm from [SVTG2019](@cite), Table 4, with 3 implicit stages,
4 explicit stages, and 3rd order accuracy.

[docstring: SSP222 (src/solvers/imex_tableaus.jl, line 670)]
signature: struct SSP222 <: IMEXSSPRKAlgorithmName end

    SSP222

An IMEX SSPRK algorithm from [PR2005](@cite), with 2 implicit stages, 2 explicit
stages, and 2nd order accuracy. Also called *SSP2(222)* in [GGHRUW2018](@cite).

[docstring: SSP322 (src/solvers/imex_tableaus.jl, line 693)]
signature: struct SSP322 <: IMEXSSPRKAlgorithmName end

    SSP322

An IMEX SSPRK algorithm from [PR2005](@cite), with 3 implicit stages, 2 explicit
stages, and 2nd order accuracy.

[docstring: SSP332 (src/solvers/imex_tableaus.jl, line 717)]
signature: struct SSP332 <: IMEXSSPRKAlgorithmName end

    SSP332

An IMEX SSPRK algorithm from [PR2005](@cite), with 3 implicit stages, 3 explicit
stages, and 2nd order accuracy. Also called *SSP2(332)a* in [GGHRUW2018](@cite).

[docstring: @kwdef (src/solvers/imex_tableaus.jl, line 744)]
signature: Base.@kwdef struct SSP333{FT <: AbstractFloat} <: IMEXSSPRKAlgorithmName

    SSP333(; β = 1/2 + √3/6)

Family of IMEX SSPRK algorithms parametrized by the value β from
[CGGS2017](@cite), Section 3.2, with 3 implicit stages, 3 explicit stages, and
3rd order accuracy. The default value of β results in an SDIRK algorithm, which
is also called *SSP3(333)c* in [GGHRUW2018](@cite).

[docstring: SSP433 (src/solvers/imex_tableaus.jl, line 772)]
signature: struct SSP433 <: IMEXSSPRKAlgorithmName end

    SSP433

An IMEX SSPRK algorithm from [PR2005](@cite), with 4 implicit stages, 3 explicit
stages, and 3rd order accuracy. Also called *SSP3(433)* in [GGHRUW2018](@cite).

[docstring: DBM453 (src/solvers/imex_tableaus.jl, line 805)]
signature: struct DBM453 <: IMEXARKAlgorithmName end

    DBM453

An IMEX ARK algorithm from [VSRUW2019](@cite), Appendix A, with 4 implicit
stages, 5 explicit stages, and 3rd order accuracy.

[docstring: HOMMEM1 (src/solvers/imex_tableaus.jl, line 843)]
signature: struct HOMMEM1 <: IMEXARKAlgorithmName end

    HOMMEM1

An IMEX ARK algorithm from [GTBBS2020](@cite), section 4.1, with 5 implicit
stages, 6 explicit stages, and 2nd order accuracy.

[docstring: @kwdef (src/solvers/imex_tableaus.jl, line 877)]
signature: Base.@kwdef struct ARK2GKC <: IMEXARKAlgorithmName

    ARK2GKC(; paper_version = false)

An IMEX ARK algorithm from [GKC2013](@cite) with 2 implicit stages, 3 explicit
stages, and 2nd order accuracy. If `paper_version = true`, the algorithm uses
coefficients from the paper. Otherwise, it uses coefficients that make it more
stable but less accurate.

[docstring: ARK437L2SA1 (src/solvers/imex_tableaus.jl, line 904)]
signature: struct ARK437L2SA1 <: IMEXARKAlgorithmName end

    ARK437L2SA1

An IMEX ARK algorithm from [KC2019](@cite), Table 8, with 6 implicit stages, 7
explicit stages, and 4th order accuracy. Written as *ARK4(3)7L[2]SA₁* in the
paper.

[docstring: ARK548L2SA2 (src/solvers/imex_tableaus.jl, line 991)]
signature: struct ARK548L2SA2 <: IMEXARKAlgorithmName end

    ARK548L2SA2

An IMEX ARK algorithm from [KC2019](@cite), Table 8, with 7 implicit stages, 8
explicit stages, and 5th order accuracy. Written as *ARK5(4)8L[2]SA₂* in the
paper.
