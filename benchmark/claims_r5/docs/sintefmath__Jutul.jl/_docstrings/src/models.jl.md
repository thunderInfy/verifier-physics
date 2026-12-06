# Docstrings from src/models.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: get_primary_variables (src/models.jl, line 12)]
signature: function get_primary_variables(model::SimulationModel)

    get_primary_variables(model::SimulationModel)

Get the primary variable definitions (as `OrderedDict`) for a given `model`.

Primary variables are sometimes referred to as solution variables or
primary unknowns. The set of primary variables completely determines the state
of the system together with the `parameters`.

[docstring: get_secondary_variables (src/models.jl, line 24)]
signature: function get_secondary_variables(model::SimulationModel)

    get_secondary_variables(model::SimulationModel)

Get the secondary variable definitions (as `OrderedDict`) for a given `model`.

Secondary variables are variables that can be computed from the primary variables
together with the parameters.

[docstring: get_variables (src/models.jl, line 36)]
signature: function get_variables(model::SimulationModel)

    get_variables(model::SimulationModel)

Get all variable definitions (as `OrderedDict`) for a given `model`.

This is the union of [`get_secondary_variables`](@ref) and [`get_primary_variables`](@ref).

[docstring: get_variables_and_parameters (src/models.jl, line 47)]
signature: function get_variables_and_parameters(model::SimulationModel)

    get_variables_and_parameters(model::SimulationModel)

Get all variable definitions (as `OrderedDict`) for a given `model`.

This is the union of [`get_secondary_variables`](@ref),  [`get_primary_variables`](@ref) and [`get_parameters`](@ref).

[docstring: get_parameters (src/models.jl, line 59)]
signature: function get_parameters(model::SimulationModel)

    get_parameters(model::SimulationModel)

Get the parameter definitions (as `OrderedDict`) for a given `model`.

Parameters are defined as static values in a forward simulation that combine
with the primary variables to compute secondary variables and model equations.

[docstring: get_variable (src/models.jl, line 83)]
signature: function get_variable(model::SimulationModel, name::Symbol; throw = true)

    get_variable(model::SimulationModel, name::Symbol)

Get implementation of variable or parameter with name `name` for the model.

[docstring: set_primary_variables! (src/models.jl, line 111)]
signature: function set_primary_variables!(model; kwarg...)

    set_primary_variables!(model, varname = vardef)
    set_primary_variables!(model, varname1 = vardef1, varname2 = vardef2)

Set a primary variable with name `varname` to the definition `vardef` (adding if it does not exist)

[docstring: set_secondary_variables! (src/models.jl, line 123)]
signature: function set_secondary_variables!(model; kwarg...)

    set_secondary_variables!(model, varname = vardef)
    set_secondary_variables!(model, varname1 = vardef1, varname2 = vardef2)


Set a secondary variable with name `varname` to the definition `vardef` (adding if it does not exist)

[docstring: set_parameters! (src/models.jl, line 133)]
signature: function set_parameters!(model; kwarg...)

    set_parameters!(model, parname = pardef)

Set a parameter with name `varname` to the definition `vardef` (adding if it does not exist)

[docstring: replace_variables! (src/models.jl, line 159)]
signature: function replace_variables!(model; throw = true, kwarg...)

    replace_variables!(model, throw = true, varname = vardef, varname2 = vardef2)

Replace one or more variables that already exists in the model (primary,
secondary or parameters) with a new definition.

# Arguments
- `model`: instance where variables is to be replaced
- `varname=vardef::JutulVariables`: replace variable with `varname` by `vardef`
- `throw=true`: throw an error if the named variable definition is not found in
  primary or secondary, otherwise silently return the `model`.

[docstring: get_primary_variable_ordered_entities (src/models.jl, line 190)]
signature: function get_primary_variable_ordered_entities(model::SimulationModel)

    get_primary_variable_ordered_entities(model::SimulationModel)

Get only the entities where primary variables are present, sorted by their order in the primary variables.

