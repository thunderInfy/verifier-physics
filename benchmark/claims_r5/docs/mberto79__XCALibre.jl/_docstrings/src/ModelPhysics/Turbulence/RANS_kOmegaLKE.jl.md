# Docstrings from src/ModelPhysics/Turbulence/RANS_kOmegaLKE.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: KOmegaLKE (src/ModelPhysics/Turbulence/RANS_kOmegaLKE.jl, line 23)]
signature: struct KOmegaLKE{S1,S2,S3,S4,F1,F2,F3,F4,C1,C2,Y} <: AbstractRANSModel

    KOmegaLKE <: AbstractTurbulenceModel

kOmega model containing all kOmega field parameters.

### Fields
- `k` -- Turbulent kinetic energy ScalarField.
- `omega` -- Specific dissipation rate ScalarField.
- `kl` -- ScalarField.
- `nut` -- Eddy viscosity ScalarField.
- `kf` -- Turbulent kinetic energy FaceScalarField.
- `omegaf` -- Specific dissipation rate FaceScalarField.
- `klf` -- FaceScalarField.
- `nutf` -- Eddy viscosity FaceScalarField.
- `coeffs` -- Model coefficients.
- `Tu` -- Freestream turbulence intensity for model.
- `y` -- Near-wall distance for model.

[docstring: initialise (src/ModelPhysics/Turbulence/RANS_kOmegaLKE.jl, line 148)]
signature: function initialise(

    initialise(turbulence::KOmegaLKE, model::Physics{T,F,SO,M,Tu,E,D,BI}, mdotf, peqn, config
    ) where {T,F,SO,M,Tu,E,D,BI}

Initialisation of turbulent transport equations.

### Input
- `turbulence` -- turbulence model.
- `model`  -- Physics model defined by user.
- `mdtof`  -- Face mass flow.
- `peqn`   -- Pressure equation.
- `config` -- Configuration structure defined by user with solvers, schemes, runtime and 
          hardware structures set.

### Output
- `KOmegaLKEModel(
        turbulence,
        k_eqn,
        ω_eqn,
        kl_eqn,
        nueffkLS,
        nueffkS,
        nueffωS,
        nuL,
        nuts,
        Ω,
        γ,
        fv,
        normU,
        Reυ,
        divU,
        S2,
        ReLambda,
        ∇k,
        ∇ω,
        state
    )`  -- Turbulence model structure.

[docstring: turbulence! (src/ModelPhysics/Turbulence/RANS_kOmegaLKE.jl, line 284)]
signature: function turbulence!(

   turbulence!(rans::KOmegaLKEModel, model::Physics{T,F,SO,M,Turb,E,D,BI}, S, prev, time, config
    ) where {T,F,SO,M,Turb<:AbstractTurbulenceModel,E,D,BI}

Run turbulence model transport equations.

### Input
- `rans::KOmegaLKEModel` -- KOmega turbulence model.
- `model`  -- Physics model defined by user.
- `S`   -- Strain rate tensor.
- `prev`  -- Previous field.
- `time`   -- 
- `config` -- Configuration structure defined by user with solvers, schemes, runtime and 
              hardware structures set.
