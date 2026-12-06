# Docstrings from src/Discretise/Discretise_6_time_levels.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: time_level! (src/Discretise/Discretise_6_time_levels.jl, line 53)]
signature: time_level!(term, prev, rho_prev, time, config)

    time_level!(term, prev, rho_prev, time, config)

Returns the field the Time term reads as its old level when the equation is discretised at
`time`. A Crank-Nicolson term advances its stored levels on the first call of a new time and
returns its source field; other schemes return `prev`.

[docstring: TimeRate (src/Discretise/Discretise_6_time_levels.jl, line 92)]
signature: struct TimeRate{A,C}

    TimeRate(mesh)
    rate!(dst, rate, term, q, q0, time)

Rate dq/dt of an explicitly evaluated quantity (such as dp/dt in an energy equation), with the
scheme of the equation's Time term `term`: (q - qⁿ)/Δt, or under Crank-Nicolson
(1 + c)(q - qⁿ)/Δt - c (dq/dt)ⁿ, the rate of the step before being kept by `rate`.
