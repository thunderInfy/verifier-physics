# Docstrings from src/solvers/explicit_tableaus.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: ExplicitTableau (src/solvers/explicit_tableaus.jl, line 22)]
signature: struct ExplicitTableau{A <: SPCO, B <: SPCO, C <: SPCO}

    ExplicitTableau(; a, [b], [c])

An explicit Butcher tableau. Usually constructed indirectly via an algorithm
name such as [`SSP33ShuOsher`](@ref).

# Keyword Arguments
- `a`: Butcher matrix (strictly lower triangular, required)
- `b`: weights (default: last row of `a`, i.e., first same as last, FSAL)
- `c`: abscissae (default: row sums of `a`)

# Fields
- `a`: Butcher matrix (size `s×s`).
- `b`: weight vector (length `s`).
- `c`: abscissa vector (length `s`).

[docstring: ExplicitAlgorithm (src/solvers/explicit_tableaus.jl, line 58)]
signature: ExplicitAlgorithm(tableau::ExplicitTableau, constraint = Unconstrained()) =

    ExplicitAlgorithm(name, [constraint])
    ExplicitAlgorithm(tableau, [constraint])

An explicit Runge-Kutta algorithm. Shorthand for an [`IMEXAlgorithm`](@ref)
with identical explicit/implicit tableaux and no Newton solver.

# Arguments
- `name`: an algorithm name such as `SSP33ShuOsher()` or `RK4()`
- `constraint`: [`Unconstrained`](@ref) (default) or [`SSP`](@ref)

# Example
```julia
alg = ExplicitAlgorithm(SSP33ShuOsher())
```

[docstring: SSP22Heuns (src/solvers/explicit_tableaus.jl, line 90)]
signature: struct SSP22Heuns <: SSPRKAlgorithmName end

    SSP22Heuns

An SSPRK algorithm from [SO1988](@cite), with 2 stages and 2nd order accuracy.
Also called Heun's method ([Heun1900](@cite)).

[docstring: SSP33ShuOsher (src/solvers/explicit_tableaus.jl, line 103)]
signature: struct SSP33ShuOsher <: SSPRKAlgorithmName end

    SSP33ShuOsher

An SSPRK algorithm from [SO1988](@cite), with 3 stages and 3rd order accuracy.

[docstring: RK4 (src/solvers/explicit_tableaus.jl, line 121)]
signature: struct RK4 <: ERKAlgorithmName end

    RK4

The RK4 algorithm from [SM2003](@cite), a Runge-Kutta method with
4 stages and 4th order accuracy.