[docstring: number_of_partials_per_entity (src/models.jl, line 214)]
signature: function number_of_partials_per_entity(model::SimulationModel, entity::JutulEntity)

    number_of_partials_per_entity(model::SimulationModel, entity::JutulEntity)

Get the number of local partial derivatives per entity in a `model` for a given [`JutulEntity`](@ref).
This is the sum of [`degrees_of_freedom_per_entity`](@ref) for all primary variables defined on `entity`.

[docstring: setup_state (src/models.jl, line 239)]
signature: function setup_state(model::JutulModel, arg...; kwarg...)

    setup_state(model::JutulModel, name1 = value1, name2 = value2)

Set up a state for a given model with values for the primary variables defined in the model.
Normally all primary variables must be initialized in this way.

# Arguments
- `name=value`: The name of the primary variable together with the value(s) used to initialize the primary variable.
A scalar (or short vector of the right size for [`VectorVariables`](@ref)) will be repeated over the entire domain,
while a vector (or matrix for [`VectorVariables`](@ref)) with length (number of columns for [`VectorVariables`](@ref))
equal to the entity count (for example, number of cells for a cell variable) will be used directly.

Note: You likely want to overload [`setup_state!`]@ref for a custom model instead of `setup_state`

[docstring: setup_state! (src/models.jl, line 258)]
signature: function setup_state!(state, model::JutulModel, init_values::Union{AbstractJutulStorage, AbstractDict} = Dict(); T = float_type(model.context))

    setup_state!(state, model::JutulModel, init_values::AbstractDict = Dict())

Initialize primary variables and other state fields, given initial values as a Dict

[docstring: initialize_extra_state_fields! (src/models.jl, line 275)]
signature: function initialize_extra_state_fields!(state, model::JutulModel; kwarg...)

    initialize_extra_state_fields!(state, model::JutulModel)


Add model-dependent changing variables that need to be in state, but are never AD variables themselves (for example status flags).

[docstring: setup_parameters (src/models.jl, line 304)]
signature: function setup_parameters(d::DataDomain, model::JutulModel; T = Float64, perform_copy = true, kwarg...)

    setup_parameters(model::JutulModel; name = value)

Set up a parameter storage for a given model with values for the parameter defined in the model.

# Arguments
- `name=value`: The name of the parameter together with the value(s) of the parameter.
A scalar (or short vector of the right size for [`VectorVariables`](@ref)) will be repeated over the entire domain,
while a vector (or matrix for [`VectorVariables`](@ref)) with length (number of columns for [`VectorVariables`](@ref))
equal to the entity count (for example, number of cells for a cell variable) will be used directly.

[docstring: setup_state_and_parameters (src/models.jl, line 333)]
signature: function setup_state_and_parameters(data_domain::DataDomain, model::JutulModel, init::AbstractDict)

    state, prm = setup_state_and_parameters(model, init)

Simultaneously set up state and parameters from a single `init` file (typically
a `Dict` containing values that might either be initial values or parameters)

[docstring: setup_storage (src/models.jl, line 384)]
signature: function setup_storage(model::JutulModel; kwarg...)

    setup_storage(model::JutulModel; kwarg...)

Allocate storage for the model. You should overload setup_storage! if you have a custom
definition.

[docstring: initialize_storage! (src/models.jl, line 396)]
signature: function initialize_storage!(storage, model::JutulModel; initialize_state0 = true)

    initialize_storage!(storage, model::JutulModel; initialize_state0 = true)

Initialize the already allocated storage at the beginning of a simulation.
Use this to e.g. set up extra stuff in state0 needed for initializing the simulation loop.

