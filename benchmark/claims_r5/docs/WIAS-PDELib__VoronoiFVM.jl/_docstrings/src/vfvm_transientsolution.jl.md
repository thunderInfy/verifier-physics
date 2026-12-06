# Docstrings from src/vfvm_transientsolution.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: AbstractTransientSolution (src/vfvm_transientsolution.jl, line 6)]
signature: abstract type AbstractTransientSolution{T, N, A, B} <: AbstractDiffEqArray{T, N, A} end

$(TYPEDEF)

Abstract type for transient solution

[docstring: TransientSolution (src/vfvm_transientsolution.jl, line 31)]
signature: mutable struct TransientSolution{T, N, A, B} <: AbstractTransientSolution{T, N, A, B}

$(TYPEDEF)

Transient solution structure

## Fields
$(TYPEDFIELDS)


## Interface

Object of this type adhere to the `AbstractDiffEqArray`  interface.
For indexing and interpolation, see [https://diffeq.sciml.ai/stable/basics/solution/](https://diffeq.sciml.ai/stable/basics/solution/).

In particular, a TransientSolution `sol` can be accessed as follows:
- `sol.u[i]` contains the solution for timestep `i`
- `sol[ispec,:,i]` contains the solution for component `ispec` at timestep `i`
- `sol(t)` returns a (linearly) interpolated solution value for `t`.
- `sol.t[i]` is the corresponding time for timestep `i`
- `sol[ispec,ix,i]` refers to solution of component `ispec` at node `ix` at moment `i`

[docstring: u (src/vfvm_transientsolution.jl, line 35)]
signature: u::A

Vector of solutions

[docstring: t (src/vfvm_transientsolution.jl, line 40)]
signature: t::B

Vector of times

[docstring: history (src/vfvm_transientsolution.jl, line 45)]
signature: history::Union{TransientSolverHistory, DiffEqHistory}

History

[docstring: append! (src/vfvm_transientsolution.jl, line 64)]
signature: Base.append!

    append!(tsol::AbstractTransientSolution, t, sol)

Append time step solution `sol` as solution at time `t` to tsol. 
`sol` will be directly references in `tsol`. This method does not copy `sol`.
If during a time steping process it is the same vector, a `copy` should appended.

Defined in VoronoiFVM.jl.

[docstring: VectorOfDiskArrays (src/vfvm_transientsolution.jl, line 147)]
signature: function VectorOfDiskArrays(obj::AbstractArray{T}; keep_open = true, fname = _tempname()) where {T}

````
VectorOfDiskArrays(firstobj:AbstractArray;
                   keep_open=true,
                   fname= fname=tempname(pwd())*".jld2")
````
Constructor of vector of arrays stored on disk (via JLD2).

- `keep_open`: if true, disk file is not closed during the existence of the object
- `fname`: file name for the disk file


The disk file is automatically removed if the object is garbage collected.

[docstring: TransientSolution (src/vfvm_transientsolution.jl, line 181)]
signature: function TransientSolution(

````
TransientSolution(t0,inival;
                  in_memory=true,
                  keep_open=true,
                  fname=tempname(pwd())*".jld2"
````
Constructor of transient solution with initial value and initial time.

- `in_memory`: if true (default), data are kept in main memory, otherwise on disk (via JLD2)
- `keep_open`: if true, disk file is not closed during the existence of the object
- `fname`: file name for the disk file
