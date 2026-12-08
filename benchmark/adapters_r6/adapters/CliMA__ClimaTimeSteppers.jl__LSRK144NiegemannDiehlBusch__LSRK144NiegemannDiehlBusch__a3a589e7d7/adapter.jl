# Round 6 adapter (Julia). Read CONTRACT.md first.
#
# Function string (FUNCTION.txt, verbatim): LSRK144NiegemannDiehlBusch
# Scheme string (SCHEME.txt, verbatim): LSRK144NiegemannDiehlBusch
# Step site: src/src/solvers/lsrk.jl:56 (step_u!(int, cache::LowStorageRungeKutta2NIncCache), stage loop lines 61-66)
# Call path:
#   src/src/solvers/lsrk.jl:151  struct LSRK144NiegemannDiehlBusch <: LowStorageRungeKutta2N
#   src/src/solvers/lsrk.jl:153  tableau(::LSRK144NiegemannDiehlBusch, RT) -> LowStorageRungeKutta2NTableau
#   src/src/solvers/lsrk.jl:49   init_cache(prob, alg::LowStorageRungeKutta2N) builds LowStorageRungeKutta2NIncCache(tableau(alg, eltype(du)), du)
#   src/src/integrators.jl:449   step_u!(integrator) -> step_u!(integrator, integrator.cache)
#   src/src/solvers/lsrk.jl:56   step_u!(int, cache::LowStorageRungeKutta2NIncCache): one step
# Non-forced choices: SHAPE (1,); COEF_TYPE Float64; cache built as init_cache does but with the tableau in COEF_TYPE;
#   integrator passed as a NamedTuple with the fields step_u! reads (u, p, t, dt, sol.prob.f); p = nothing;
#   tspan end t + h (never read by step_u!); f wrapped as IncrementingODEFunction{true}.

import ClimaTimeSteppers
const CTS = ClimaTimeSteppers

const CONTRACT = "state"
const SHAPE = (1,)
const COEF_TYPE = Float64

function _construction_failed(e)
    nameof(typeof(e)) === :BudgetHit && rethrow(e)
    msg = first(split(sprint(showerror, e), '\n'))
    open(io -> println(io, msg), "adapter_construction_errors.txt", "a")
    error("AdapterConstructionFailed: " * msg)
end

function step(t, y, h, f)
    int, cache = try
        u = copy(y)
        # Calling convention required by LowStorageRungeKutta2N (problems.jl:64-67):
        # f(du, u, p, t, α, β) computes du .= α .* f(u, p, t) .+ β .* du
        finc = CTS.IncrementingODEFunction{true}(
            (du, uu, p, s, α, β) -> (du .= α .* f(s, uu) .+ β .* du; nothing),
        )
        prob = CTS.ODEProblem(finc, u, (t, t + h), nothing)
        alg = CTS.LSRK144NiegemannDiehlBusch()
        # As init_cache (lsrk.jl:49-52), but with the tableau in COEF_TYPE instead of eltype(du)
        c = CTS.LowStorageRungeKutta2NIncCache(CTS.tableau(alg, COEF_TYPE), zero(prob.u0))
        sol = CTS.ODESolution(typeof(t)[], typeof(u)[], prob, alg)
        i = (; u = u, p = nothing, t = t, dt = h, sol = sol)
        (i, c)
    catch e
        _construction_failed(e)
    end
    CTS.step_u!(int, cache)   # one step: all 14 stages, u updated in place
    return int.u
end
