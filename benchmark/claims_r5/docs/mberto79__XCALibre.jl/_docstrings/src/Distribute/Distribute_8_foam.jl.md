# Docstrings from src/Distribute/Distribute_8_foam.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: FOAMCase (src/Distribute/Distribute_8_foam.jl, line 12)]
signature: struct FOAMCase{TI<:Integer,TF<:AbstractFloat}

    FOAMCase(dir; scale=1, integer_type=Int32, float_type=Float64)

An OpenFOAM case already decomposed into `processor<rank>/` directories (by `decomposePar` or by a
distributed XCALibre run with `output=OpenFOAM()`). `distribute(FOAMCase(dir))` gives each rank its
own part without any rank reading the global mesh; the keywords are those of [`FOAM3D_mesh`](@ref).

[docstring: distribute (src/Distribute/Distribute_8_foam.jl, line 31)]
signature: function distribute(case::FOAMCase{TI,TF}; comm=MPI.COMM_WORLD) where {TI,TF}

    distribute(case::FOAMCase; comm=MPI.COMM_WORLD)

Load a decomposed OpenFOAM case: each rank reads `processor<rank>/constant/polyMesh`, and ghost cells
are built by one exchange with each neighbour across the processor patches. Run under
`mpiexec -n <number of processor directories>`. Original cell ids come from `cellProcAddressing` when
the case has it, so `gather` returns fields in the undecomposed order; otherwise in rank-block order.
