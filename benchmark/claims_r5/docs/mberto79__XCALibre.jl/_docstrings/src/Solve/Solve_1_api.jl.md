# Docstrings from src/Solve/Solve_1_api.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: SolverSetup (src/Solve/Solve_1_api.jl, line 79)]
signature: SolverSetup(;

    SolverSetup(; 
            # required keyword arguments 

            solver::S, 
            preconditioner::PT, 
            convergence, 
            relax,

            # optional keyword arguments

            float_type=Float64,
            smoother=nothing,
            limit=nothing,
            itmax::Integer=1000, 
            atol=(eps(float_type))^0.9,
            rtol=float_type(1e-1),
            precision=FullPrecision()

        ) where {S,PT<:PreconditionerType} = begin

            return SolverSetup(kwargs...)  
    end

This function is used to provide solver settings that will be used internally in XCALibre.jl. It returns a `SolverSetup` object with solver settings that are used internally by the flow solvers. 

# Input arguments

- `solver`: the outer iteration, one of `Cg()`, `Cgs()`, `Bicgstab()`, `Gmres()` (Krylov.jl, re-exported in XCALibre.jl) or `Richardson()` (with `AMG` only). `Gmres()` restarts every 30 iterations.
- `preconditioner`: the method, e.g. `Jacobi()`, `DILU()`, `AMG(coarsening=SmoothAggregation())`, `BoomerAMG()`. Where a preconditioner is not available (e.g. `DILU` on a distributed mesh) a named substitute runs with a one-time warning; see the preconditioners section of the numerical setup page
- `convergence`: residual target for this field that stops the outer (e.g. SIMPLE) iteration; it does not control the linear solver, which stops on `atol`, `rtol` and `itmax`. The residual, `Σ|b - Ax| / Σ|Aᵢᵢxᵢ|`, is taken on the field before the linear solve, so it does not depend on the solver settings.
- `relax`: specifies the relaxation factor to be used e.g. set to 1 for no relaxation
- `smoother`: specifies smoothing method to be applied before discretisation. `JacobiSmoother`: is currently the only choice (defaults to `nothing`)
- `limit`: used in some solvers to bound the solution within these limits e.g. (min, max). It defaults to `nothing`
- `itmax`: maximum number of iterations in a single solver pass (defaults to 1000). Also applies to PETSc solves.
- `atol`: absolute tolerance of the linear solve, in the field's units (defaults to eps(float_type)^0.9).
- `rtol`: relative tolerance of the linear solve (defaults to 1e-1). Every solver, preconditioner, precision and backend (including AMG and PETSc) stops when ‖D⁻¹(b - Ax)‖₂ ≤ `atol` + `rtol`·‖D⁻¹(b - Ax₀)‖₂, D = |diag(A)|: the size of a Jacobi correction, with `rtol` relative to that of the initial guess x₀ (the current field values), not to ‖b‖.
- `float_type`: specifies the floating point type to be used by the solver. It is also used to estimate the absolute tolerance for the solver (defaults to `Float64`)
- `precision`: precision of the linear solve, `FullPrecision()` (default), [`MixedF32`](@ref)`()` or [`MixedF16`](@ref)`()`.

[docstring: AdaptiveTimeStepping (src/Solve/Solve_1_api.jl, line 165)]
signature: AdaptiveTimeStepping(;

    AdaptiveTimeStepping(; 
        # keyword arguments

        dt,
        maxCo=0.75,
        maxAlphaCo=0.5,
        minShrink=0.1,
        maxGrow=1.2
    )

Constructs an `AdaptiveTimeStepping` object used to control automatic time-step adjustment
based on the Courant number.

Pass it to `Runtime` as `time_step` to enable adaptive time stepping in transient simulations.
A number passed as `time_step` instead gives a fixed time step.

# Input arguments

- `dt::AbstractFloat`: initial time step (required). On restart, the time step saved with the
  restart data is used instead.
- `maxCo::AbstractFloat`: target maximum Courant number. The time step will be adjusted
  such that the computed Courant number approaches this value.
- `maxAlphaCo::AbstractFloat`: target maximum Alpha Courant number. The time step will be adjusted
  such that the computed Courant number approaches this value.
- `minShrink::AbstractFloat`: lower bound on the multiplicative factor applied to the
  current time step. Prevents excessively large reductions in a single update. Not applied
  by the explicit density-based solver (`Fluid{SupersonicFlow}`), whose step never exceeds the CFL limit.
- `maxGrow::AbstractFloat`: upper bound on the multiplicative factor applied to the
  current time step. Prevents excessive time-step growth.

[docstring: LocalTimeStepping (src/Solve/Solve_1_api.jl, line 197)]
signature: struct LocalTimeStepping{F<:AbstractFloat,I<:Integer,R<:Union{MinDt,MeanDt,MaxDt}} <: AbstractTimeStepping

    LocalTimeStepping(; maxCo=1.0, startCo=maxCo, ramp=0, turbulence_dt=:min)

Local (per-cell) pseudo-time stepping for the explicit density-based solver
(`Fluid{SupersonicFlow}`, `godunov!`). Pass it to `Runtime` as `time_step` to converge
steady problems faster: every cell advances with its own time step
`dt_i = CFL / (0.5 Σ_f (|U_i·n_f| + a_i) A_f / V_i + ν_eff Σ_f A_f² / V_i²)`, so the result of a
converged run does not depend on `dt` and the iterations are not a time history. It combines with
`FEuler()`, `RK2()` and the multistage schemes `RK3()`, `RK4()`, `RK5()`.

# Input arguments

- `maxCo::AbstractFloat`: Courant number of the cells (final value of the ramp).
- `startCo::AbstractFloat`: Courant number of the first iteration.
- `ramp::Integer`: number of iterations over which the Courant number grows linearly from
  `startCo` to `maxCo` (`0` = no ramp). Useful to start from a uniform field.
- `turbulence_dt::Symbol`: the implicit turbulence equations take one time step, the `:min` (default), `:mean` or `:max` of the cell time steps of the iteration.

[docstring: Runtime (src/Solve/Solve_1_api.jl, line 248)]
signature: function Runtime(; iterations::I, write_interval::I, time_step, adaptive=nothing) where I<:Integer

    Runtime(; iterations::Integer, write_interval::Integer, time_step)

This is a convenience function to set the top-level runtime information. The inputs are all keyword arguments and provide basic information to flow solvers just before running a simulation.

# Input arguments

- `iterations::Integer`: specifies the number of iterations in a simulation run.
- `write_interval::Integer`: defines how often simulation results are written to file (on the current working directory). The interval is currently based on number of iterations. Set to `-1` to run without writing results to file.
- `time_step`: how the simulation advances in time:
  - an `Integer` for steady simulations, where it is simply an iteration counter (use `1`);
  - a number for a fixed time step in transient simulations;
  - `AdaptiveTimeStepping(dt=..., maxCo=...)` to adjust the time step from the Courant number in transient simulations;
  - `LocalTimeStepping(...)` for local pseudo-time stepping with the density-based solver (`Fluid{SupersonicFlow}`).

# Examples

```julia
runtime = Runtime(iterations=2000, time_step=1, write_interval=2000)       # steady
runtime = Runtime(iterations=1000, time_step=1e-3, write_interval=100)     # fixed time step
runtime = Runtime(iterations=1000, write_interval=100,
    time_step=AdaptiveTimeStepping(dt=1e-4, maxCo=0.75))                   # adaptive time step
```

[docstring: Schemes (src/Solve/Solve_1_api.jl, line 290)]
signature: @kwdef struct Schemes

    Schemes(;
        # keyword arguments and their default values
        time=SteadyState,
        divergence=Linear, 
        laplacian=Linear, 
        gradient=Gauss,
        limiter=nothing) = begin

        # Returns Schemes struct used to configure discretisation

        Schemes(
            time=time,
            divergence=divergence,
            laplacian=laplacian,
            gradient=gradient,
            limiter=limiter
        )   
    end

The `Schemes` struct is used at the top-level API to help users define discretisation schemes for every field solved.

# Inputs

- `time`: is used to set the time schemes (default is `SteadyState`)
- `divergence`: is used to set the divergence scheme (default is `Linear`) 
- `laplacian`: is used to set the laplacian scheme (default is `Linear`)
- `gradient`:  is used to set the gradient scheme (default is `Gauss`)
- `limiter`: is used to specify if gradient limiters should be used, currently supported limiters include `CellBased`, `Venkatakrishnan`, `FaceBased` and `MFaceBased` (default is `nothing`)
