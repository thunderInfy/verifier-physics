# Docstrings from src/Solve/Solve_1_Krylov_solvers.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: Richardson (src/Solve/Solve_1_Krylov_solvers.jl, line 18)]
signature: struct Richardson <: AbstractLinearSolver end

    Richardson()

Stationary iteration `x += M⁻¹(b - Ax)` with no Krylov acceleration. Use it with
`preconditioner = AMG(...)` for a standalone multigrid solve (repeated V-cycles); on a distributed
mesh it maps to PETSc's `richardson`.
