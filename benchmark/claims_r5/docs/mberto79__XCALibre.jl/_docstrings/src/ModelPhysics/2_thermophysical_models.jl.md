# Docstrings from src/ModelPhysics/2_thermophysical_models.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: @kwdef (src/ModelPhysics/2_thermophysical_models.jl, line 27)]
signature: Base.@kwdef struct ConstEos{T<:AbstractFloat} <: AbstractEosModel

    ConstEos <: AbstractEosModel

Constant density equation of state model.

### Fields
- 'rho' -- Constant density value.

[docstring: @kwdef (src/ModelPhysics/2_thermophysical_models.jl, line 44)]
signature: Base.@kwdef struct ConstMu{T<:AbstractFloat} <: AbstractViscosityModel

    ConstMu <: AbstractViscosityModel

Constant dynamic viscosity model.

### Fields
- 'mu' -- Dynamic viscosity value [Pa⋅s].
