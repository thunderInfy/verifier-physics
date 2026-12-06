# Docstrings from src/equations.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: associated_entity (src/equations.jl, line 281)]
signature: function associated_entity(::JutulEquation)

Return the domain entity the equation is associated with

[docstring: number_of_equations_per_entity (src/equations.jl, line 292)]
signature: function number_of_equations_per_entity(model::JutulModel, eq::JutulEquation)

    n = number_of_equations_per_entity(model::JutulModel, eq::JutulEquation)

Get the number of equations per entity. For example, mass balance of two
components will have two equations per grid cell (= entity)

[docstring: number_of_entities (src/equations.jl, line 308)]
signature: function number_of_entities(model, e::JutulEquation)

Get the number of entities (e.g. the number of cells) that the equation is defined on.

[docstring: number_of_equations (src/equations.jl, line 315)]
signature: function number_of_equations(model, e::JutulEquation)

Get the total number of equations on the domain of model.

[docstring: declare_sparsity (src/equations.jl, line 331)]
signature: function declare_sparsity(model, e, eq_storage, entity, row_layout, col_layout = row_layout)

Give out I, J arrays of equal length for a given equation attached
to the given model.

[docstring: declare_pattern (src/equations.jl, line 418)]
signature: function declare_pattern(model, e, eq_s, entity, arg...)

Give out source, target arrays of equal length for a given equation attached
to the given model.

[docstring: align_to_jacobian! (src/equations.jl, line 452)]
signature: function align_to_jacobian!(eq_s, eq, jac, model; variable_offset = 0, kwarg...)

Update an equation so that it knows where to store its derivatives
in the Jacobian representation.

[docstring: update_linearized_system_equation! (src/equations.jl, line 522)]
signature: function update_linearized_system_equation!(nz::AbstractArray, r, model, equation::JutulEquation, diag_cache::CompactAutoDiffCache)

Update a linearized system based on the values and derivatives in the equation.

[docstring: update_equation! (src/equations.jl, line 554)]
signature: function update_equation!(eq_s, eq::JutulEquation, storage, model, dt)

Update equation based on currently stored properties

[docstring: apply_forces_to_equation! (src/equations.jl, line 621)]
signature: function apply_forces_to_equation!(diag_part, storage, model, eq, eq_s, force, time)

    apply_forces_to_equation!(diag_part, storage, model, eq, eq_s, force, time)

Update an equation with the effect of a force. The default behavior
for any force we do not know about is to assume that the force does
not impact this particular equation.

[docstring: convergence_criterion (src/equations.jl, line 637)]
signature: function convergence_criterion(model, storage, eq::JutulEquation, eq_s, r; dt = 1.0, update_report = missing)

    convergence_criterion(model, storage, eq, eq_s, r; dt = 1)

Get the convergence criterion values for a given equation. Can be checked against the corresponding tolerances.

# Arguments
- `model`: model that generated the current equation.
- `storage`: global simulator storage.
- `eq::JutulEquation`: equation implementation currently being checked
- `eq_s`: storage for `eq` where values are contained.
- `r`: the local residual part corresponding to this model, as a matrix with column index equaling entity index

[docstring: get_diagonal_entries (src/equations.jl, line 667)]
signature: @inline function get_diagonal_entries(eq::JutulEquation, eq_s)

    get_diagonal_entries(eq::JutulEquation, eq_s)

Get the diagonal entries of a cache, i.e. the entries where entity type and index equals that of the governing equation.

Note: Be very careful about modifications to this array, as this is a view into the internal AD buffers and it is very easy
to create inconsistent Jacobians.
