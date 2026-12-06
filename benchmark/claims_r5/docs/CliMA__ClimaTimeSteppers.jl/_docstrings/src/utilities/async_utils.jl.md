# Docstrings from src/utilities/async_utils.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: maybe_update_jacobian! (src/utilities/async_utils.jl, line 11)]
signature: function maybe_update_jacobian!(

    maybe_update_jacobian!(T_imp!, newtons_method, cache, u, p, t, dt, γ, alg)

Synchronously update the Jacobian (Wfact) at the start of a timestep when the
`NewTimeStep` signal fires.  No-op when `T_imp!`, `newtons_method`, or the
Jacobian buffer is `nothing`, or when the update policy says no update is due.

[docstring: val_to_int (src/utilities/async_utils.jl, line 38)]
signature: @inline val_to_int(::Val{N}) where {N}

    val_to_int(::Val{N}) -> N

Return the static integer `N` from a `Val{N}` wrapper.

[docstring: step_stages! (src/utilities/async_utils.jl, line 55)]
signature: function step_stages!(integrator, cache, v_s)

    step_stages!(integrator, cache, v_s)

Update the Jacobian and run all stages for one timestep.

# Optimization opportunity (GPU)

For ESDIRK methods (`a_imp[1, 1] == 0`) the Jacobian is not consumed until
stage 2.  On GPU backends with multiple compute streams the Jacobian assembly
(`Wfact`) could therefore be launched on a secondary stream in parallel with
stage 1, then synchronized before stage 2 begins.  This is not currently
implemented because profiling showed negligible benefit for the Jacobian sizes
used in ClimaAtmos, but the structure here (update, then stages) is arranged
so that such an overlap can be added without changing the call sites.
