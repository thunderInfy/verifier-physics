# Docstrings from src/Fields/Fields_0_types.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: ScalarField (src/Fields/Fields_0_types.jl, line 62)]
signature: struct ScalarField{VF,M} <: AbstractScalarField

[code block removed]

[docstring: VectorField (src/Fields/Fields_0_types.jl, line 119)]
signature: struct VectorField{S1<:ScalarField,S2,S3,M} <: AbstractVectorField

[code block removed]

[docstring: initialise! (src/Fields/Fields_0_types.jl, line 457)]
signature: function initialise!(field, value) # dummy function for documentation

    [code block removed]

This function will set the given `field` to the `value` provided in-place. Useful for initialising fields prior to running a simulation.

# Input arguments

- `field` specifies the field to be initialised. The field must be either a `AbractScalarField` or `AbstractVectorField`
- `value` defines the value to be set. This should be a scalar or vector (3 components) depending on the field to be modified e.g. for an `AbstractVectorField` we can specify as `value=[10,0,0]`

Note: in most cases the fields to be modified are stored within a physics model i.e. a `Physics` object. Thus, the argument `value` must fully qualify the model. For example, if we have created a `Physics` model named `mymodel` to set the velocity field, `U`, we would set the argument `field` to `mymodel.momentum.U`. See the example below.

# Example

```julia
initialise!(mymodel.momentum.U, [2.5, 0, 0])
initialise!(mymodel.momentum.p, 1.25)
```


`initialise!` also accepts a functions arguments and initialises a field by evaluating the function at each cell centre. The function should have the signature `f(x, y, z)` and it must return either a scalar or an SVector type (requirement to work on GPUs)
