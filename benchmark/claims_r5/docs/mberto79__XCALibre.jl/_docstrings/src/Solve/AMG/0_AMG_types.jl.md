# Docstrings from src/Solve/AMG/0_AMG_types.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: Direct (src/Solve/AMG/0_AMG_types.jl, line 27)]
signature: struct Direct <: AbstractAMGCoarseSolve

    Direct(; max_rows=512)

Solve the coarsest level exactly. On a GPU the factor stays on the device while the coarsest level
has at most `max_rows` rows, and is solved on the host otherwise (`max_rows=0` always uses the
host). On a CPU backend `max_rows` has no effect.

[docstring: Smoothed (src/Solve/AMG/0_AMG_types.jl, line 40)]
signature: struct Smoothed{S} <: AbstractAMGCoarseSolve

    Smoothed(smoother=Chebyshev(degree=10); sweeps=1)

Approximate the coarsest solve on the device by a fixed number of smoother sweeps from zero, a
fixed linear operator, so it is valid inside `Cg()`. Suits a large coarsest level (big
`coarsest`) on a GPU, where a factorisation would not fit. On a CPU backend it is a `Direct()` solve.

[docstring: Iterative (src/Solve/AMG/0_AMG_types.jl, line 52)]
signature: struct Iterative{S,F} <: AbstractAMGCoarseSolve

    Iterative(solver=Bicgstab(); rtol=1e-2, atol=0.0, itmax=50)

Solve the coarsest level on the device with a Jacobi-preconditioned Krylov solver (`Cg()` for
symmetric matrices, `Bicgstab()` for any). The result depends on the right-hand side, so it needs
`SolverSetup(solver=Richardson())`. On a CPU backend it is a `Direct()` solve.

[docstring: Pairwise (src/Solve/AMG/0_AMG_types.jl, line 82)]
signature: struct Pairwise <: AbstractAMGCoarsening

    Pairwise(merges=2)

Pairwise agglomeration: each cell is paired with the neighbour it is most strongly coupled to
(largest `|aᵢⱼ|`), `merges` times per level, so clusters hold about `2^merges` cells. Couplings
across faces facing y and z count 1% and 2% more, so equal couplings pair in one fixed direction
and uniform cells form box-shaped clusters, however the cells are numbered. Transfer
between levels is piecewise constant and coarse matrices are Galerkin products. Cheap to set up,
light on memory and robust for non-symmetric matrices; the default.

[docstring: SmoothedAggregation (src/Solve/AMG/0_AMG_types.jl, line 97)]
signature: struct SmoothedAggregation{F,C} <: AbstractAMGCoarsening

    SmoothedAggregation(; threshold=0.0, weight=4/3, near_nullspace=nothing)

Smoothed-aggregation AMG: aggregates of strongly coupled cells (`|aᵢⱼ|² ≥ threshold²·|aᵢᵢ aⱼⱼ|`) with
a Jacobi-smoothed interpolation (`weight` scaled by the largest eigenvalue of D⁻¹A). Fewer
iterations than `Pairwise` on hard symmetric problems, at a higher setup and memory cost.

[docstring: RugeStuben (src/Solve/AMG/0_AMG_types.jl, line 111)]
signature: struct RugeStuben{F} <: AbstractAMGCoarsening

    RugeStuben(; threshold=0.25)

Classical (Ruge-Stüben) AMG with direct interpolation. Serial meshes only; on a distributed mesh use
`BoomerAMG()`.

[docstring: Chebyshev (src/Solve/AMG/0_AMG_types.jl, line 132)]
signature: struct Chebyshev{F} <: AbstractAMGSmoother

    Chebyshev(; degree=3, eig_ratio=10.0, lambda_scale=1.1)

Chebyshev polynomial smoother of the given `degree` on Jacobi-scaled levels, targeting the spectrum
`[λmax/eig_ratio, λmax]` (λmax estimated per level, inflated by `lambda_scale`). Runs on CPU and GPU.

