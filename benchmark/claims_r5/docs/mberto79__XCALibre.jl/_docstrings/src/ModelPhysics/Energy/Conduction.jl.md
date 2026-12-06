# Docstrings from src/ModelPhysics/Energy/Conduction.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: Conduction (src/ModelPhysics/Energy/Conduction.jl, line 12)]
signature: struct Conduction{S1,F1} <: AbstractEnergyModel

    Conduction <: AbstractEnergyModel

Type that represents energy conduction model for solids.

### Fields
- `T` Temperature scalar field on cells (ScalarField).
- `Tf` Temperature scalar field on faces (FaceScalarField).
