# Docstrings from src/Distribute/Distribute_1_partition.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: is_root (src/Distribute/Distribute_1_partition.jl, line 377)]
signature: is_root()

    is_root()
    is_root(comm)

True on the rank that owns terminal output and result writing, and true in a serial run where
MPI was never initialised, so one guard serves both:

    is_root() && println("final residual ", residuals.p[end])

[docstring: distribute (src/Distribute/Distribute_1_partition.jl, line 414)]
signature: function distribute(mesh; comm=MPI.COMM_WORLD, periodic_patches=())

    distribute(mesh; comm=MPI.COMM_WORLD, periodic_patches=())

Online mesh distribution: rank 0 partitions `mesh` (Metis k-way) and scatters one
`DistributedMesh` per rank; other ranks may pass `nothing` as `mesh`.

`periodic_patches` takes patch-name pairs, e.g. `[(:top, :bottom)]`, for meshes with
periodic boundaries: matched owner cells are contracted in the partition graph so each
periodic pair lands on one rank, and `construct_periodic` on the `DistributedMesh` then
works per rank exactly as in serial.

A `constant/polyMesh` in the working directory holding `mesh` numbered differently (e.g. after
[`reorder_mesh!`](@ref)) is rewritten in the order of `mesh`, so decomposed output maps onto it.

[docstring: distribute (src/Distribute/Distribute_1_partition.jl, line 463)]
signature: function distribute(reader::Function; dir=nothing, key=nothing, comm=MPI.COMM_WORLD, periodic_patches=())

    distribute(reader::Function; dir=nothing, key=nothing, comm=MPI.COMM_WORLD, periodic_patches=())

Read and distribute a mesh from a call every rank makes identically. Rank 0 runs `reader()` to
build the global mesh and the other ranks skip it, so no `rank == 0` guard appears in the script
and no value can differ in type between ranks:

    mesh = distribute() do
        UNV3D_mesh(path, scale=0.001)
    end

With `dir`, the decomposition is written there once and every rank then loads only its own part,
which removes rank 0's global-mesh memory ceiling from later runs. A decomposition already in
`dir` for the same number of ranks and the same `key` is reused and `reader()` is never called;
otherwise it is replaced. Without a `key` only the rank count is compared, so pass one that names
the mesh (any hashable value, e.g. the reader's arguments) whenever `dir` may hold another mesh's parts:

    mesh = distribute(dir="parts", key=(path, 0.001)) do
        UNV3D_mesh(path, scale=0.001)
    end

MPI is initialised if it is not already.

[docstring: partition_mesh (src/Distribute/Distribute_1_partition.jl, line 501)]
signature: function partition_mesh(mesh, nparts::Integer; dir, periodic_patches=(), key=nothing)

    partition_mesh(mesh, nparts; dir, periodic_patches=(), key=nothing)

Offline decomposition: partition `mesh` into `nparts` rank-local meshes and write one
`rank_<r>.xdm` per rank into `dir`, recording `key` for `distribute(reader; dir, key)`. Load with `distribute(dir; comm)` under `mpiexec -n nparts`. Each
file is binary with a header ([`mesh_info`](@ref)) naming its format, kind and rank count; a part of
another format or rank count is refused at load with the call that fixes it. A `constant/polyMesh`
in the working directory is brought to the order of `mesh` as in [`distribute`](@ref).

[docstring: distribute (src/Distribute/Distribute_1_partition.jl, line 517)]
signature: function distribute(dir::AbstractString; comm=MPI.COMM_WORLD)

    distribute(dir::AbstractString; comm=MPI.COMM_WORLD)

Load an offline decomposition written by [`partition_mesh`](@ref): each rank reads only
its own `rank_<rank>.xdm` from `dir` (no rank-0 memory bottleneck).
