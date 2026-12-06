# Docstrings from src/linsolve/precond/amg.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: AMGPreconditioner (src/linsolve/precond/amg.jl, line 51)]
signature: mutable struct AMGPreconditioner{O} <: JutulPreconditioner

    AMGPreconditioner(method = :hmis; kwargs...)

Jutul preconditioner wrapper for the backend-portable algebraic multigrid
implementation in the internal `KAPreconditioners` module. The default uses HMIS
coarsening with a SPAI0 smoother. The supported compatibility methods are
`:hmis`, `:aggregation`, and `:ruge_stuben`. They default to Extended+i,
piecewise-constant, and classical interpolation, respectively.

The experimental `:pmis` method uses parallel coarsening with Extended+i
interpolation by default. Setup and `reuse=:memory` keep CSR data on its
backend, including on the GPU. The host reads scalar counts and stopping flags.
On the KernelAbstractions CPU backend, the row kernels can use multiple Julia
threads (start Julia with `--threads=auto`).
PMIS supports Float32 and Float64 matrices, SPAI0 smoothing, and no aggressive
levels. SPAI0 computes its diagonal from CSR values on the backend. ILU0 and
DILU setup currently need a host copy of the CSR pattern for scheduling.
The coarse solver uses LU only when the terminal grid reaches `coarse_size`.
Larger terminal grids use SPAI0 relaxation, including when coarsening stalls
or reaches `max_levels`. On accelerators, dense LU is also capped at 256 rows,
independently of `coarse_size`. Use `coarse_solver=:spai0` to always use
kernels for the coarse solve as well.

The other options of the AMG preconditioner correspond to the fields of
`AMGOptions` and control various aspects of the multigrid hierarchy, such as the
coarsening strategy, interpolation method, smoother configuration, and cycle
type. These are not a public API and are subject to change without notice or
major version bump.

`aggressive_levels` defaults to zero. A positive value applies a HYPRE-style
second coarsening pass on that many levels, starting with the finest. RS/HMIS
use two-stage Extended+i interpolation on those levels, composing fine-to-first
coarse interpolation with partial interpolation to the final coarse set.

`theta` defaults to 0.25 for `:ruge_stuben` and 0.5 for `:hmis`.
`second_pass` overrides the classical RS second pass when the method is
Ruge-Stuben. The shared `strength_type` can be `:signed_fallback` (default),
`:signed`, or `:absolute`. `aggressive_num_paths` (default 1) controls the
second strength graph for RS/HMIS. `aggressive_interpolation` accepts an
`TwoStageExtendedIInterpolation(...)` configuration with independent factor and
product truncation and row limits. Explicit `ExtendedIInterpolation(...)` selects
the legacy distance-two path. See `AMGOptions` for these settings.

With `reuse=:partial_operators` or `:partial_sparsity`,
`n_levels_partial_keep` controls how many leading levels retain their
symbolic structure (default 3). `n_partial_keep` can shorten that prefix
at the first level whose matrix size is below the specified value. Its
default of -1 disables the size limit. The remaining levels rebuild their
symbolic data on each full update.

[docstring: KASmootherPreconditioner (src/linsolve/precond/amg.jl, line 215)]
signature: mutable struct KASmootherPreconditioner{C} <: JutulPreconditioner

    KASmootherPreconditioner(config = KAPreconditioners.SPAI0())

Wrap a backend-portable smoother in Jutul's preconditioner lifecycle. A symbol
(`:spai0`, `:gauss_seidel`, `:hybrid_gauss_seidel`, `:ilu0`, `:dilu`, or `:vendor_ilu`) can be supplied
instead of a smoother config.
Symbol-based ILU0 and DILU default to `ordering=:auto`: CUDA uses cached
dependency-level storage and other backends retain natural storage. Pass an
explicit `ordering` to override this choice.
