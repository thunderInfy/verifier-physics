# Docstrings from src/ModelPhysics/Turbulence/turbulence_types.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: RANS (src/ModelPhysics/Turbulence/turbulence_types.jl, line 24)]
signature: struct RANS{T,ARG} <:AbstractModelContainer

    RANS <: AbstractRANSModel

Abstract RANS model type for consturcting RANS models.

### Fields
- 'args' -- Model arguments.

[docstring: LES (src/ModelPhysics/Turbulence/turbulence_types.jl, line 36)]
signature: struct LES{T,ARG} <:AbstractModelContainer

    LES <: AbstractLESModel

Abstract LES model type for constructing LES models.

### Fields
- 'args' -- Model arguments.

[docstring: eddy_viscosity! (src/ModelPhysics/Turbulence/turbulence_types.jl, line 48)]
signature: eddy_viscosity!(m, model, S, time, config)

    eddy_viscosity!(turbulenceModel, model, S, time, config)

Sets ν_t (cell and face) from the current fields without advancing any transport equation.
