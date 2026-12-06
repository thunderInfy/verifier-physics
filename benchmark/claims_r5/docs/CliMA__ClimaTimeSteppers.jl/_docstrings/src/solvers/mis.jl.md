# Docstrings from src/solvers/mis.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: MultirateInfinitesimalStep (src/solvers/mis.jl, line 17)]
signature: abstract type MultirateInfinitesimalStep <: TimeSteppingAlgorithm end

    MultirateInfinitesimalStep

Multirate Infinitesimal Step (MIS) methods of [WKG2009](@cite) and [KW2014](@cite).

The available implementations are:

 - [`MIS2`](@ref)
 - [`MIS3C`](@ref)
 - [`MIS4`](@ref)
 - [`MIS4a`](@ref)
 - [`TVDMISA`](@ref)
 - [`TVDMISB`](@ref)

[docstring: MultirateInfinitesimalStepTableau (src/solvers/mis.jl, line 36)]
signature: struct MultirateInfinitesimalStepTableau{T2 <: T2Type, T1 <: T1Type}

    MultirateInfinitesimalStepTableau{T2, T1}

Tableau for MIS methods, storing the coefficients from
[WKG2009](@cite) and [KW2014](@cite).

# Fields
- `α`: coupling matrix (MIS state combination coefficients).
- `β`: slow forcing contribution matrix.
- `γ`: coupling matrix for increments.
- `d`: derived row sums of `β` (KW2014 eq. 2).
- `c`: effective abscissae (substep fraction of `dt`).
- `c̃`: auxiliary abscissae `α * c`.

[docstring: MultirateInfinitesimalStepCache (src/solvers/mis.jl, line 72)]
signature: struct MultirateInfinitesimalStepCache{T, TT <: MultirateInfinitesimalStepTableau}

    MultirateInfinitesimalStepCache{T, TT}

Pre-allocated workspace for a [`MultirateInfinitesimalStep`](@ref) method.

# Fields
- `ΔU`: difference between stage and initial value ``U^{(i)} - u``.
- `F`: evaluated slow tendency at each stage ``f_{\\mathrm{slow}}(U^{(i)})``.
- `tableau`: the [`MultirateInfinitesimalStepTableau`](@ref).

[docstring: MIS2 (src/solvers/mis.jl, line 168)]
signature: struct MIS2 <: MultirateInfinitesimalStep end

    MIS2()

The MIS2 Multirate Infinitesimal Step (MIS) method of [KW2014](@cite).

[docstring: MIS3C (src/solvers/mis.jl, line 193)]
signature: struct MIS3C <: MultirateInfinitesimalStep end

    MIS3C()

The MIS3C Multirate Infinitesimal Step (MIS) method of [KW2014](@cite).

[docstring: MIS4 (src/solvers/mis.jl, line 218)]
signature: struct MIS4 <: MultirateInfinitesimalStep end

    MIS4()

The MIS4 Multirate Infinitesimal Step (MIS) method of [KW2014](@cite).

[docstring: MIS4a (src/solvers/mis.jl, line 246)]
signature: struct MIS4a <: MultirateInfinitesimalStep end

    MIS4a()

The MIS4a Multirate Infinitesimal Step (MIS) method of [KW2014](@cite).

[docstring: TVDMISA (src/solvers/mis.jl, line 277)]
signature: struct TVDMISA <: MultirateInfinitesimalStep end

    TVDMISA()

The TVDMISA Total Variation Diminishing (TVD) Multirate Infinitesimal Step (MIS)
method of [KW2014](@cite).

[docstring: TVDMISB (src/solvers/mis.jl, line 303)]
signature: struct TVDMISB <: MultirateInfinitesimalStep end

    TVDMISB()

The TVDMISB Total Variation Diminishing (TVD) Multirate Infinitesimal Step (MIS)
method of [KW2014](@cite).
