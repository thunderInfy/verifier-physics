# Docstrings from src/Solve/Solve_1_mixed_precision.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: FullPrecision (src/Solve/Solve_1_mixed_precision.jl, line 11)]
signature: struct FullPrecision <: AbstractSolvePrecision end

    FullPrecision()

Default `SolverSetup` precision: the linear system is solved in the mesh's float type.

[docstring: MixedF32 (src/Solve/Solve_1_mixed_precision.jl, line 29)]
signature: struct MixedF32 <: AbstractMixedPrecision end

    MixedF32()

`SolverSetup` precision that solves each linear system for its correction in `Float32`. The
residual `r = b - Ax` and the update `x += d` are formed in the mesh's float type, so the solution
keeps full accuracy while the Krylov iterations, matrix and preconditioner use `Float32` storage,
which halves the memory traffic of each iteration. A single `Float32` solve cannot reduce the
residual by much more than `1e-5`; when `rtol` asks for more, the correction is repeated
(iterative refinement) until the full-precision residual meets `rtol`, so tight tolerances, e.g.
in transient runs, are met as in full precision.

Supported with the Krylov solvers (`Cg`, `Cgs`, `Bicgstab`, `Gmres`) and every serial
preconditioner, which is built on the `Float32` matrix. On distributed meshes PETSc solves the
correction with its `Float32` library (PETSc_jll loads it beside the `Float64` one), so PETSc
preconditioners (e.g. `AMG`, run as GAMG) are available too.

[docstring: MixedF16 (src/Solve/Solve_1_mixed_precision.jl, line 46)]
signature: struct MixedF16 <: AbstractMixedPrecision end

    MixedF16()

As [`MixedF32`](@ref) with the off-diagonal matrix entries stored in `Float16`, which halves the
matrix traffic again; the Krylov iterations run in `Float32`. The system is scaled symmetrically to
unit diagonal to fit `Float16`'s range, the diagonal is kept in `Float32` and compensated so the
rounded matrix keeps the exact row sums of the scaled system, and each correction is applied with a
minimal-residual step length computed in full precision. A single correction reduces the residual
by about `1e-3` at most, so tighter `rtol` takes several corrections.

Serial meshes and the `Jacobi` preconditioner only: the scaled matrix has a unit diagonal, so
Jacobi is applied as part of the scaling at no extra cost, while factorisation preconditioners
would need their own higher-precision copy of the matrix, removing the saving. Useful on GPUs;
CPUs without native `Float16` arithmetic run it slower than `MixedF32`.
