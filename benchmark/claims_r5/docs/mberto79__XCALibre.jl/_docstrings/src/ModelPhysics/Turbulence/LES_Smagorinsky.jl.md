# Docstrings from src/ModelPhysics/Turbulence/LES_Smagorinsky.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: Smagorinsky (src/ModelPhysics/Turbulence/LES_Smagorinsky.jl, line 15)]
signature: struct Smagorinsky{S1,S2,C} <: AbstractLESModel

    Smagorinsky <: AbstractTurbulenceModel

Smagorinsky LES model containing all Smagorinksy field parameters.

### Fields
- `nut` -- Eddy viscosity ScalarField.
- `nutf` -- Eddy viscosity FaceScalarField.
- `coeffs` -- Model coefficients.

[docstring: initialise (src/ModelPhysics/Turbulence/LES_Smagorinsky.jl, line 69)]
signature: function initialise(

    initialise(turbulence::Smagorinsky, model::Physics{T,F,SO,M,Tu,E,D,BI}, mdotf, peqn, config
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

    SmagorinskyModel(
        turbulence, 
        Δ, 
        ModelState((), false)
    )

[docstring: turbulence! (src/ModelPhysics/Turbulence/LES_Smagorinsky.jl, line 107)]
signature: function turbulence!(

    turbulence!(les::SmagorinskyModel, model::Physics{T,F,SO,M,Tu,E,D,BI}, S, S2, prev, time, config
    ) where {T,F,SO,M,Tu<:AbstractTurbulenceModel,E,D,BI}

Run turbulence model transport equations.

### Input
- `les::SmagorinskyModel`: `Smagorinsky` LES turbulence model.
- `model`: Physics model defined by user.
- `S`: Strain rate tensor.
- `S2`: Square of the strain rate magnitude.
- `prev`: Previous field.
- `time`: current simulation time 
- `config`: Configuration structure defined by user with solvers, schemes, runtime and hardware structures set.
