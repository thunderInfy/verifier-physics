# Docstrings from src/core_types/core_types.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: JutulSystem (src/core_types/core_types.jl, line 20)]
signature: abstract type JutulSystem end

Abstract type for the physical system to be solved.

[docstring: JutulDiscretization (src/core_types/core_types.jl, line 25)]
signature: abstract type JutulDiscretization end

Abstract type for a Jutul discretization

[docstring: JutulDiscretization (src/core_types/core_types.jl, line 33)]
signature: function (D::JutulDiscretization)(i, entity = Cells())

    d = disc(i, Cells())

Ask discretization for entry `i` when discretizing some equation on the 
chosen entity (e.g. [`Cells`](@ref))

[docstring: JutulVariables (src/core_types/core_types.jl, line 58)]
signature: abstract type JutulVariables end

Abstract type for all variables in Jutul.

A variable is associated with a [`JutulEntity`](@ref) through the
[`associated_entity`](@ref) function. A variable is local to that entity, and
cannot depend on other entities. Variables are used by models to define:
- primary variables: Sometimes referred to as degrees of freedom, primary
  unknowns or solution variables
- parameters: Static quantities that impact the solution
- secondary variables: Can be computed from a combination of other primary and
  secondary variables and parameters.

[docstring: ScalarVariable (src/core_types/core_types.jl, line 64)]
signature: abstract type ScalarVariable <: JutulVariables end

Abstract type for scalar variables (one entry per entity, e.g. pressure or
temperature in each cell of a model)

[docstring: VectorVariables (src/core_types/core_types.jl, line 69)]
signature: abstract type VectorVariables <: JutulVariables end

Abstract type for vector variables (more than one entry per entity, for example
saturations or displacements)

[docstring: FractionVariables (src/core_types/core_types.jl, line 77)]
signature: abstract type FractionVariables <: VectorVariables end

Abstract type for fraction variables (vector variables that sum up to unity over
each entity).

By default, these are limited to the [0, 1] range through
[`maximum_value`](@ref) and [`minimum_value`](@ref) default implementations.

[docstring: JutulForce (src/core_types/core_types.jl, line 82)]
signature: abstract type JutulForce end

Abstract type for driving forces

[docstring: JutulContext (src/core_types/core_types.jl, line 87)]
signature: abstract type JutulContext end

Abstract type for the context Jutul should execute in (matrix formats, memory allocation, etc.)

[docstring: JutulMatrixLayout (src/core_types/core_types.jl, line 102)]
signature: abstract type JutulMatrixLayout end

Abstract type for matrix layouts. A layout determines how primary variables and
equations are ordered in a sparse matrix representation. Note that this is
different from the matrix format itself as it concerns the ordering itself: For
example, if all equations for a single cell come in sequence, or if a single
equation is given for all entities before the next equation is written.

Different layouts does not change the solution of the system, but different
linear solvers support different layouts.

[docstring: EquationMajorLayout (src/core_types/core_types.jl, line 110)]
signature: struct EquationMajorLayout <: JutulMatrixLayout

Equations are stored sequentially in rows, derivatives of same type in columns:

For a test system with primary variables P, S and equations E1, E2 and two cells
this will give the following ordering on the diagonal:
(∂E1/∂p)₁, (∂E1/∂p)₂, (∂E2/∂S)₁, (∂E2/∂S)₂

[docstring: EntityMajorLayout (src/core_types/core_types.jl, line 124)]
signature: struct EntityMajorLayout <: JutulMatrixLayout

Equations are grouped by entity, listing all equations and derivatives for
entity 1 before proceeding to entity 2 etc.

For a test system with primary variables P, S and equations E1, E2 and two cells
this will give the following ordering on the diagonal:
(∂E1/∂p)₁, (∂E2/∂S)₁, (∂E1/∂p)₂, (∂E2/∂S)₂

[docstring: BlockMajorLayout (src/core_types/core_types.jl, line 141)]
signature: struct BlockMajorLayout <: JutulMatrixLayout

Same as [`EntityMajorLayout`](@ref), but the system is a sparse matrix where
each entry is a small dense matrix.

