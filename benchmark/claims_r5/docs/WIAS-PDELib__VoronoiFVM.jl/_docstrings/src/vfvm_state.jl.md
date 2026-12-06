# Docstrings from src/vfvm_state.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: SystemState (src/vfvm_state.jl, line 16)]
signature: mutable struct SystemState{

$(TYPEDEF)

Structure holding state information for finite volume system.


Type parameters:
- Tv: element type of solution vectors and matrix
- TMatrix:  matrix type
- TSolArray: type of solution vector: (Matrix or SparseMatrixCSC)
- TData: type of user data

Type fields:
$(TYPEDFIELDS)

[docstring: system (src/vfvm_state.jl, line 24)]
signature: system::System

Related finite volume system

[docstring: data (src/vfvm_state.jl, line 29)]
signature: data::TData

User data 

[docstring: solution (src/vfvm_state.jl, line 34)]
signature: solution::TSolArray

Solution vector

[docstring: matrix (src/vfvm_state.jl, line 39)]
signature: matrix::TMatrix

Jacobi matrix for nonlinear problem

[docstring: generic_matrix (src/vfvm_state.jl, line 44)]
signature: generic_matrix::TGenericMatrix

Sparse matrix for generic operator handling

[docstring: dudp (src/vfvm_state.jl, line 49)]
signature: dudp::Vector{TSolArray}

Parameter derivative (vector of solution arrays)

[docstring: update (src/vfvm_state.jl, line 54)]
signature: update::TSolArray

Vector holding Newton update

[docstring: residual (src/vfvm_state.jl, line 59)]
signature: residual::TSolArray

Vector holding Newton residual

[docstring: linear_cache (src/vfvm_state.jl, line 64)]
signature: linear_cache::Any

Linear solver cache

[docstring: params (src/vfvm_state.jl, line 69)]
signature: params::Vector{Tp}

Parameter vector

[docstring: uhash (src/vfvm_state.jl, line 75)]
signature: uhash::UInt64

Hash value of latest unknowns vector the assembly was called with
(used by differential equation interface)

[docstring: history (src/vfvm_state.jl, line 81)]
signature: history::Union{DiffEqHistory, Nothing}

History record for solution process
(used by differential equation interface)

[docstring: SystemState (src/vfvm_state.jl, line 99)]
signature: function SystemState(

    SystemState(Tv, system; data=system.physics.data, matrixtype=system.matrixtype)

Create state information for finite volume system.

Arguments:
- `Tv`: value type of unknowns, matrix
- `system`: Finite volume system

Keyword arguments:
- `data`: User data. Default: `data(system)`
- `matrixtype`. Default: `system.matrixtype`

[docstring: SystemState (src/vfvm_state.jl, line 165)]
signature: SystemState(system::AbstractSystem{Tv, Tc, Ti, Tm}; kwargs...) where {Tv, Tc, Ti, Tm}

    SystemState(system; kwargs...)

Shortcut for creating state with value type defined by `Tv` type parameter of system

[docstring: similar (src/vfvm_state.jl, line 173)]
signature: function Base.similar(state::SystemState; data = state.data)

    similar(state; data=state.data)

Create a new state of with the same system, different work arrays, and possibly different data.
The matrix of the new state initially shares the sparsity structure with `state`.
