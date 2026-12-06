# Docstrings from src/callbacks_step/steady_state.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: SteadyStateCallback (src/callbacks_step/steady_state.jl, line 14)]
signature: struct SteadyStateCallback{RealT <: Real}

    SteadyStateCallback(; abstol=1.0e-8, reltol=1.0e-6)

Terminates the integration when the [`residual_steady_state(du, equations)`](@ref)
falls below the threshold specified by `abstol, reltol`.
