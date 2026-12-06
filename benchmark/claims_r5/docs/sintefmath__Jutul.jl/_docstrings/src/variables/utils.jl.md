# Docstrings from src/variables/utils.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: number_of_entities (src/variables/utils.jl, line 7)]
signature: number_of_entities(model, pv::JutulVariables)

Number of entities (e.g. Cells, Faces) a variable is defined on.
By default, each primary variable exists on all cells of a discretized domain

[docstring: associated_entity (src/variables/utils.jl, line 12)]
signature: associated_entity(::JutulVariables)

The entity a variable is associated with, and can hold partial derivatives with respect to.

[docstring: number_of_degrees_of_freedom (src/variables/utils.jl, line 17)]
signature: function number_of_degrees_of_freedom(model::JutulModel)

Total number of degrees of freedom for a model, over all primary variables and all entities.

[docstring: number_of_values (src/variables/utils.jl, line 37)]
signature: function number_of_values(model, type = :primary)

Total number of values for a model, for a given type of variables over all entities

[docstring: degrees_of_freedom_per_entity (src/variables/utils.jl, line 76)]
signature: degrees_of_freedom_per_entity(model, ::ScalarVariable)

Number of independent primary variables / degrees of freedom per computational entity.

[docstring: values_per_entity (src/variables/utils.jl, line 83)]
signature: values_per_entity(model, u::JutulVariables)

Number of values held by a primary variable. Normally this is equal to the number of degrees of freedom,
but some special primary variables are most conveniently defined by having N values and N-1 independent variables.

[docstring: absolute_increment_limit (src/variables/utils.jl, line 89)]
signature: absolute_increment_limit(::JutulVariables)

Absolute allowable change for variable during a nonlinear update.

[docstring: relative_increment_limit (src/variables/utils.jl, line 96)]
signature: relative_increment_limit(::JutulVariables)

Relative allowable change for variable during a nonlinear update.
A variable with value |x| and relative limit 0.2 cannot change more
than |x|*0.2.

[docstring: maximum_value (src/variables/utils.jl, line 101)]
signature: maximum_value(::JutulVariables)

Upper (inclusive) limit for variable.

[docstring: minimum_value (src/variables/utils.jl, line 106)]
signature: minimum_value(::JutulVariables)

Lower (inclusive) limit for variable.

[docstring: variable_scale (src/variables/utils.jl, line 206)]
signature: variable_scale(::JutulVariables)

Define a "typical" numerical value for a variable to scale the linear system entries.

[docstring: initialize_variable_value (src/variables/utils.jl, line 358)]
signature: function initialize_variable_value(model, pvar::VectorVariables, val::AbstractVector; kwarg...)

Initializer for the value of non-scalar primary variables
