# Docstrings from src/Discretise/boundary_conditions/fixedTemperature.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: FixedTemperature (src/Discretise/boundary_conditions/fixedTemperature.jl, line 19)]
signature: struct FixedTemperature{I,V,R<:UnitRange} <: AbstractDirichlet

    FixedTemperature(name::Symbol, model::Enthalpy; T::Number)

Fixed temperature boundary condition model, which allows the user to specify wall
temperature that can be translated to the energy specific model, such as sensible enthalpy.

# Inputs
- `name`: Name of the boundary given as a symbol (e.g. :inlet). Internally it gets replaced with the boundary index ID
- `T`: keyword argument use to define the boundary temperature 
- `model`: defines the underlying `Energy` model to be used (currently only `Enthalpy` is available)

# Example
    FixedTemperature(:inlet, T=300.0, Enthalpy(cp=cp, Tref=288.15))

[docstring: IEnergy (src/Discretise/boundary_conditions/fixedTemperature.jl, line 51)]
signature: @kwdef struct IEnergy{C,F}

    IEnergy{C,F}

BC converter for internal energy formulation: `e = cv*(T - Tref)` where `cv` is
the specific heat at constant volume.

# Fields
- `cv`: Specific heat at constant volume.
- `Tref`: Reference temperature.

# Example
    FixedTemperature(:inlet, T=300.0, IEnergy(cv=718.0, Tref=288.15))