[docstring: setup_storage! (src/models.jl, line 420)]
signature: function setup_storage!(

    setup_storage!(storage, model::JutulModel; setup_linearized_system = true,
                                                    setup_equations = true,
                                                    state0 = setup_state(model),
                                                    parameters = setup_parameters(model),
                                                    tag = nothing,
                                                    state0_ad = false,
                                                    state_ad = true,
                                                    kwarg...)

Allocate storage for a given model. The storage consists of all dynamic quantities used in
the simulation. The default implementation allocates properties, equations and linearized system.

[docstring: get_sparse_arguments (src/models.jl, line 577)]
signature: function get_sparse_arguments(storage, model)

    get_sparse_arguments(storage, model)

Get the [`SparsePattern`]@ref for the Jacobian matrix of a given simulator storage and corresponding model.

[docstring: update_state_dependents! (src/models.jl, line 716)]
signature: function update_state_dependents!(storage, model::JutulModel, dt, forces; time = NaN, update_secondary = true, kwarg...)

    update_state_dependents!(storage, model, dt, forces; time = NaN, update_secondary = true)

Perform updates of everything that depends on the state: A full linearization for the current primary variables.

This includes properties, governing equations and the linearized system itself.

[docstring: update_equations_and_apply_forces! (src/models.jl, line 733)]
signature: function update_equations_and_apply_forces!(

    update_equations_and_apply_forces!(storage, model, dt, forces;
        time = NaN, do_sync = true)

Update the model equations and apply boundary conditions and forces. Does not fill linearized system.
By default the model backend is synchronized after evaluation. Pass
`do_sync=false` when a later evaluation boundary will synchronize it.

[docstring: update_equations! (src/models.jl, line 758)]
signature: function update_equations!(storage, model, dt = nothing)

    update_equations!(storage, model, dt = nothing)

Update the governing equations using the current set of primary variables, parameters and secondary variables. Does not fill linearized system.

[docstring: update_linearized_system! (src/models.jl, line 775)]
signature: function update_linearized_system!(storage, model::JutulModel, executor = default_executor(); lsys = storage.LinearizedSystem, kwarg...)

    update_linearized_system!(storage, model::JutulModel; <keyword arguments>)

Update the linearized system with the current set of equations.

[docstring: local_residual_view (src/models.jl, line 808)]
signature: function local_residual_view(r_buf, model, eq, equation_offset)

    local_residual_view(r_buf, model, eq, equation_offset)

Get a matrix view of the residual so that, independent of ordering,
the column index corresponds to the entity index for the given equation `eq`
starting at `equation_offset` in the global residual buffer `r_buf`.

[docstring: set_default_tolerances (src/models.jl, line 824)]
signature: function set_default_tolerances(model; kwarg...)

    set_default_tolerances(model)

Set default tolerances for the nonlinear convergence check of the governing equations.

[docstring: convergence_tolerance (src/models.jl, line 888)]
signature: function convergence_tolerance(tol_cfg, equation, criterion, tol)

    convergence_tolerance(tol_cfg, equation, criterion, tol)

Tolerance for a convergence criterion of an equation: the number given for the equation in
`tol_cfg`, else the value given there for the criterion, else `tol`, or `tol_cfg[:default]`
if `tol` is `nothing`.

[docstring: apply_forces! (src/models.jl, line 909)]
signature: function apply_forces!(storage, model, dt, forces; time = NaN)

Apply a set of forces to all equations. Equations that don't support a given force
will just ignore them, thanks to the power of multiple dispatch.

[docstring: setup_forces (src/models.jl, line 936)]
signature: function setup_forces(model::JutulModel)

    setup_forces(model::JutulModel; force_name = force_value)

Set up forces for a given model. Keyword arguments varies depending on what the
model supports.

[docstring: update_before_step! (src/models.jl, line 990)]
signature: function update_before_step!(storage, model, dt, forces; kwarg...)

    update_before_step!(storage, model, dt, forces; time = NaN, recorder, update_explicit = true)

Prepare the storage for a step: Call `update_parameter_before_step!` once with
potential dispatches for parameteres, domain, system and formulation.

[docstring: update_parameter_before_step! (src/models.jl, line 1041)]
signature: function update_parameter_before_step!(prm_val, prm, storage, model, dt, forces)

    update_parameter_before_step!(prm_val, prm, storage, model, dt, forces)

Update parameters before time-step. Used for hysteretic parameters.
