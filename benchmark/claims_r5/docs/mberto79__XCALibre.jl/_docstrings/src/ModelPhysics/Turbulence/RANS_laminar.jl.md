# Docstrings from src/ModelPhysics/Turbulence/RANS_laminar.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: Laminar (src/ModelPhysics/Turbulence/RANS_laminar.jl, line 9)]
signature: struct Laminar{SF} <: AbstractDummyTurbulenceModel

    Laminar <: AbstractTurbulenceModel

Laminar model definition for physics API.

[docstring: initialise (src/ModelPhysics/Turbulence/RANS_laminar.jl, line 64)]
signature: function initialise(

    [code block removed]
end

Initialisation of turbulent transport equations.

### Input
- `turbulence` -- turbulence model.
- `model`  -- Physics model defined by user.
- `mdtof`  -- Face mass flow.
- `peqn`   -- Pressure equation.
- `config` -- Configuration structure defined by user with solvers, schemes, runtime and 
          hardware structures set.

### Output
- `LaminarModel()`  -- Turbulence model structure.

[docstring: turbulence! (src/ModelPhysics/Turbulence/RANS_laminar.jl, line 88)]
signature: function turbulence!(rans::LaminarModel, model::Physics{T,F,SO,M,Tu,E,D,BI}, S, prev, time,config

    turbulence!(rans::LaminarModel, model::Physics{T,F,SO,M,Tu,E,D,BI}, S, prev, time, config
    ) where {T,F,SO,M,Tu<:Laminar,E,D,BI}

Run turbulence model transport equations.

### Input
- `rans::LaminarModel` -- Laminar turbulence model.
- `model`  -- Physics model defined by user.
- `S`   -- Strain rate tensor.
- `prev`  -- Previous field.
- `time`   -- 
- `config` -- Configuration structure defined by user with solvers, schemes, runtime and 
              hardware structures set.
