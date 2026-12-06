# Automatic Differentiation

ClimaTimeSteppers is fully compatible with
[ForwardDiff.jl](https://github.com/JuliaDiff/ForwardDiff.jl). Dual numbers
propagate correctly through all solver families — explicit RK, IMEX ARK,
and Rosenbrock — enabling differentiation of the ODE solution with respect
to initial conditions or parameters.

## Differentiating with respect to a parameter

Consider the decay ODE ``du/dt = -\lambda u`` with exact solution
``u(T) = u_0 e^{-\lambda T}``. We can compute ``du/d\lambda`` at
``\lambda = 1`` by wrapping the solve in a function:

[code block removed]

The key requirement: when differentiating with respect to a variable, all
quantities derived from it (`u0`, `tspan`, `dt`, `jac_prototype`) must be
constructed with matching type (e.g. `one(λ)` instead of `1.0`) so that
ForwardDiff's dual numbers are not accidentally clipped by the solver.

## IMEX methods

Implicit solvers work the same way. The Jacobian prototype must also be
typed to match:

[code block removed]

## Rosenbrock methods

Rosenbrock solvers use a direct linear solve (`lu` factorization) instead of
Newton iteration, and dual numbers propagate through this path as well:

[code block removed]

## Tips

- **Type your allocations**: use `zeros(typeof(λ), n, n)` for `jac_prototype`,
  `[one(λ)]` for `u0`, and `oftype(λ, 0.1)` for `dt`.
- **Construct a fresh `ODEProblem` each iteration** if you call `solve` in a
  loop — the integrator mutates `u0` in place.
- **Rosenbrock methods** work as shown above — the `lu` factorization and
  `ldiv!` both handle dual-valued matrices and right-hand sides.
