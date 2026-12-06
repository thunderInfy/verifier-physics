# Docstrings from src/Solve/Solve_2_lagged_terms.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: LaggedTerms (src/Solve/Solve_2_lagged_terms.jl, line 17)]
signature: struct LaggedTerms{A,C,H,E,L,F}

    LaggedTerms(eqn, fields; evaluate=nothing, levels=())
    extrapolate_lagged!(lagged::LaggedTerms, time, [dt,] config)

Explicitly treated (lagged) fields of a transient solver, such as the convecting face flux, the
effective viscosity and the velocity gradient, which the solver recomputes later in each step.
A `lag => field` pair is a lagged copy of a transported field. Called once at the start of each
step, `extrapolate_lagged!` sets them to the time level the time scheme of `eqn` integrates at:
Euler keeps their values from the end of the previous step; Crank-Nicolson extrapolates them to
tⁿ⁺¹ from the two previous steps, with weights from the time-step history, after `evaluate()`
has set them from the initial state on the first step. `levels` lists `(eqn, field, rho)` of
equations whose Time term takes its old level at the start of the step, before the solver
changes `rho` (such as a pressure equation with ψ updated by the energy equation).
