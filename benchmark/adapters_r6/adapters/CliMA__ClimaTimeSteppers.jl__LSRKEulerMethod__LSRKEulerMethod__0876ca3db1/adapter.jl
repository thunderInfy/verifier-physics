# Round 6 adapter (Julia). Read CONTRACT.md first.
#
# Function string (FUNCTION.txt, verbatim): LSRKEulerMethod
# Scheme string (SCHEME.txt, verbatim): LSRKEulerMethod
# Step site (path:line of the code that executes one step): src/solvers/lsrk.jl:56 (step_u!(int, cache::LowStorageRungeKutta2NIncCache); stage loop lines 61-66)
# Call path:
#   src/solvers/lsrk.jl:216  struct LSRKEulerMethod <: LowStorageRungeKutta2N
#   src/solvers/lsrk.jl:217  tableau(::LSRKEulerMethod, RT) -> LowStorageRungeKutta2NTableau
#   src/solvers/lsrk.jl:49   init_cache(prob, alg::LowStorageRungeKutta2N) builds LowStorageRungeKutta2NIncCache(tableau(alg, eltype(du)), du)
#   src/integrators.jl:236   init builds TimeStepperIntegrator with that cache (init_cache at :252)
#   src/integrators.jl:450   step_u!(integrator) -> step_u!(integrator, integrator.cache)
#   src/solvers/lsrk.jl:56   step_u!(int, cache::LowStorageRungeKutta2NIncCache): one step, u updated in place
# Non-forced choices (each also in resolution.json "choices"): coefficient type Rational{BigInt}; cache built as
#   in init_cache but with tableau(alg, COEF_TYPE); integrator built directly (as init does) and step_u!(int, cache)
#   called once; tspan (t, t + 1000h) (not consulted by step_u!); p = nothing; SHAPE (2,); RHS wrapped as
#   IncrementingODEFunction{true}.

import ClimaTimeSteppers as CTS

const CONTRACT = "state"
const SHAPE = (2,)

# lsrk.jl:217 writes the Euler tableau as integers RT(0), RT(1), RT(0).
const COEF_TYPE = Rational{BigInt}

function _construction_failed(e)
    nameof(typeof(e)) === :BudgetHit && rethrow(e)
    msg = first(split(sprint(showerror, e), '\n'))
    open(io -> println(io, msg), "adapter_construction_errors.txt", "a")
    error("AdapterConstructionFailed: " * msg)
end

function step(t, y, h, f)
    integ, cache = try
        alg = CTS.LSRKEulerMethod()
        # Incrementing form required by LowStorageRungeKutta2N (problems.jl:62-75, lsrk.jl:8):
        # du .= α .* f(u, p, t) .+ β .* du. This is the code's calling convention.
        rhs = CTS.IncrementingODEFunction{true}(
            (du, u, p, τ, α, β) -> (du .= α .* f(τ, u) .+ β .* du; nothing),
        )
        u0 = copy(y)
        t0, dt = promote(t, h)                      # as init does (integrators.jl:208)
        tf = t0 + 1000 * dt                         # end time far away; not consulted by step_u!
        prob = CTS.ODEProblem(rhs, u0, (t0, tf), nothing)
        # As init_cache (lsrk.jl:49-52), but with the tableau in COEF_TYPE instead of eltype(du).
        cache = CTS.LowStorageRungeKutta2NIncCache(CTS.tableau(alg, COEF_TYPE), zero(u0))
        sol = CTS.ODESolution(typeof(t0)[], typeof(u0)[], prob, alg)
        tstops = CTS.SortedQueue{typeof(t0)}((tf,), true)
        saveat = CTS.SortedQueue{typeof(t0)}((), true)
        integ = CTS.TimeStepperIntegrator(
            alg, u0, nothing, t0, dt, dt, false,
            tstops, (), saveat, nothing, 0, -1,
            CTS.CallbackSet(nothing), false, cache, sol, 1,
        )
        (integ, cache)
    catch e
        _construction_failed(e)
    end
    CTS.step_u!(integ, cache)
    return integ.u
end
