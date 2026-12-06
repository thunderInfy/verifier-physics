# Docstrings from src/Solve/Preconditioners/preconditioners_0_types.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: Jacobi (src/Solve/Preconditioners/preconditioners_0_types.jl, line 23)]
signature: struct Jacobi <: MULPreconditioner

    Jacobi(; weight=4/3)

Diagonal (Jacobi) preconditioner, and the Jacobi smoother of [`AMG`](@ref). As a smoother each sweep
relaxes by `weight/λmax`, with λmax the largest eigenvalue of D⁻¹A on that level, so the default
gives the usual 2/3 damping on Poisson-like levels (λmax ≈ 2); values are clamped below 2 for
stability. As a preconditioner `weight` plays no role.

[docstring: BoomerAMG (src/Solve/Preconditioners/preconditioners_0_types.jl, line 65)]
signature: struct BoomerAMG{F,C<:HypreCoarsening,I<:HypreInterpolation,S} <: PreconditionerType

    BoomerAMG(; threshold=0.7, coarsen=HMIS(), interpolation=ExtI(), max_interp=4, aggressive=1,
        smoother=SymGaussSeidel(), sweeps=1, refresh=10, device=false) <: PreconditionerType

hypre's classical AMG (BoomerAMG) through PETSc; it needs PETSc, so a serial mesh runs it after
`distribute(mesh)`. The stock Float64 PETSc libraries include hypre (Float32 ones do not). Use it
where [`AMG`](@ref) converges poorly or the strongest reduction per solve matters.

- `threshold`: strength of connection (0.5-0.7 in 3D)
- `coarsen`: `HMIS()`, `PMIS()` or `Falgout()`; `interpolation`: `ExtI()` or `Classical()`
- `max_interp`: interpolation entries per row; `aggressive`: levels of aggressive coarsening
- `smoother`: `SymGaussSeidel()` or `GaussSeidel()` (hybrid: Gauss-Seidel within each rank, Jacobi
  across ranks); `sweeps`: `n` or `(pre, post)`
- `refresh`: hypre cannot keep its interpolation, so the whole preconditioner is rebuilt from the
  current matrix every `refresh` solves; in between it is applied as built
- `device`: on GPU fields `BoomerAMG()` is refused unless PETSc's hypre reports device execution;
  `device=true` skips that check for a build the query misreads

The defaults keep operator complexity low in 3D. On a GPU with a CUDA-built hypre, PETSc switches to
PMIS coarsening and l1-Jacobi smoothing, so GPU and CPU residuals differ. Any other hypre option
goes through `petsc_options`.

[docstring: GAMG (src/Solve/Preconditioners/preconditioners_0_types.jl, line 98)]
signature: function GAMG(; freeze=25, agg_nsmooths=1, threshold=0.0, reuse_interpolation=true, kwargs...)

    GAMG(; freeze=25, agg_nsmooths=1, threshold=0.0)

Deprecated: use [`AMG`](@ref), which runs as PETSc's GAMG on a distributed mesh. `GAMG(...)` returns
the `AMG` of PETSc's GAMG defaults: `AMG(SmoothedAggregation(threshold=threshold), smoother=Chebyshev(degree=2,
eig_ratio=11), sweeps=1, coarsest=50, refresh=freeze)`, with `Pairwise()` for `agg_nsmooths=0`.
