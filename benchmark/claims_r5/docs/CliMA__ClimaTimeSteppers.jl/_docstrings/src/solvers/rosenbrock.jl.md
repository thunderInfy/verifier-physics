# Docstrings from src/solvers/rosenbrock.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: RosenbrockTableau (src/solvers/rosenbrock.jl, line 29)]
signature: struct RosenbrockTableau{N, SM <: SMatrix{N, N}, SM1 <: SMatrix{N, 1}}

    RosenbrockTableau{N}

Tableau for an `N`-stage Rosenbrock method. Stores the transformed coefficients
``A = α Γ^{-1}``, ``C = \\mathrm{diag}(Γ^{-1}) - Γ^{-1}``, and
``m = b Γ^{-1}`` used in the actual computation, along with the original
``α`` and ``Γ``.

See the [Rosenbrock algorithm formulation](@ref rosenbrock-methods) for details.

!!! note
    The diagonal of `Γ` must be constant (all `Γ[i, i]` equal): the stepper uses
    a single `dtγ = dt * Γ[1, 1]` for every stage. The constructor asserts this.

# Fields
- `A`: transformed coefficient matrix ``A = α Γ^{-1}``.
- `α`: original time-dependent coefficient matrix.
- `C`: stepping matrix ``C = \\mathrm{diag}(Γ^{-1}) - Γ^{-1}``.
- `Γ`: substage contribution matrix.
- `m`: weight vector ``m = b Γ^{-1}``, used to compute the increments `k`.

[docstring: RosenbrockAlgorithm (src/solvers/rosenbrock.jl, line 75)]
signature: struct RosenbrockAlgorithm{T <: RosenbrockTableau} <:

    RosenbrockAlgorithm(name::RosenbrockAlgorithmName)
    RosenbrockAlgorithm(tableau::RosenbrockTableau)

A Rosenbrock-type ODE algorithm. The implicit system at each stage is a single
linear solve (no Newton iteration), making Rosenbrock methods cheaper per step
than fully implicit IMEX methods when updating the Jacobian is inexpensive.

The preferred constructor takes an algorithm name (e.g. [`SSPKnoth`](@ref)); a
raw [`RosenbrockTableau`](@ref) may also be passed.

# Example
```julia
alg = RosenbrockAlgorithm(SSPKnoth())
```

[docstring: RosenbrockCache (src/solvers/rosenbrock.jl, line 101)]
signature: struct RosenbrockCache{Nstages, A, WT}

    RosenbrockCache{Nstages, A, WT}

Pre-allocated workspace for a Rosenbrock-type method.

`Nstages` is the number of stages, `A` is the type of the evolved state
(e.g., a `ClimaCore.FieldVector`), and `WT` is the type of the Jacobian
operator (`Wfact`).

# Fields
- `U`: preallocated space for the stage state.
- `fU`: preallocated space for the total tendency.
- `fU_imp`: preallocated space for the implicit tendency.
- `fU_exp`: preallocated space for the explicit tendency.
- `fU_lim`: preallocated space for the limited tendency.
- `k`: stage increments (one per stage).
- `W`: preallocated Jacobian operator ``W = dtγ\\, J - I``.
- `∂Y∂t`: preallocated space for the explicit time derivative.

[docstring: step_u! (src/solvers/rosenbrock.jl, line 154)]
signature: function step_u!(int, cache::RosenbrockCache{Nstages}) where {Nstages}

    step_u!(int, cache::RosenbrockCache{Nstages})

Take one step with the Rosenbrock method using the given `cache`.

!!! note
    The `tgrad` correction accounts only for the explicit time dependence of the
    *implicit* tendency `T_imp!` (`tgrad` lives on the [`ODEFunction`](@ref)
    wrapping `T_imp!`). Explicit time dependence of `T_exp!` is not included.

Some choices are being made here. Most of these are empirically motivated and should be
revisited on different problems.
- We do not update dtγ across stages
- We apply DSS to the sum of the explicit and implicit tendency at all the stages but the last
- We apply DSS to incremented state (ie, after the final stage is applied)

[docstring: SSPKnoth (src/solvers/rosenbrock.jl, line 277)]
signature: struct SSPKnoth <: RosenbrockAlgorithmName end

    SSPKnoth

A 3-stage, 2nd-order Rosenbrock method developed by Oswald Knoth.

Use with [`RosenbrockAlgorithm`](@ref):
```julia
import ClimaTimeSteppers as CTS
alg = CTS.RosenbrockAlgorithm(CTS.tableau(SSPKnoth()))
```