For a test system with primary variables P, S and equations E1, E2 and two cells
this will give a diagonal of length 2:
[(∂E1/∂p)₁ (∂E1/∂S)₁ ; (∂E2/∂p)₁ (∂E2/∂S)₁]
[(∂E1/∂p)₂ (∂E1/∂S)₂ ; (∂E2/∂p)₂ (∂E2/∂S)₂]

[docstring: JutulEquation (src/core_types/core_types.jl, line 233)]
signature: abstract type JutulEquation end

Abstract type for all residual equations

[docstring: SimulationModel (src/core_types/core_types.jl, line 276)]
signature: function SimulationModel(

    SimulationModel(domain, system; <kwarg>)

Instantiate a model for a given `system` discretized on the `domain`.

[docstring: physical_representation (src/core_types/core_types.jl, line 425)]
signature: physical_representation(m::SimulationModel)

    physical_representation(m::SimulationModel)

Get the underlying physical representation for the model (domain or mesh)

[docstring: JutulMesh (src/core_types/core_types.jl, line 566)]
signature: abstract type JutulMesh <: JutulDomain end

A mesh is a type of domain that has been discretized. Abstract subtype.

[docstring: JutulEntity (src/core_types/core_types.jl, line 572)]
signature: abstract type JutulEntity end

Super-type for all entities where [`JutulVariables`](@ref) can be defined.

[docstring: Cells (src/core_types/core_types.jl, line 577)]
signature: struct Cells <: JutulEntity end

Entity for Cells (closed volumes with averaged properties for a finite-volume solver)

[docstring: Faces (src/core_types/core_types.jl, line 582)]
signature: struct Faces <: JutulEntity end

Entity for Faces (intersection between pairs of [`Cells`](@ref))

[docstring: BoundaryFaces (src/core_types/core_types.jl, line 587)]
signature: struct BoundaryFaces <: JutulEntity end

Entity for faces on the boundary (faces that are only connected to a single [`Cells`](@ref))

[docstring: HalfFaces (src/core_types/core_types.jl, line 592)]
signature: struct HalfFaces <: JutulEntity end

Entity for half-faces (face associated with a single [`Cells`](@ref))

[docstring: Nodes (src/core_types/core_types.jl, line 597)]
signature: struct Nodes <: JutulEntity end

Entity for Nodes (intersection between multiple [`Faces`](@ref))

[docstring: NoEntity (src/core_types/core_types.jl, line 602)]
signature: struct NoEntity <: JutulEntity end

An entity for something that isn't associated with an entity

[docstring: SimulationModel (src/core_types/core_types.jl, line 616)]
signature: function SimulationModel(g::JutulMesh, system; discretization = nothing, kwarg...)

    SimulationModel(g::JutulMesh, system; discretization = nothing, kwarg...)

Type that defines a simulation model - everything needed to solve the discrete
equations.

The minimal setup requires a [`JutulMesh`](@ref) that defines topology
together with a [`JutulSystem`](@ref) that imposes physical laws.

[docstring: JutulStorage (src/core_types/core_types.jl, line 628)]
signature: struct JutulStorage <: AbstractJutulStorage

Mutable, unspecialized storage backed by `JUTUL_OUTPUT_TYPE`.

[docstring: ImmutableJutulStorage (src/core_types/core_types.jl, line 634)]
signature: struct ImmutableJutulStorage{K <: NamedTuple} <: AbstractJutulStorage

Immutable storage whose named fields and value types are fully specialized.

[docstring: maybe_convert_evaluation_state (src/core_types/core_types.jl, line 644)]
signature: maybe_convert_evaluation_state(

    maybe_convert_evaluation_state(state::ImmutableJutulStorage, context)

Backend hook for constructing a pre-converted, isbits state mirror used as a
kernel argument. Return `nothing` when the ordinary state can be used directly.

[docstring: evaluation_state (src/core_types/core_types.jl, line 656)]
signature: @inline function evaluation_state(storage)

    state = evaluation_state(storage)

Get the evaluation state (at the end of the current timestep) from the simulator
storage.

[docstring: evaluation_state0 (src/core_types/core_types.jl, line 665)]
signature: @inline function evaluation_state0(storage)

    state = evaluation_state0(storage)

Get the evaluation state at the previous timestep from the simulator storage.

[docstring: JutulAutoDiffCache (src/core_types/core_types.jl, line 833)]
signature: abstract type JutulAutoDiffCache end

An AutoDiffCache is a type that holds both a set of AD values and a map into some
global Jacobian.

[docstring: BlockJacobianPositions (src/core_types/core_types.jl, line 836)]
signature: struct BlockJacobianPositions{I, ne, np, adjoint, P} <: AbstractMatrix{I}

Logical alignment matrix storing only the first scalar position of each block.

[docstring: CompactAutoDiffCache (src/core_types/core_types.jl, line 851)]
signature: struct CompactAutoDiffCache{I, ∂x, E, P, ET} <: JutulAutoDiffCache where {I <: Integer, ∂x <: Real}

Cache that holds an AD vector/matrix together with their positions.

[docstring: FlowDiscretization (src/core_types/core_types.jl, line 971)]
signature: abstract type FlowDiscretization <: JutulDiscretization end

Discretization of kgradp + upwind

[docstring: AbstractTerminationCriterion (src/core_types/core_types.jl, line 1028)]
signature: abstract type AbstractTerminationCriterion end

Abstract type for termination criteria for steady-state time-stepping simulations.

Subtypes should implement the method

    timestepping_is_done(C::AbstractTerminationCriterion, simulator, states, substates, reports, solve_recorder)

that returns a Bool indicating whether the time-stepping should terminate.

[docstring: timestepping_is_done (src/core_types/core_types.jl, line 1048)]
signature: function timestepping_is_done(C::AbstractTerminationCriterion, simulator, states, substates, reports, solve_recorder)

    timestepping_is_done(C::AbstractTerminationCriterion, simulator, states, substates, reports, solve_recorder)

Check whether time-stepping should terminate according to the criterion `C`.
Subtypes of [`AbstractTerminationCriterion`](@ref) should implement this method.

The arguements are:
- `simulator`: The simulator executing the time-stepping. The simulator holds
  the current state after a converged time step (can be accessed in the standard
  output format by `get_output_state(simulator)`)
- `states`: The current states of the simulation (up to the current report step)
- `substates`: The current substates of the simulation for the current report
  step. May be missing if `output_substates` is false.
- `reports`: The reports so far in the simulation.
- `solve_recorder`: The solve recorder holding information about the current
  time, etc. You can get the current time with `get_current_time(solve_recorder,
  :global)`.

[docstring: JutulCase (src/core_types/core_types.jl, line 1069)]
signature: function JutulCase(

    JutulCase(model, dt = [1.0], forces = setup_forces(model); state0 = nothing, parameters = nothing, kwarg...)

Set up a structure that holds the complete specification of a simulation case.

[docstring: DeviceExecutionMode (src/core_types/core_types.jl, line 1215)]
signature: @enum DeviceExecutionMode::UInt8 begin

    DeviceExecutionMode

Execution policy for a submodel in a backend-resident
[`MultiModel`](@ref).

- `SolveFullyOnDevice`: variables, equations, assembly and the linear
  system reside on the device.
- `AssembleOnDevice`: variables and equations are evaluated on the
  host, then synchronized to preallocated device storage for linear-system
  assembly. Cross terms with another `AssembleOnDevice` model are evaluated
  on the host and copied to the device. Cross terms with a
  `SolveFullyOnDevice` model are evaluated on the device after synchronizing
  the host model's state.
- `NothingOnDevice`: variables, equations, assembly and the linear
  system remain on the host.

[docstring: MultiModel (src/core_types/core_types.jl, line 1232)]
signature: struct MultiModel{label, T, CT, G, C, GL, GE} <: AbstractMultiModel{label}

    MultiModel(models)
    MultiModel(models, :SomeLabel)

A model variant made up of named, fully realized [`SimulationModel`](@ref)
instances. `models` should be a `NamedTuple` or `Dict{Symbol, JutulModel}`. The
`group_execution` keyword sets one `DeviceExecutionMode` per submodel, in the
same order as `models` and `groups`. Within each linear-system group, all
submodels must either use `NothingOnDevice`, or use any combination of
`AssembleOnDevice` and `SolveFullyOnDevice`.

[docstring: IndirectionMap (src/core_types/core_types.jl, line 1408)]
signature: struct IndirectionMap{V, Values <: AbstractVector{V}, Pos <: AbstractVector{Int}}

IndirectionMap(vals::Vector{V}, pos::Vector{Int}) where V

Create a indirection map that encodes a variable length dense vector.

`pos` is assumed to be a Vector{Int} of length n+1 where n is the number of
dense vectors that is encoded. The `vals` array holds the entries for vector i
in the range `pos[i]:(pos[i+1]-1)` for fast lookup. Indexing into the
indirection map with index `k` will give a view into the values for vector `k`.

[docstring: IndirectionMap (src/core_types/core_types.jl, line 1436)]
signature: function IndirectionMap(vec_of_vec::Vector{Vector{T}}) where {T}

    imap = IndirectionMap(vec_of_vec::Vector{V}) where V

Create indirection map for a variable length dense vector that is represented as
a Vector of Vectors.

[docstring: get_mesh_entity_tag (src/core_types/core_types.jl, line 1613)]
signature: function get_mesh_entity_tag(m::JutulMesh, arg...; kwarg...)

    get_mesh_entity_tag(met::JutulMesh, entity::JutulEntity, tag_group::Symbol, tag_value = missing; throw = true)

Get the indices tagged for `entity` in group `tag_group`, optionally for the
specific `tag_value`. If `ismissing(tag_value)`, the Dict containing the tag
group will be returned.

[docstring: AbstractJutulObjective (src/core_types/core_types.jl, line 1774)]
signature: abstract type AbstractJutulObjective end

Abstract type for Jutul objectives.

[docstring: AbstractSumObjective (src/core_types/core_types.jl, line 1788)]
signature: abstract type AbstractSumObjective <: AbstractJutulObjective end

Abstract type for objective as a sum of function values on the form:

    F(model, state, dt, step_info, forces)

evaluated for each step. This means that the objective is a sum of all of these
values. If you want to only depend on a single step, you can look up the the
`step_info[:step]` information to verify that you are operating on the correct step.

[docstring: AbstractGlobalObjective (src/core_types/core_types.jl, line 1801)]
signature: abstract type AbstractGlobalObjective <: AbstractJutulObjective end

Abstract type for objective as a global objective function on the form:

    F(model, state0, states, step_infos, forces, input_data)

Note that if substeps are enabled by setting `output_substates=true` in the
simulator setup, the length of forces and states will be dynamic and of equal
length to `step_infos`. If you want to recover the state at a specific step, you
can reason about `:step` field of the corresponding entry in the `step_infos`
array.

[docstring: WrappedSumObjective (src/core_types/core_types.jl, line 1811)]
signature: struct WrappedSumObjective{T} <: AbstractSumObjective

    WrappedSumObjective(objective)

An objective that is a sum of function values, evaluated for each step, defined
by a function. This type automatically wraps functions/callable structs that are
passed to the optimization interface if they have the sum signature (five
arguments).

[docstring: WrappedGlobalObjective (src/core_types/core_types.jl, line 1827)]
signature: struct WrappedGlobalObjective{T} <: AbstractGlobalObjective

    WrappedGlobalObjective(objective)

A global (in time) objective that wraps a function/callable. This type
automatically wraps functions/callable structs that are passed to the
optimization interface if they have the sum signature (five arguments).

[docstring: NoTerminationCriterion (src/core_types/core_types.jl, line 1849)]
signature: struct NoTerminationCriterion <: AbstractTerminationCriterion end

    NoTerminationCriterion()

A termination criterion that never terminates prematurely, leaving all timesteps to be executed.

[docstring: EndTimeTerminationCriterion (src/core_types/core_types.jl, line 1860)]
signature: struct EndTimeTerminationCriterion <: AbstractTerminationCriterion

    EndTimeTerminationCriterion(end_time)

A termination criterion that stops time-stepping when the global time reaches `end_time`.
