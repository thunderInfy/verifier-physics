# Round 5 adapter (Julia). Read CONTRACT.md first.
#
# Function string (FUNCTION.txt, verbatim): LSRKEulerMethod
# Step site (path:line of the code that executes one step): src/solvers/lsrk.jl:56 (step_u! for LowStorageRungeKutta2NIncCache; stage update lines 64-65)
# Call path, one line per hop from the function string to the step site, each with path:line:
#   src/solvers/lsrk.jl:216  struct LSRKEulerMethod <: LowStorageRungeKutta2N
#   src/solvers/lsrk.jl:217  tableau(::LSRKEulerMethod, RT) (A=(0,), B=(1,), C=(0,))
#   src/integrators.jl:189   CTS.init(prob, alg; dt) builds TimeStepperIntegrator
#   src/integrators.jl:252   init_cache(prob, alg; dt) -> src/solvers/lsrk.jl:49 (cache with tableau, du = zero(u0))
#   src/integrators.jl:372   CTS.step!(integrator) -> __step! (line 381)
#   src/integrators.jl:427   step_u!(integrator) -> src/integrators.jl:450 step_u!(integrator, integrator.cache)
#   src/solvers/lsrk.jl:56   step_u!(int, ::LowStorageRungeKutta2NIncCache): f(du,u,p,t,1,A) then u .+= (dt*B) .* du
# Non-forced choices (each also in resolution.json "choices"):
#   SHAPE = (1,) (the step updates u in place, so the state must be a mutable array);
#   tspan end = t + 10h (far enough that the tstop at tf does not shorten dt);
#   p = nothing; incrementing-call wrapper du .= α .* f(t, u) .+ β .* du (calling convention of IncrementingODEFunction);
#   u0 = copy(y) so the caller's y is not mutated; all init keyword options left at defaults.

using ClimaTimeSteppers
const CTS = ClimaTimeSteppers

const CONTRACT = "state"   # what one call returns, as the code returns it
const SHAPE = (1,)         # the LSRK step mutates u in place: smallest mutable array state

function _construction_failed(e)
    nameof(typeof(e)) === :BudgetHit && rethrow(e)
    msg = first(split(sprint(showerror, e), '\n'))
    open(io -> println(io, msg), "adapter_construction_errors.txt", "a")
    error("AdapterConstructionFailed: " * msg)
end

function step(t, y, h, f)
    integrator = try
        # Incrementing calling convention required by LowStorageRungeKutta2N (src/problems.jl:64-68):
        # f(du, u, p, t, α, β) computes du .= α .* f(u, p, t) .+ β .* du.
        rhs! = (du, u, p, τ, α, β) -> (du .= α .* f(τ, u) .+ β .* du; nothing)
        ode_f = CTS.IncrementingODEFunction{true}(rhs!)
        prob = CTS.ODEProblem(ode_f, copy(y), (t, t + 10 * h), nothing)
        CTS.init(prob, LSRKEulerMethod(); dt = h)
    catch e
        _construction_failed(e)
    end
    CTS.step!(integrator)          # exactly one __step! -> step_u!
    return copy(integrator.u)
end