[docstring: GaussSeidel (src/Solve/AMG/0_AMG_types.jl, line 151)]
signature: struct GaussSeidel <: AbstractAMGSmoother end

    GaussSeidel()
    SymGaussSeidel()

Forward Gauss-Seidel, or a forward then a backward sweep. CPU only.

[docstring: SOR (src/Solve/AMG/0_AMG_types.jl, line 161)]
signature: struct SOR{F} <: AbstractAMGSmoother

    SOR(omega=1.0)
    SSOR(omega=1.0)

Successive over-relaxation with the direct factor `omega` in (0, 2), forward (`SOR`) or forward then
backward (`SSOR`); `omega=1` is `GaussSeidel()`/`SymGaussSeidel()`. CPU only.

[docstring: Sweeps (src/Solve/AMG/0_AMG_types.jl, line 207)]
signature: struct Sweeps

    Sweeps(pre, post; grow=0, max=Base.max(pre, post, 4))

Smoother sweeps before (`pre`) and after (`post`) the coarse correction on each level: level `l`
(finest `l = 1`) runs `min(pre + grow*(l-1), max)` sweeps before and the
same rule for `post` after. `AMG(sweeps=2)` is `Sweeps(2, 2)` and `AMG(sweeps=(0, 2))` is
`Sweeps(0, 2)`. Unequal `pre` and `post` make the V-cycle non-symmetric, which `Cg()` tolerates
through its flexible update; a symmetric V-cycle remains the better partner for `Cg()`.

[docstring: NativeAMG (src/Solve/AMG/0_AMG_types.jl, line 241)]
signature: struct NativeAMG{CS}

    NativeAMG(; coarse=Direct(), scale_correction=true, fuse=0)

Settings of XCALibre's own AMG (serial meshes) that have no PETSc counterpart:

- `coarse`: coarsest-level solve, `Direct()`, `Smoothed(...)` or `Iterative(...)`
- `scale_correction`: scale each coarse correction by the energy-optimal factor `(r·c)/(c·Ac)`
- `fuse`: with `Pairwise()`, the number of coarse levels below the finest that are not stored but
  applied through the finer matrix; saves memory at the cost of extra matrix products per V-cycle.
  Needs `Jacobi()` or `Chebyshev()`

[docstring: AMG (src/Solve/AMG/0_AMG_types.jl, line 282)]
signature: struct AMG{C,S,N,TS} <: PreconditionerType

    AMG(coarsening=Pairwise(); smoother=Jacobi(), sweeps, coarsest=4096, refresh=5, native=NativeAMG()) <: PreconditionerType

Algebraic multigrid preconditioner: `SolverSetup(solver=Cg(), preconditioner=AMG())` for symmetric
systems such as pressure, `solver=Bicgstab()` for non-symmetric ones (compressible pressure,
momentum), `solver=Richardson()` for plain V-cycles.

- `coarsening`: `Pairwise()`, `SmoothedAggregation()` or `RugeStuben()`
- `smoother`: `Jacobi()`, `Chebyshev()`, `GaussSeidel()`, `SymGaussSeidel()`, `SOR(ω)`, `SSOR(ω)`
- `sweeps`: `n`, `(pre, post)` or [`Sweeps`](@ref); defaults to 2 for `Jacobi()`, 1 otherwise
- `coarsest`: stop coarsening once a level has at most this many rows
- `refresh`: the coarse levels are recomputed from the current matrix every `refresh` solves; the
  aggregates and interpolation are kept while the sparsity pattern is unchanged
- `native`: [`NativeAMG`](@ref) settings used on serial meshes only

A serial mesh runs XCALibre's own AMG; a distributed mesh runs PETSc's GAMG with the same coarsening
family, smoother and sweeps (see the AMG section of the user guide for what differs). Settings a
path cannot honour stop the run there. `SolverSetup(precision=MixedF32())` stores the coarse levels
in Float32.
