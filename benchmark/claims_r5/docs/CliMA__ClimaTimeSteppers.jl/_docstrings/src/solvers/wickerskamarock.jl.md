# Docstrings from src/solvers/wickerskamarock.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: WickerSkamarockRungeKutta (src/solvers/wickerskamarock.jl, line 15)]
signature: abstract type WickerSkamarockRungeKutta <: TimeSteppingAlgorithm end

    WickerSkamarockRungeKutta <: TimeSteppingAlgorithm

Class of multirate algorithms developed in [WS1998](@cite) and [WS2002](@cite),
which can be used as slow methods in [`Multirate`](@ref).

These require two additional copies of the state vector ``u``.

Available implementations are:
- [`WSRK2`](@ref)
- [`WSRK3`](@ref)

[docstring: WickerSkamarockRungeKuttaTableau (src/solvers/wickerskamarock.jl, line 25)]
signature: struct WickerSkamarockRungeKuttaTableau{T <: NTuple}

    WickerSkamarockRungeKuttaTableau{T}

Storage for the tableau of a [`WickerSkamarockRungeKutta`](@ref) algorithm.

# Fields
- `c`: time-scaling coefficient vector (length `s`).

[docstring: WickerSkamarockRungeKuttaCache (src/solvers/wickerskamarock.jl, line 40)]
signature: struct WickerSkamarockRungeKuttaCache{T <: WickerSkamarockRungeKuttaTableau, A}

    WickerSkamarockRungeKuttaCache{T, A}

Pre-allocated workspace for a [`WickerSkamarockRungeKutta`](@ref) method.

# Fields
- `tableau`: the [`WickerSkamarockRungeKuttaTableau`](@ref).
- `U`: preallocated space for the stage state.
- `F`: preallocated space for the slow tendency at each stage.

[docstring: WSRK2 (src/solvers/wickerskamarock.jl, line 98)]
signature: struct WSRK2 <: WickerSkamarockRungeKutta end

    WSRK2()

The 2 stage, 2nd order RK2 scheme of [WS1998](@cite).

[docstring: WSRK3 (src/solvers/wickerskamarock.jl, line 106)]
signature: struct WSRK3 <: WickerSkamarockRungeKutta end

    WSRK3()

The 3 stage, 2nd order (3rd order for linear problems) RK3 scheme of [WS2002](@cite).
