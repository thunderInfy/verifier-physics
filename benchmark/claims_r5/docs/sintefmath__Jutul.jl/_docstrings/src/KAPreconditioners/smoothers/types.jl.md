# Docstrings from src/KAPreconditioners/smoothers/types.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: SPAI0 (src/KAPreconditioners/smoothers/types.jl, line 14)]
signature: struct SPAI0 <: AbstractSmoother

Sparse approximate-inverse relaxation with the matrix sparsity pattern.

[docstring: GaussSeidel (src/KAPreconditioners/smoothers/types.jl, line 28)]
signature: struct GaussSeidel <: AbstractSmoother

    GaussSeidel(steps=1, damping=1.0)

Forward Gauss-Seidel on the down cycle and backward Gauss-Seidel on the up
cycle. This CPU smoother mirrors BoomerAMG's default serial relaxation.

[docstring: HybridGaussSeidel (src/KAPreconditioners/smoothers/types.jl, line 60)]
signature: struct HybridGaussSeidel <: AbstractSmoother

    HybridGaussSeidel(steps=1, damping=1.0; npartitions=Threads.nthreads(),
        min_partition_size=8192, partitioner=:contiguous, l1=true)

CPU hybrid Gauss-Seidel for real scalar matrices. Each partition sweeps its
owned rows sequentially, with cross-partition contributions frozen at the
start of every sweep. Down/up cycles use forward/backward ordering. Standalone
application uses both directions. No coloring or per-color launches are used.

By default, half the sum of absolute cross-partition coefficients is added to
the diagonal magnitude (scaled ℓ₁ GS). This guarantees convergence for SPD
matrices and changes only interface rows. `l1=false` selects ordinary hybrid
GS. Contiguous partitions preserve memory locality and avoid graph setup;
`partitioner=:metis` reduces interfaces on irregular meshes. Small levels use
fewer partitions so each has at least `min_partition_size` rows when possible.
An explicit row ownership vector can be passed to
`setup_smoother(A, config; partition=owners)`.

[docstring: ILU0 (src/KAPreconditioners/smoothers/types.jl, line 98)]
signature: struct ILU0 <: AbstractSmoother

    ILU0(steps=1, damping=1.0; ordering=:natural)

Level-scheduled incomplete LU factorization with zero fill. The symbolic level
schedules are retained and reused when matrix coefficients are updated.
`ordering=:level` groups storage by dependency level while preserving the
direction of every original matrix edge, retaining the natural-order
factorization up to roundoff. CUDA caches graphs of its factorization and
triangular sweeps.
`ordering=:auto` selects level storage on CUDA and natural storage otherwise.
`ordering=:multicolor` symmetrically permutes the matrix by a greedy coloring
of its undirected sparsity graph. This reduces sequential stages but changes
the preconditioner and can increase Krylov iterations.

[docstring: DILU (src/KAPreconditioners/smoothers/types.jl, line 121)]
signature: struct DILU <: AbstractSmoother

    DILU(steps=1, damping=1.0; ordering=:natural)

Diagonal ILU(0), implemented with level-scheduled factorization and triangular
sweeps following Andersen et al. The level schedule preserves the natural row
ordering, so host and accelerator backends construct the same preconditioner.
`ordering=:level` groups storage by dependency level as for `ILU0`, retaining
the natural-order preconditioner. CUDA caches graphs of its factorization and
triangular sweeps.
`ordering=:multicolor` uses the same optional coloring as `ILU0`, changing the
factorization ordering on both backends.
`ordering=:auto` selects level storage on CUDA and natural storage otherwise.

[docstring: VendorILU (src/KAPreconditioners/smoothers/types.jl, line 138)]
signature: struct VendorILU <: AbstractSmoother

    VendorILU(steps=1, damping=1.0)

Backend-native ILU(0). Scalar matrices use the vendor CSR implementation and
matrices with static dense blocks use the vendor block CSR implementation.
Setup throws when the matrix backend has no native implementation.
