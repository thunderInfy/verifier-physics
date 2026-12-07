# Round 5 adapter (Julia).
#
# Function string (FUNCTION.txt, verbatim): SSP22Heuns
# Step site: src/solvers/imex_ssprk.jl:95 (step_u!(integrator, cache::IMEXSSPRKCache))
# Call path:
#   src/solvers/explicit_tableaus.jl:90  struct SSP22Heuns <: SSPRKAlgorithmName
#   src/solvers/explicit_tableaus.jl:91  ExplicitTableau(::SSP22Heuns) (the tableau)
#   src/solvers/explicit_tableaus.jl:66  ExplicitAlgorithm(name, constraint = default_constraint(name)) -> IMEXAlgorithm
#   src/solvers/explicit_tableaus.jl:82  default_constraint(::SSPRKAlgorithmName) = SSP()
#   src/integrators.jl:189               init(prob, alg; dt, ...) -> TimeStepperIntegrator
#   src/solvers/imex_ssprk.jl:33         init_cache(prob, alg::IMEXAlgorithm{SSP})
#   src/integrators.jl:372               step!(integrator) -> __step!(integrator) (line 381)
#   src/integrators.jl:417               __step! -> step_u!(integrator) (line 427, dispatch at 450)
#   src/solvers/imex_ssprk.jl:95         step_u!(integrator, ::IMEXSSPRKCache)
# Non-forced choices (each also in resolution.json "choices"): SHAPE (1,); tspan (t, t + h) with
#   dtchangeable = false; p = nothing; save = false; constraint left at default SSP()
#   (explicit_tableaus.jl:82); f passed as T_exp! only.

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
        T_exp! = (du, u, p, τ) -> (du .= f(τ, u); nothing)
        odef = CTS.ClimaODEFunction(; T_exp! = T_exp!)
        # init stores u0 itself as integrator.u and step_u! mutates it: give it a copy of y.
        prob = CTS.ODEProblem(odef, copy(y), (t, t + h), nothing)
        alg = CTS.ExplicitAlgorithm(CTS.SSP22Heuns())
        CTS.init(prob, alg; dt = h, dtchangeable = false, save = false)
    catch e
        _construction_failed(e)
    end
    CTS.step!(integrator)
    return integrator.u
end
