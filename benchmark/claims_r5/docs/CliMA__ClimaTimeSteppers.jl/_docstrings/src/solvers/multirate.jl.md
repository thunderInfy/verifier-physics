# Docstrings from src/solvers/multirate.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: Multirate (src/solvers/multirate.jl, line 31)]
signature: struct Multirate{F, S} <: TimeSteppingAlgorithm

    Multirate(fast, slow)

A multirate Runge-Kutta scheme that pairs a slow (outer) algorithm with a
fast (inner) algorithm. The problem must be a [`SplitODEProblem`](@ref) where
`f1` is the fast tendency and `f2` is the slow tendency.

# Arguments
- `fast`: inner algorithm (e.g. `LSRK54CarpenterKennedy()`)
- `slow`: outer algorithm — must be one of:
  - [`LowStorageRungeKutta2N`](@ref)
  - [`MultirateInfinitesimalStep`](@ref)
  - [`WickerSkamarockRungeKutta`](@ref)

Pass `fast_dt` as a keyword argument to [`init`](@ref) or [`solve`](@ref)
to set the inner timestep.

# Example
```julia
using ClimaTimeSteppers
import ClimaTimeSteppers as CTS

prob = CTS.SplitODEProblem(f_fast, f_slow, u0, tspan, p)
alg  = Multirate(LSRK54CarpenterKennedy(), MIS3C())
sol  = CTS.solve(prob, alg; dt = 0.1, fast_dt = 0.01)
```

[docstring: MultirateCache (src/solvers/multirate.jl, line 49)]
signature: struct MultirateCache{OC, II}

    MultirateCache{OC, II}

Pre-allocated workspace for a [`Multirate`](@ref) method.

# Fields
- `outercache`: cache for the slow (outer) algorithm `alg.slow`, advancing the
  slow tendency `f2`.
- `innerinteg`: a full sub-integrator for the fast (inner) algorithm `alg.fast`,
  advancing the fast tendency `f1` (wrapped in an [`OffsetODEFunction`](@ref)
  carrying the slow forcing) over the inner timestep `fast_dt`.

[docstring: cts_remake (src/solvers/multirate.jl, line 59)]
signature: function cts_remake(prob::ODEProblem; f)

    cts_remake(prob::ODEProblem; f)

Remake an ODE problem with a new function `f`.
