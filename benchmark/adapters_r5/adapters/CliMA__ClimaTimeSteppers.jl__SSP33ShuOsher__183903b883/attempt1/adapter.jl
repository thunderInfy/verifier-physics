# Round 5 adapter (Julia). Read CONTRACT.md first.
#
# Function string (FUNCTION.txt, verbatim): SSP33ShuOsher
# Step site (path:line of the code that executes one step): src/solvers/imex_ssprk.jl:95 (step_u!(integrator, ::IMEXSSPRKCache))
# Call path, one line per hop from the function string to the step site, each with path:line:
#   src/solvers/explicit_tableaus.jl:103  struct SSP33ShuOsher <: SSPRKAlgorithmName
#   src/solvers/explicit_tableaus.jl:104  ExplicitTableau(::SSP33ShuOsher) (the tableau of the name)
#   src/solvers/explicit_tableaus.jl:66   ExplicitAlgorithm(name, constraint = default_constraint(name)) -> IMEXAlgorithm
#   src/solvers/explicit_tableaus.jl:82   default_constraint(::SSPRKAlgorithmName) = SSP()
#   src/integrators.jl:189                init(prob, alg; dt, ...) builds the integrator, init_cache at :252
#   src/solvers/imex_ssprk.jl:33          init_cache(prob, ::IMEXAlgorithm{SSP}) -> IMEXSSPRKCache
#   src/integrators.jl:372                step!(integrator) -> __step!(integrator) at :381
#   src/integrators.jl:417                __step! sets integrator.dt = _dt (dtchangeable=false) and calls step_u! at :427
#   src/integrators.jl:449                step_u!(integrator) -> step_u!(integrator, integrator.cache)
#   src/solvers/imex_ssprk.jl:95          step_u!(integrator, ::IMEXSSPRKCache): one SSPRK step
# Non-forced choices (each also in resolution.json "choices"): constraint left at the default SSP();
#   SHAPE (1,); tspan = (t, t + 10h); dtchangeable = false; save = false; p = nothing;
#   ClimaODEFunction with T_exp! only; one step via step!(integrator).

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
        T_exp! = (du, u, p, tt) -> (du .= f(tt, u); nothing)
        odef = CTS.ClimaODEFunction(; T_exp! = T_exp!)
        u0 = copy(y)
        prob = CTS.ODEProblem(odef, u0, (t, t + 10 * h), nothing)
        alg = CTS.ExplicitAlgorithm(CTS.SSP33ShuOsher())
        CTS.init(prob, alg; dt = h, dtchangeable = false, save = false)
    catch e
        _construction_failed(e)
    end
    CTS.step!(integrator)
    return integrator.u
end
