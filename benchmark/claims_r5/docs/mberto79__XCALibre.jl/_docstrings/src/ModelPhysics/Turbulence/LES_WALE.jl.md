# Docstrings from src/ModelPhysics/Turbulence/LES_WALE.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: WALE (src/ModelPhysics/Turbulence/LES_WALE.jl, line 21)]
signature: struct WALE{S1,S2,C} <: AbstractLESModel

    WALE <: AbstractTurbulenceModel

Wall-Adapting Local Eddy-viscosity (WALE) LES model (Nicoud & Ducros, 1999) containing all
WALE field parameters. The eddy viscosity is computed algebraically as

    nut = (C*Δ)^2 * (Sd:Sd)^(3/2) / ((S:S)^(5/2) + (Sd:Sd)^(5/4))

where `S` is the strain rate tensor and `Sd` is the traceless symmetric part of the squared
velocity gradient tensor. The default model coefficient is `C = 0.325`.

### Fields
- `nut` -- Eddy viscosity ScalarField.
- `nutf` -- Eddy viscosity FaceScalarField.
- `coeffs` -- Model coefficients.

[docstring: initialise (src/ModelPhysics/Turbulence/LES_WALE.jl, line 76)]
signature: function initialise(

    initialise(turbulence::WALE, model::Physics{T,F,SO,M,Tu,E,D,BI}, mdotf, peqn, config
    ) where {T,F,SO,M,Tu,E,D,BI}

Initialisation of turbulent transport equations.

### Input
- `turbulence`: turbulence model.
- `model`: Physics model defined by user.
- `mdtof`: Face mass flow.
- `peqn`: Pressure equation.
- `config`: Configuration structure defined by user with solvers, schemes, runtime and hardware structures set.

### Output
Returns a structure holding the fields and data needed for this model

    WALEModel(
        turbulence,
        Δ,
        ModelState((), false),
        wall_scratch
    )

[docstring: turbulence! (src/ModelPhysics/Turbulence/LES_WALE.jl, line 113)]
signature: function turbulence!(

    turbulence!(les::WALEModel, model::Physics{T,F,SO,M,Tu,E,D,BI}, S, prev, time, config
    ) where {T,F,SO,M,Tu<:AbstractTurbulenceModel,E,D,BI}

Update the WALE eddy viscosity (algebraic model, no transport equations are solved).

### Input
- `les::WALEModel`: `WALE` LES turbulence model.
- `model`: Physics model defined by user.
- `S`: Strain rate tensor.
- `prev`: Previous field.
- `time`: current simulation time 
- `config`: Configuration structure defined by user with solvers, schemes, runtime and hardware structures set.
