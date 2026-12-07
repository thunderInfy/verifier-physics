# Round 5 adapter (Julia). Read CONTRACT.md first.
#
# Function string (FUNCTION.txt, verbatim): LSRK144NiegemannDiehlBusch
# Step site (path:line of the code that executes one step): src/solvers/lsrk.jl:56 (step_u! for LowStorageRungeKutta2NIncCache, stage loop lsrk.jl:61-66)
# Call path, one line per hop from the function string to the step site, each with path:line:
#   src/solvers/lsrk.jl:151  struct LSRK144NiegemannDiehlBusch <: LowStorageRungeKutta2N
#   src/solvers/lsrk.jl:153  tableau(::LSRK144NiegemannDiehlBusch, RT)
#   src/solvers/lsrk.jl:49   init_cache(prob, ::LowStorageRungeKutta2N)
#   src/integrators.jl:189   init(prob, alg; dt, ...) builds the integrator
#   src/integrators.jl:372   step!(integrator) -> __step!(integrator) (integrators.jl:381)
#   src/integrators.jl:417   __step!: dt = tdir * _dt when dtchangeable = false (integrators.jl:423-426), calls step_u! (integrators.jl:427)
#   src/integrators.jl:449   step_u!(integrator) -> step_u!(integrator, integrator.cache) (integrators.jl:450)
#   src/solvers/lsrk.jl:56   step_u!(int, ::LowStorageRungeKutta2NIncCache): 14-stage 2N loop
# Non-forced choices (each also in resolution.json "choices"):
#   SHAPE = (1,) (step_u! updates u in place with .+=, so the state must be a mutable array)
#   tspan = (t, t + 10h), dtchangeable = false, save = false, p = nothing, u0 = copy(y)
#   RHS wrapped as IncrementingODEFunction{true} implementing du .= α .* f(t,u) .+ β .* du (the code's required call form, problems.jl:64-66)

import ClimaTimeSteppers as CTS

const CONTRACT = "state"
const SHAPE = (1,)

function _construction_failed(e)
    nameof(typeof(e)) === :BudgetHit && rethrow(e)
    msg = first(split(sprint(showerror, e), '\n'))
    open(io -> println(io, msg), "adapter_construction_errors.txt", "a")
    error("AdapterConstructionFailed: " * msg)
end

function step(t, y, h, f)
    integ = try
        # Incrementing call form required by LowStorageRungeKutta2N (problems.jl:64-66, lsrk.jl:64):
        # du .= α .* f(u, p, t) .+ β .* du
        rhs! = (du, u, p, s, α, β) -> (du .= α .* f(s, u) .+ β .* du; nothing)
        ff = CTS.IncrementingODEFunction{true}(rhs!)
        u0 = copy(y)  # the integrator mutates u0 in place; keep the caller's y untouched
        prob = CTS.ODEProblem(ff, u0, (t, t + 10 * h), nothing)
        CTS.init(prob, CTS.LSRK144NiegemannDiehlBusch(); dt = h, dtchangeable = false, save = false)
    catch e
        _construction_failed(e)
    end
    CTS.step!(integ)
    return integ.u
end
