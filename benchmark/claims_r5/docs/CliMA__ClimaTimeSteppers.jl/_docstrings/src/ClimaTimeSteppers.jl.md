# Docstrings from src/ClimaTimeSteppers.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: module (src/ClimaTimeSteppers.jl, line 35)]
signature: module ClimaTimeSteppers

    ClimaTimeSteppers

ODE solvers for climate model time-stepping. Designed for distributed and GPU
computation with minimal memory footprint.

# Core workflow

```julia
import ClimaTimeSteppers as CTS

# Define tendency functions and Jacobian (W = dtγ J - I) for the implicit part
T_imp = CTS.ODEFunction(T_imp!; jac_prototype = W, Wfact = Wfact!)
f    = CTS.ClimaODEFunction(; T_exp! = T_exp!, T_imp! = T_imp)
prob = CTS.ODEProblem(f, u0, tspan, p)
alg  = IMEXAlgorithm(ARS343(), NewtonsMethod(; max_iters = 2))
sol  = CTS.solve(prob, alg; dt = 0.01)
```

Or step-by-step:

```julia
integrator = CTS.init(prob, alg; dt = 0.01)
CTS.step!(integrator)        # one step
CTS.solve!(integrator)       # run to completion
```

# Key types
- [`ODEProblem`](@ref): problem definition (function, initial state, time span, parameters)
- [`ClimaODEFunction`](@ref): tendency container for IMEX / Rosenbrock solvers
- [`TimeSteppingAlgorithm`](@ref): abstract supertype for all algorithms
- [`TimeStepperIntegrator`](@ref): mutable integrator state
- [`ODESolution`](@ref): solution container with saved time points and states

[docstring: TimeSteppingAlgorithm (src/ClimaTimeSteppers.jl, line 70)]
signature: abstract type TimeSteppingAlgorithm end

    TimeSteppingAlgorithm

Abstract supertype for all ODE algorithms in ClimaTimeSteppers.

Concrete subtypes include [`IMEXAlgorithm`](@ref),
[`LowStorageRungeKutta2N`](@ref), [`Multirate`](@ref), and
[`RosenbrockAlgorithm`](@ref).

[docstring: AbstractAlgorithmName (src/ClimaTimeSteppers.jl, line 82)]
signature: abstract type AbstractAlgorithmName end

    AbstractAlgorithmName

Abstract supertype for algorithm name tags that identify a specific Butcher
tableau or Rosenbrock coefficient set.

Subtypes include `IMEXARKAlgorithmName` (IMEX ARK tableaux, e.g. [`ARS343`](@ref)),
`ERKAlgorithmName` (explicit RK tableaux, e.g. [`RK4`](@ref)), and
`RosenbrockAlgorithmName` (Rosenbrock tableaux, e.g. [`SSPKnoth`](@ref)).

[docstring: tableau (src/ClimaTimeSteppers.jl, line 97)]
signature: function tableau end

    tableau(name::AbstractAlgorithmName)
    tableau(name, eltype)

Return the tableau associated with the algorithm `name`: a Butcher tableau for
IMEX-ARK and explicit-RK names, a Rosenbrock tableau for `SSPKnoth`, or the
family-specific tableau for the low-storage, multirate-infinitesimal-step, and
Wicker-Skamarock methods. Those last three families additionally take an
element type, `tableau(name, eltype)`, used to convert their coefficients.

(The IMEX-ARK and explicit-RK methods are defined in `solvers/imex_tableaus.jl`
and `solvers/explicit_tableaus.jl`, where the name types are declared.)

[docstring: AbstractAlgorithmConstraint (src/ClimaTimeSteppers.jl, line 111)]
signature: abstract type AbstractAlgorithmConstraint end

    AbstractAlgorithmConstraint

A mechanism for constraining which operations can be performed by an algorithm
for solving ODEs.

For example, an unconstrained algorithm might compute a Runge-Kutta stage by
taking linear combinations of tendencies; i.e., by adding quantities of the form
`dt * tendency(state)`. On the other hand, a "strong stability preserving"
algorithm can only take linear combinations of "incremented states"; i.e., it
only adds quantities of the form `state + dt * coefficient * tendency(state)`.

[docstring: Unconstrained (src/ClimaTimeSteppers.jl, line 118)]
signature: struct Unconstrained <: AbstractAlgorithmConstraint end

    Unconstrained

Indicates that an algorithm may perform any supported operations.

[docstring: SSP (src/ClimaTimeSteppers.jl, line 130)]
signature: struct SSP <: AbstractAlgorithmConstraint end

    SSP

Indicates that an algorithm must be "strong stability preserving", which makes
it easier to guarantee that the algorithm will preserve monotonicity properties
satisfied by the initial state. For example, this ensures that the algorithm
will be able to use limiters in a mathematically consistent way.

[docstring: DiscreteCallback (src/ClimaTimeSteppers.jl, line 147)]
signature: struct DiscreteCallback{C, A, I, F}

    DiscreteCallback(condition, affect!; initialize, finalize)

A callback checked after each integrator step.

# Arguments
- `condition`: function `(u, t, integrator) -> Bool`
- `affect!`: function `(integrator) -> nothing`, called when `condition` returns `true`

# Keyword Arguments
- `initialize`: function `(cb, u, t, integrator)` called at integrator startup
- `finalize`: function `(cb, u, t, integrator)` called when [`solve!`](@ref) finishes

See also [`CallbackSet`](@ref), [`ClimaTimeSteppers.Callbacks`](@ref).

[docstring: CallbackSet (src/ClimaTimeSteppers.jl, line 167)]
signature: struct CallbackSet{DC <: Tuple}

    CallbackSet(callbacks...)

A collection of [`DiscreteCallback`](@ref)s applied after each step.
Accepts `nothing`, individual `DiscreteCallback`s, or nested `CallbackSet`s.
