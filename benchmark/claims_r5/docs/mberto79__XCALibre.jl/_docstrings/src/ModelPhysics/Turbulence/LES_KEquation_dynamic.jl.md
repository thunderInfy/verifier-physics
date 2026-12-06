# Docstrings from src/ModelPhysics/Turbulence/LES_KEquation_dynamic.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: DynKEquation (src/ModelPhysics/Turbulence/LES_KEquation_dynamic.jl, line 15)]
signature: struct DynKEquation{S1,S2,S3,S4,S5,V1,C} <: AbstractLESModel

    DynKEquation <: AbstractTurbulenceModel

DynKEquation LES model containing all Smagorinksy field parameters.

### Fields
- `nut` -- Eddy viscosity ScalarField.
- `nutf` -- Eddy viscosity FaceScalarField.
- `coeffs` -- Model coefficients.

[docstring: initialise (src/ModelPhysics/Turbulence/LES_KEquation_dynamic.jl, line 78)]
signature: function initialise(

    initialise(turbulence::DynKEquation, model::Physics{T,F,SO,M,Tu,E,D,BI}, mdotf, peqn, config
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
- `KEquationModel(
        turbulence, 
        Δ, 
        magS, 
        ModelState((), false)
    )`  -- Turbulence model structure.

[docstring: turbulence! (src/ModelPhysics/Turbulence/LES_KEquation_dynamic.jl, line 144)]
signature: function turbulence!(

    turbulence!(les::KEquationModel, model::Physics{T,F,SO,M,Tu,E,D,BI}, S, S2, prev, time, config
    ) where {T,F,SO,M,Tu<:AbstractTurbulenceModel,E,D,BI}

Run turbulence model transport equations.

### Input
- `les::KEquationModel` -- DynKEquation LES turbulence model.
- `model`  -- Physics model defined by user.
- `S`   -- Strain rate tensor.
- `S2`  -- Square of the strain rate magnitude.
- `prev`  -- Previous field.
- `time`   -- 
- `config` -- Configuration structure defined by user with solvers, schemes, runtime and 
              hardware structures set.
