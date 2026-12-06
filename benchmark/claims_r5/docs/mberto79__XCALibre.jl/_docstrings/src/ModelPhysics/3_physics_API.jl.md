# Docstrings from src/ModelPhysics/3_physics_API.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: change (src/ModelPhysics/3_physics_API.jl, line 23)]
signature: function change(model::Physics, property, value)

    change(model::Physics, property, value) => updatedModel::Physics

A convenience function to change properties of an exisitng `Physics` model.

# Input arguments
- `model::Physics` a `Physics` model to modify
- `property` is a symbol specifying the property to change 
- `value` is the new setting for the specified `property`

# Output

This function return a new `Physics` object

# Example

To change a model to run a transient simulation e.g. after converging in steady state

    modelTransient = change(model, :time, Transient())
