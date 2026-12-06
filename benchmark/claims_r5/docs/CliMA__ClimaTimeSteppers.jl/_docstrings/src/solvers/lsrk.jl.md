# Docstrings from src/solvers/lsrk.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: LowStorageRungeKutta2N (src/solvers/lsrk.jl, line 15)]
signature: abstract type LowStorageRungeKutta2N <: TimeSteppingAlgorithm end

    LowStorageRungeKutta2N <: TimeSteppingAlgorithm

Low-storage Runge-Kutta methods that need only **two** state-sized arrays
(the ``2N`` family). The ODE function must support the incrementing call form
`f(du, u, p, t, α, β)` (see [`IncrementingODEFunction`](@ref)).

# Implementations
- [`LSRKEulerMethod`](@ref) — forward Euler (1 stage, order 1; for debugging)
- [`LSRK54CarpenterKennedy`](@ref) — 5 stages, order 4
- [`LSRK144NiegemannDiehlBusch`](@ref) — 14 stages, order 4 (wide stability region)

[docstring: LowStorageRungeKutta2NTableau (src/solvers/lsrk.jl, line 28)]
signature: struct LowStorageRungeKutta2NTableau{T <: NTuple}

    LowStorageRungeKutta2NTableau{T}

Storage for the tableau of a [`LowStorageRungeKutta2N`](@ref) algorithm.

# Fields
- `A`: coefficient vector for RHS scaling (length `s`).
- `B`: coefficient vector for accumulation scaling (length `s`).
- `C`: coefficient vector for time scaling (length `s`).

[docstring: LowStorageRungeKutta2NIncCache (src/solvers/lsrk.jl, line 44)]
signature: struct LowStorageRungeKutta2NIncCache{T <: LowStorageRungeKutta2NTableau, A}

    LowStorageRungeKutta2NIncCache{T, A}

Pre-allocated workspace for a [`LowStorageRungeKutta2N`](@ref) method.

# Fields
- `tableau`: the [`LowStorageRungeKutta2NTableau`](@ref).
- `du`: the single accumulated increment kept by the 2N low-storage scheme.

[docstring: LSRK54CarpenterKennedy (src/solvers/lsrk.jl, line 115)]
signature: struct LSRK54CarpenterKennedy <: LowStorageRungeKutta2N end

    LSRK54CarpenterKennedy()

The 4th-order, 5-stage [`LowStorageRungeKutta2N`](@ref) scheme from Solution
3 of [CK1994](@cite).

[docstring: LSRK144NiegemannDiehlBusch (src/solvers/lsrk.jl, line 151)]
signature: struct LSRK144NiegemannDiehlBusch <: LowStorageRungeKutta2N end

    LSRK144NiegemannDiehlBusch()

The 4th-order, 14-stage [`LowStorageRungeKutta2N`](@ref) scheme of
[NDB2012](@cite) with optimized stability region.

[docstring: LSRKEulerMethod (src/solvers/lsrk.jl, line 216)]
signature: struct LSRKEulerMethod <: LowStorageRungeKutta2N end

    LSRKEulerMethod()

An implementation of explicit Euler method using [`LowStorageRungeKutta2N`](@ref) infrastructure.
This is mainly for debugging.
