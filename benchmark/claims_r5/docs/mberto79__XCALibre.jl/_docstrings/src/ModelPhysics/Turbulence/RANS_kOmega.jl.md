# Docstrings from src/ModelPhysics/Turbulence/RANS_kOmega.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: KOmega (src/ModelPhysics/Turbulence/RANS_kOmega.jl, line 20)]
signature: struct KOmega{S1,S2,S3,F3,C} <: AbstractRANSModel

    KOmega <: AbstractTurbulenceModel

kOmega model containing all kOmega field parameters.

### Fields
- `k` -- Turbulent kinetic energy ScalarField.
- `omega` -- Specific dissipation rate ScalarField.
- `nut` -- Eddy viscosity ScalarField.
- `nutf` -- Eddy viscosity FaceScalarField.
- `coeffs` -- Model coefficients.

[docstring: initialise (src/ModelPhysics/Turbulence/RANS_kOmega.jl, line 89)]
signature: function initialise(

    initialise(turbulence::KOmega, model::Physics{T,F,SO,M,Tu,E,D,BI}, mdotf, peqn, config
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
- `KOmegaModel(
        turbulence,
        k_eqn, 
        ω_eqn,
        state
        )`  -- Turbulence model structure.

[docstring: turbulence! (src/ModelPhysics/Turbulence/RANS_kOmega.jl, line 167)]
signature: function turbulence!(

    turbulence!(rans::KOmegaModel, model::Physics{T,F,SO,M,Tu,E,D,BI}, S, prev, time, config
    ) where {T,F,SO,M,Tu<:AbstractTurbulenceModel,E,D,BI}

Run turbulence model transport equations.

### Input
- `rans::KOmegaModel` -- KOmega turbulence model.
- `model`  -- Physics model defined by user.
- `S`   -- Strain rate tensor.
- `prev`  -- Previous field.
- `time`   -- 
- `config` -- Configuration structure defined by user with solvers, schemes, runtime and 
              hardware structures set.
