
# High-level docstrings

This section lists the main interfaces for interacting with codes that use Jutul as their foundation.

## Setting up models

[docstring: SimulationModel (src/core_types/core_types.jl, line 276)]
signature: function SimulationModel(

    SimulationModel(domain, system; <kwarg>)

Instantiate a model for a given `system` discretized on the `domain`.

[docstring: SimulationModel (src/core_types/core_types.jl, line 616)]
signature: function SimulationModel(g::JutulMesh, system; discretization = nothing, kwarg...)

    SimulationModel(g::JutulMesh, system; discretization = nothing, kwarg...)

Type that defines a simulation model - everything needed to solve the discrete
equations.

The minimal setup requires a [`JutulMesh`](@ref) that defines topology
together with a [`JutulSystem`](@ref) that imposes physical laws.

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


### Model API

#### Getters

[docstring: get_secondary_variables (src/models.jl, line 24)]
signature: function get_secondary_variables(model::SimulationModel)

    get_secondary_variables(model::SimulationModel)

Get the secondary variable definitions (as `OrderedDict`) for a given `model`.

Secondary variables are variables that can be computed from the primary variables
together with the parameters.

[docstring: get_primary_variables (src/models.jl, line 12)]
signature: function get_primary_variables(model::SimulationModel)

    get_primary_variables(model::SimulationModel)

Get the primary variable definitions (as `OrderedDict`) for a given `model`.

Primary variables are sometimes referred to as solution variables or
primary unknowns. The set of primary variables completely determines the state
of the system together with the `parameters`.

[docstring: get_parameters (src/models.jl, line 59)]
signature: function get_parameters(model::SimulationModel)

    get_parameters(model::SimulationModel)

Get the parameter definitions (as `OrderedDict`) for a given `model`.

Parameters are defined as static values in a forward simulation that combine
with the primary variables to compute secondary variables and model equations.

[docstring: get_variables (src/models.jl, line 36)]
signature: function get_variables(model::SimulationModel)

    get_variables(model::SimulationModel)

Get all variable definitions (as `OrderedDict`) for a given `model`.

This is the union of [`get_secondary_variables`](@ref) and [`get_primary_variables`](@ref).


Setters

[docstring: set_secondary_variables! (src/models.jl, line 123)]
signature: function set_secondary_variables!(model; kwarg...)

    set_secondary_variables!(model, varname = vardef)
    set_secondary_variables!(model, varname1 = vardef1, varname2 = vardef2)


Set a secondary variable with name `varname` to the definition `vardef` (adding if it does not exist)

[docstring: set_primary_variables! (src/models.jl, line 111)]
signature: function set_primary_variables!(model; kwarg...)

    set_primary_variables!(model, varname = vardef)
    set_primary_variables!(model, varname1 = vardef1, varname2 = vardef2)

Set a primary variable with name `varname` to the definition `vardef` (adding if it does not exist)

[docstring: set_parameters! (src/models.jl, line 133)]
signature: function set_parameters!(model; kwarg...)

    set_parameters!(model, parname = pardef)

Set a parameter with name `varname` to the definition `vardef` (adding if it does not exist)


Various

[docstring: number_of_degrees_of_freedom (src/variables/utils.jl, line 17)]
signature: function number_of_degrees_of_freedom(model::JutulModel)

Total number of degrees of freedom for a model, over all primary variables and all entities.

[docstring: number_of_values (src/variables/utils.jl, line 37)]
signature: function number_of_values(model, type = :primary)

Total number of values for a model, for a given type of variables over all entities


## Systems and domains

[docstring: JutulSystem (src/core_types/core_types.jl, line 20)]
signature: abstract type JutulSystem end

Abstract type for the physical system to be solved.

[docstring: JutulContext (src/core_types/core_types.jl, line 87)]
signature: abstract type JutulContext end

Abstract type for the context Jutul should execute in (matrix formats, memory allocation, etc.)

[docstring: JutulDomain (src/core_types/domains.jl, line 4)]
signature: abstract type JutulDomain end

Abstract type for domains where equations can be defined

[docstring: DataDomain (src/core_types/domains.jl, line 190)]
signature: function DataDomain(domain::JutulDomain; geometry = missing, kwarg...)

    DataDomain(domain::JutulDomain; property1 = p1, property2 = p2, ...)

A wrapper around a domain that allows for storing of entity-associated data.

Example:
```julia
# Grid with 6 cells and 7 interior faces
g = CartesianMesh((2, 3))
d = DataDomain(g)
d[:cell_vec] = rand(6) #ok, same as:
d[:cell_vec, Cells()] = rand(6) #ok
d[:cell_vec, Faces()] = rand(6) #not ok!
d[:face_vec, Faces()] = rand(7) #ok!
# Can also add general arrays if last dimension == entity dimension
d[:cell_vec, Cells()] = rand(10, 3, 6) #ok
# Can add general data too, but needs to be specified
d[:not_on_face_or_cell, nothing] = rand(3) # also ok
```

[docstring: DiscretizedDomain (src/core_types/domains.jl, line 76)]
signature: function DiscretizedDomain(domain::JutulDomain, disc = nothing; global_map = TrivialGlobalMap())

    DiscretizedDomain(domain, disc = nothing)

A type for a discretized domain of some other domain or mesh. May contain one or
more discretizations as-needed to write equations.

[docstring: JutulDiscretization (src/core_types/core_types.jl, line 25)]
signature: abstract type JutulDiscretization end

Abstract type for a Jutul discretization

[docstring: JutulDiscretization (src/core_types/core_types.jl, line 33)]
signature: function (D::JutulDiscretization)(i, entity = Cells())

    d = disc(i, Cells())

Ask discretization for entry `i` when discretizing some equation on the 
chosen entity (e.g. [`Cells`](@ref))


## Set up of system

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

[docstring: setup_forces (src/models.jl, line 936)]
signature: function setup_forces(model::JutulModel)

    setup_forces(model::JutulModel; force_name = force_value)

Set up forces for a given model. Keyword arguments varies depending on what the
model supports.


## Simulator interfaces

Used to run simulations once a model has been set up.

[docstring: simulate (src/simulator/simulator.jl, line 129)]
signature: function simulate(state0, model::JutulModel, timesteps::JUTUL_TSTEP_VECTOR_TYPE; parameters = setup_parameters(model), kwarg...)

    simulate(state0, model, timesteps, parameters = setup_parameters(model))
    simulate(state0, model, timesteps, info_level = 3)
    simulate(state0, model, timesteps; <keyword arguments>)


Simulate a set of `timesteps` with `model` for the given initial `state0` and optionally specific parameters.
Additional keyword arguments are passed onto [`simulator_config`](@ref) and [`simulate!`](@ref). This interface is
primarily for convenience, as all storage for the simulator is allocated upon use and discared upon return. If you
want to perform multiple simulations with the same model it is advised to instead instantiate [`Simulator`](@ref) 
and combine it with [`simulate!`](@ref).

# Arguments
- `state0::Dict`: initial state, typically created using [`setup_state`](@ref) for the `model` in use.
- `model::JutulModel`: model that describes the discretized system to solve, for example [`SimulationModel`](@ref) or [`MultiModel`](@ref).
- `timesteps`: Vector of desired report steps. The simulator will perform time
   integration until `sum(timesteps)`. You can also provide a single step in
   place of a vector. is reached, providing outputs at the end of each report
   step. If a `Inf` value is provided as any of the time-steps, the simulator
   will either perform an infinite step (if no max_timestep is provided) or the
   simulator will perform timestepping forever until the termination criterion
   is met. If you pass `Inf` and no termination criterion is provided, the
   simulator will error.
- `parameters=setup_parameters(model)`: Optional overrides the default
  parameters for the model.
- `forces=nothing`: Either `nothing` (for no forces), a single set of forces
  from `setup_forces(model)` or a `Vector` of such forces with equal length to
  `timesteps`.
- `restart=nothing`: If an integer is provided, the simulation will attempt to
  restart from that step. Requires that `output_path` is provided here or in the
  `config`.
- `config=simulator_config(model)`: Configuration object that holds many fine
  grained settings for output, linear solver, time-steps, outputs etc.

Additional arguments are passed onto [`simulator_config`](@ref).

See also [`simulate!`](@ref), [`Simulator`](@ref), [`SimulationModel`](@ref), [`simulator_config`](@ref).

[docstring: simulate (src/simulator/simulator.jl, line 150)]
signature: function simulate(state0, sim::JutulSimulator, timesteps::JUTUL_TSTEP_VECTOR_TYPE; parameters = nothing, kwarg...)

    simulate(state0, sim::JutulSimulator, timesteps; parameters = nothing, kwarg...)

Simulate a set of `timesteps` with `simulator` for the given initial `state0` and optionally specific parameters.

[docstring: simulate! (src/simulator/simulator.jl, line 179)]
signature: function simulate!(

    simulate!(sim::JutulSimulator, timesteps;
        forces = nothing,
        config = nothing,
        initialize = true,
        restart = nothing,
        state0 = nothing,
        parameters = nothing,
        states = Vector{JUTUL_OUTPUT_TYPE}(),
        reports = [],
        kwarg...
    )

Non-allocating (or perhaps less allocating) version of [`simulate!`](@ref).

# Arguments
- `initialize=true`: Perform internal updates as if this is the first time
- `states`, `reports`: Pre-allocated output containers. Defaults are fresh empty
  vectors. Supply your own to retain partial output when `simulate!` throws
  mid-loop (e.g. from a `post_ministep_hook`).

See also [`simulate`](@ref) for additional supported input arguments.

[docstring: solve_timestep! (src/simulator/simulator.jl, line 313)]
signature: function solve_timestep!(

    solve_timestep!(sim, dT, forces, max_its, config; <keyword arguments>)

Internal function for solving a single time-step with fixed driving forces.

# Arguments
- `sim`: `Simulator` instance.
- `dT`: time-step to be solved
- `forces`: Driving forces for the time-step
- `max_its`: Maximum number of steps/Newton iterations.
- `config`: Configuration for solver (typically output from `simulator_config`).

Note: This function is exported for fine-grained simulation workflows. The general [`simulate`](@ref) interface is
both easier to use and performs additional validation.


Configure a simulator:

[docstring: Simulator (src/simulator/types.jl, line 26)]
signature: function Simulator(model; extra_timing = false, executor = default_executor(), kwarg...)

    Simulator(model; <kwarg>)

Set up a simulator object for a `model` that can be used by [`simulate!`](@ref).
To avoid manually instantiating the simulator, the non-mutating
[`simulate`](@ref) interface can be used instead.

[docstring: simulator_config (src/simulator/config.jl, line 121)]
signature: function simulator_config(sim; kwarg...)

    simulator_config(sim; info_level = 3, linear_solver = GenericKrylov())

Set up a simulator configuration object that can be passed onto
[`simulate!`](@ref).

There are many options available to configure a given simulator. The best way to
get an overview of these possible configuration options is to instatiate the
config without any arguments and inspecting the resulting table by calling
`simulator_config(sim)` in the REPL.

[docstring: JutulConfig (src/simulator/types.jl, line 130)]
signature: function JutulConfig(name = nothing)

JutulConfig(name = nothing)

A configuration object that acts like a `Dict{Symbol,Any}` but contains
additional data to limit the valid keys and values to those added by [`add_option!`](@ref)

[docstring: add_option! (src/config.jl, line 9)]
signature: function add_option!(opts::JutulConfig, name::Symbol, default_value, short_description = "", value = missing; description = missing, types = Any, values = missing, replace = false)

    add_option!(opts::JutulConfig, :my_cool_option, 3, "My option has this brief description")

Add an option to existing [`JutulConfig`](@ref) structure. Additional currently
undocumented keyword arguments can be used to restrict valid types and values.


The options for the simulator can be set during a call to `simulate` or
`simulate!` by passing a keyword argument `config = ...` with a `JutulConfig`
object or by passing keyword arguments directly to `simulate` or `simulate!`
that will be added to the default configuration. We can see the default options
by calling `simulator_config` on a simulator object and showing it in the REPL:

```@example
using Jutul
sys = ScalarTestSystem()
D = ScalarTestDomain()
model = SimulationModel(D, sys)
state0 = setup_state(model, Dict(:XVar=>0.0))
sim = Simulator(model, state0 = state0)
config = simulator_config(sim)
```

## Linear solvers

[docstring: GenericKrylov (src/linsolve/krylov.jl, line 34)]
signature: mutable struct GenericKrylov <: AbstractKrylov

    GenericKrylov(solver = :gmres; preconditioner = nothing; <kwarg>)

Solver that wraps `Krylov.jl` with support for preconditioning.

[docstring: LUSolver (src/linsolve/scalar_cpu.jl, line 7)]
signature: mutable struct LUSolver

    LUSolver(; reuse_memory = true, check = true, max_size = 50000)

Direct solver that calls `lu` directly. Direct solvers are highly accurate, but
are costly in terms of memory usage and execution speed for larger systems.

[docstring: KLUSolver (src/ext/klu_ext.jl, line 9)]
signature: mutable struct KLUSolver

    KLUSolver(; reuse_memory = true, check = true, max_size = 50000)

Direct solver using KLU for a `SparseMatrixCSC` Jacobian. Suitable for small
systems with a low fill ratio `nnz(L + U) / nnz(J)`. Requires `using KLU`.


### Preconditioners

[docstring: AMGPreconditioner (src/linsolve/precond/amg.jl, line 51)]
signature: mutable struct AMGPreconditioner{O} <: JutulPreconditioner

    AMGPreconditioner(method = :hmis; kwargs...)

Jutul preconditioner wrapper for the backend-portable algebraic multigrid
implementation in the internal `KAPreconditioners` module. The default uses HMIS
coarsening with a SPAI0 smoother. The supported compatibility methods are
`:hmis`, `:aggregation`, and `:ruge_stuben`. They default to Extended+i,
piecewise-constant, and classical interpolation, respectively.

The experimental `:pmis` method uses parallel coarsening with Extended+i
interpolation by default. Setup and `reuse=:memory` keep CSR data on its
backend, including on the GPU. The host reads scalar counts and stopping flags.
On the KernelAbstractions CPU backend, the row kernels can use multiple Julia
threads (start Julia with `--threads=auto`).
PMIS supports Float32 and Float64 matrices, SPAI0 smoothing, and no aggressive
levels. SPAI0 computes its diagonal from CSR values on the backend. ILU0 and
DILU setup currently need a host copy of the CSR pattern for scheduling.
The coarse solver uses LU only when the terminal grid reaches `coarse_size`.
Larger terminal grids use SPAI0 relaxation, including when coarsening stalls
or reaches `max_levels`. On accelerators, dense LU is also capped at 256 rows,
independently of `coarse_size`. Use `coarse_solver=:spai0` to always use
kernels for the coarse solve as well.

The other options of the AMG preconditioner correspond to the fields of
`AMGOptions` and control various aspects of the multigrid hierarchy, such as the
coarsening strategy, interpolation method, smoother configuration, and cycle
type. These are not a public API and are subject to change without notice or
major version bump.

`aggressive_levels` defaults to zero. A positive value applies a HYPRE-style
second coarsening pass on that many levels, starting with the finest. RS/HMIS
use two-stage Extended+i interpolation on those levels, composing fine-to-first
coarse interpolation with partial interpolation to the final coarse set.

`theta` defaults to 0.25 for `:ruge_stuben` and 0.5 for `:hmis`.
`second_pass` overrides the classical RS second pass when the method is
Ruge-Stuben. The shared `strength_type` can be `:signed_fallback` (default),
`:signed`, or `:absolute`. `aggressive_num_paths` (default 1) controls the
second strength graph for RS/HMIS. `aggressive_interpolation` accepts an
`TwoStageExtendedIInterpolation(...)` configuration with independent factor and
product truncation and row limits. Explicit `ExtendedIInterpolation(...)` selects
the legacy distance-two path. See `AMGOptions` for these settings.

With `reuse=:partial_operators` or `:partial_sparsity`,
`n_levels_partial_keep` controls how many leading levels retain their
symbolic structure (default 3). `n_partial_keep` can shorten that prefix
at the first level whose matrix size is below the specified value. Its
default of -1 disables the size limit. The remaining levels rebuild their
symbolic data on each full update.

[docstring: ILUZeroPreconditioner (src/linsolve/precond/ilu.jl, line 4)]
signature: mutable struct ILUZeroPreconditioner <: JutulPreconditioner

ILU(0) preconditioner on CPU

[docstring: JacobiPreconditioner (src/linsolve/precond/jacobi.jl, line 4)]
signature: mutable struct JacobiPreconditioner <: DiagonalPreconditioner

Damped Jacobi preconditioner on CPU

[docstring: SPAI0Preconditioner (src/linsolve/precond/spai.jl, line 4)]
signature: mutable struct SPAI0Preconditioner <: DiagonalPreconditioner

Sparse Approximate Inverse preconditioner of lowest order -- SPAI(0)

[docstring: LUPreconditioner (src/linsolve/precond/various.jl, line 11)]
signature: mutable struct LUPreconditioner <: JutulPreconditioner

Full LU factorization as preconditioner (intended for smaller subsystems)

[docstring: GroupWisePreconditioner (src/linsolve/precond/various.jl, line 61)]
signature: mutable struct GroupWisePreconditioner <: JutulPreconditioner

Multi-model preconditioners


## Execution contexts

[docstring: DefaultContext (src/core_types/contexts/default.jl, line 2)]
signature: struct DefaultContext <: CPUJutulContext

Default CPU context. See [`secondary_scheme`](@ref) for secondary-variable scheduling.

[docstring: ParallelCSRContext (src/core_types/contexts/csr.jl, line 16)]
signature: struct ParallelCSRContext <: CPUJutulContext

    ParallelCSRContext()
    # 5 threads (provided that Julia was started at least --threads=5)
    ParalellCSRContext(5)
    # Use @threads :static for the threaded loops
    ParalellCSRContext(thread_type = :threads_static)
    # Use batch threading for the threaded loops
    ParalellCSRContext(thread_type = :batch)
    # Use serial loops for the threaded loops
    ParalellCSRContext(thread_type = :serial)

A context that uses a CSR sparse matrix format together with threads.
See [`secondary_scheme`](@ref) for secondary-variable scheduling.

[docstring: secondary_scheme (src/variable_evaluation.jl, line 22)]
signature: secondary_scheme(model)

    secondary_scheme(model)
    secondary_scheme(context::JutulContext)

Select how secondary variables are evaluated. The model method defaults to its
context and can be specialized for application models. CPU contexts accept the
`secondary_scheme` keyword with these values:

- `:flat` (default): one contiguous batch per worker.
- `:fused`: evaluate all variables of each entity on cache-sized tiles, using
  `minbatch(context)` entities per tile. Dependencies must be entity-local.
- `:strided`: spread up to four batches per worker across the entities to
  balance spatially uneven property costs.

The non-default schemes use host evaluation; device kernels retain `:flat`.
The context's choice is obtained through [`context_secondary_scheme`](@ref).

[docstring: context_secondary_scheme (src/core_types/contexts/interface.jl, line 8)]
signature: context_secondary_scheme(::JutulContext)

    context_secondary_scheme(context::JutulContext)

Return the context's secondary-variable scheduling scheme. Defaults to `:flat`.
