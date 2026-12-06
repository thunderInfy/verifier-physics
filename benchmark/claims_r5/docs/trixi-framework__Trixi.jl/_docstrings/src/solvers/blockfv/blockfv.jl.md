# Docstrings from src/solvers/blockfv/blockfv.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: UniformFiniteVolumeBasis (src/solvers/blockfv/blockfv.jl, line 17)]
signature: struct UniformFiniteVolumeBasis{RealT, NNODES, VectorT <: AbstractVector{RealT}}

    UniformFiniteVolumeBasis([RealT = Float64,] n_nodes::Integer)

A finite volume basis with `n_nodes` equidistant, cell-centered nodes on the
reference interval `[-1, 1]`.

!!! warning "Experimental code"
    This code is experimental and may change in any future release.

[docstring: VolumeIntegralFiniteVolume (src/solvers/blockfv/blockfv.jl, line 58)]
signature: struct VolumeIntegralFiniteVolume{SurfaceFlux} <: AbstractVolumeIntegral

    VolumeIntegralFiniteVolume(surface_flux)

Volume integral for the [`BlockFV`](@ref) solver. Computes numerical fluxes at internal
cell interfaces within each block element and applies the resulting flux differences.

[docstring: BlockFV (src/solvers/blockfv/blockfv.jl, line 81)]
signature: const BlockFV

    BlockFV(; n_nodes::Integer,
              surface_flux,
              RealT = Float64)

Create a block finite volume solver with `n_nodes` volumes per coordinate direction
in each cell of the mesh and the `surface_flux` as numerical flux.

!!! warning "Experimental code"
    This code is experimental and may change in any future release.
