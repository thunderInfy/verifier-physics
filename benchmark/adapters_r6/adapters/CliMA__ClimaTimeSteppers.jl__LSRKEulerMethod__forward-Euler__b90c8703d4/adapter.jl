# Round 6 adapter (Julia). Read CONTRACT.md first.
#
# Function string (FUNCTION.txt, verbatim): LSRKEulerMethod
# Scheme string (SCHEME.txt, verbatim): forward Euler
# Step site: src/src/solvers/lsrk.jl:56 (step_u!(int, cache::LowStorageRungeKutta2NIncCache); stage loop lines 60-66)
# Call path:
#   src/src/solvers/lsrk.jl:216  struct LSRKEulerMethod <: LowStorageRungeKutta2N
#   src/src/solvers/lsrk.jl:217  tableau(::LSRKEulerMethod, RT): A=(0,), B=(1,), C=(0,)
#   src/src/solvers/lsrk.jl:49   init_cache(prob, alg::LowStorageRungeKutta2N) -> LowStorageRungeKutta2NIncCache(tableau(alg, eltype(du)), du)
#   src/src/integrators.jl:449   step_u!(integrator) -> step_u!(integrator, integrator.cache)
#   src/src/solvers/lsrk.jl:56   step_u!(int, cache::LowStorageRungeKutta2NIncCache): f(du,u,p,t+C*dt,1,A); u .+= (dt*B) .* du
# Non-forced choices: SHAPE (1,); COEF_TYPE Rational{BigInt}; end time t + 1000h; p = nothing;
#   integrator built directly (no init) so the tableau is built in COEF_TYPE; dtchangeable = false.

import ClimaTimeSteppers as CTS

const CONTRACT = "state"
const SHAPE = (1,)
const COEF_TYPE = Rational{BigInt}

function _construction_failed(e)
    nameof(typeof(e)) === :BudgetHit && rethrow(e)
    msg = first(split(sprint(showerror, e), '\n'))
    open(io -> println(io, msg), "adapter_construction_errors.txt", "a")
    error("AdapterConstructionFailed: " * msg)
end

function step(t, y, h, f)
    integ = try
        # Incrementing call form required by LowStorageRungeKutta2N (problems.jl:61-64):
        # du .= α .* f(u,p,t) .+ β .* du.
        f_inc = CTS.IncrementingODEFunction{true}(
            (du, u, p, τ, α, β) -> (du .= α .* f(τ, u) .+ β .* du; nothing),
        )
        u = copy(y)
        t0, tf, dt = promote(t, t + 1000 * h, h)
        prob = CTS.ODEProblem(f_inc, u, (t0, tf), nothing)
        alg = CTS.LSRKEulerMethod()
        # As init_cache (lsrk.jl:49-52), but the tableau in COEF_TYPE.
        cache = CTS.LowStorageRungeKutta2NIncCache(CTS.tableau(alg, COEF_TYPE), zero(u))
        tstops, saveat = CTS.tstops_and_saveat_queues(t0, tf, ())
        sol = CTS.ODESolution(typeof(t0)[], typeof(u)[], prob, alg)
        CTS.TimeStepperIntegrator(
            alg, u, nothing, t0, dt, dt, false,
            tstops, (), saveat, nothing, 0, -1,
            CTS.CallbackSet(nothing), false, cache, sol, 1,
        )
    catch e
        _construction_failed(e)
    end
    CTS.step_u!(integ, integ.cache)
    return integ.u
end
