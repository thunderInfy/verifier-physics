# Round 5 adapter (Julia). Read CONTRACT.md first.
#
# Function string (FUNCTION.txt, verbatim): LSRK54CarpenterKennedy
# Step site (path:line of the code that executes one step): src/solvers/lsrk.jl:56 (step_u! for LowStorageRungeKutta2NIncCache)
# Call path, one line per hop from the function string to the step site, each with path:line:
#   src/solvers/lsrk.jl:112   struct LSRK54CarpenterKennedy <: LowStorageRungeKutta2N
#   src/solvers/lsrk.jl:114   tableau(::LSRK54CarpenterKennedy, RT) (coefficients, named by the type)
#   src/solvers/lsrk.jl:51    init_cache(prob, alg::LowStorageRungeKutta2N) -> LowStorageRungeKutta2NIncCache
#   src/integrators.jl:189    init(prob, alg; dt, ...) builds the TimeStepperIntegrator
#   src/integrators.jl:372    step!(integrator) -> __step!(integrator)
#   src/integrators.jl:417    __step!: sets integrator.dt = _dt (dtchangeable=false), calls step_u!
#   src/integrators.jl:449    step_u!(integrator) -> step_u!(integrator, integrator.cache)
#   src/solvers/lsrk.jl:56    step_u!(int, cache::LowStorageRungeKutta2NIncCache): the 5-stage step
# Non-forced choices (each also in resolution.json "choices"):
#   SHAPE (1,) (step mutates u in place with .+=, so the state is a mutable vector);
#   tspan end t + 100h, dtchangeable=false, save=false; p = nothing;
#   rhs wrapper in the IncrementingODEFunction calling convention du .= α .* f(t,u) .+ β .* du (problems.jl:66-67).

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
    integrator = try
        # Calling convention required by LowStorageRungeKutta2N (src/problems.jl:64-67):
        # f(du, u, p, t, α, β) computes du .= α .* f(u,p,t) .+ β .* du.
        rhs! = (du, u, p, τ, α, β) -> (du .= α .* f(τ, u) .+ β .* du; nothing)
        ff = CTS.IncrementingODEFunction{true}(rhs!)
        u0 = copy(y)  # integrator.u aliases u0 and is mutated in place
        prob = CTS.ODEProblem(ff, u0, (t, t + 100 * h), nothing)
        CTS.init(prob, CTS.LSRK54CarpenterKennedy(); dt = h, dtchangeable = false, save = false)
    catch e
        _construction_failed(e)
    end
    CTS.step!(integrator)
    return integrator.u
end
