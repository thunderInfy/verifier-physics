# Docstrings from src/Distribute/Distribute_0_types.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: DistributedMesh (src/Distribute/Distribute_0_types.jl, line 50)]
signature: struct DistributedMesh{M<:AbstractMesh,P<:Partition,PP<:ProcessorPatch,VG<:AbstractVector{GlobalInt}} <: AbstractMesh

    DistributedMesh <: AbstractMesh

Wraps a rank-local mesh (owned + one ghost layer) with partition and communication
metadata. All non-metadata properties forward to the wrapped mesh, so fields, `Physics`
and kernels treat it as a normal mesh.

[docstring: bind_device! (src/Distribute/Distribute_0_types.jl, line 94)]
signature: function bind_device!(backend; comm=MPI.COMM_WORLD)

    bind_device!(backend; comm=MPI.COMM_WORLD)
    bind_device!(backend, rank)

Bind this MPI rank to a GPU. Without `rank`, the rank's position among the ranks on its own node
picks the device, so ranks on one node take its devices in turn whatever the global rank order;
when a node has more ranks than devices they share, and a warning says so. `bind_device!(backend,
rank)` binds to device `rank % ndevices` explicitly. No-op on CPU. Call before `adapt(backend,
dmesh)` or building fields/`HaloExchange` on a GPU backend.
