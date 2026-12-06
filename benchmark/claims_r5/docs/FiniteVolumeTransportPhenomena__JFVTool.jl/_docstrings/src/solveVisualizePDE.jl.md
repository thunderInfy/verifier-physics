# Docstrings from src/solveVisualizePDE.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: DirectSolver (src/solveVisualizePDE.jl, line 20)]
signature: struct DirectSolver <: AbstractLinearSolver end

    DirectSolver()

Default backend: solve `M \\ RHS` directly (sparse LU). Behavior identical to
the historical solver.

[docstring: FactorizedSolver (src/solveVisualizePDE.jl, line 31)]
signature: struct FactorizedSolver{F} <: AbstractLinearSolver

    FactorizedSolver(M)
    FactorizedSolver(factorization)

Precompute and reuse a factorization of `M`. Pass the same `FactorizedSolver`
to repeated `solveLinearPDE`/`solveLinearPDE!` calls whose system matrix does
not change (only the right-hand side does) to avoid refactorizing each step.
When this solver is used, the matrix argument to `solveLinearPDE` is ignored.

[docstring: MUMPSSolver (src/solveVisualizePDE.jl, line 42)]
signature: struct MUMPSSolver <: AbstractLinearSolver end

    MUMPSSolver()

Dispatch to the optional MUMPS backend. Requires `import MUMPS` before loading
JFVTool; otherwise an informative error is raised.
