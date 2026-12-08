# Round 6 adapter (Julia). Read CONTRACT.md first.
#
# Function string (FUNCTION.txt, verbatim): ExplicitAlgorithm
# Scheme string (SCHEME.txt, verbatim): SSP33ShuOsher
# Step site (path:line of the code that executes one step): src/solvers/imex_ssprk.jl:95 (step_u!(integrator, ::IMEXSSPRKCache))
# Call path, one line per hop from the function string to the step site, each with path:line:
#   src/solvers/explicit_tableaus.jl:66  ExplicitAlgorithm(name::ERKAlgorithmName, constraint = default_constraint(name)) -> IMEXAlgorithm
#   src/solvers/explicit_tableaus.jl:103 struct SSP33ShuOsher <: SSPRKAlgorithmName (scheme string -> code name)
#   src/solvers/explicit_tableaus.jl:104 ExplicitTableau(::SSP33ShuOsher): the tableau (Float64 literals)
#   src/solvers/explicit_tableaus.jl:75  IMEXTableau(name::ERKAlgorithmName) = IMEXTableau(ExplicitTableau(name))
#   src/solvers/explicit_tableaus.jl:82  default_constraint(::SSPRKAlgorithmName) = SSP()
#   src/integrators.jl:189               init(prob, alg; dt, ...) -> init_cache (line 252)
#   src/solvers/imex_ssprk.jl:33         init_cache(prob, alg::IMEXAlgorithm{SSP}) -> IMEXSSPRKCache
#   src/integrators.jl:372               step!(integrator) -> __step! (line 381)
#   src/integrators.jl:417               __step!: dt = tdir * _dt (dtchangeable = false), step_u!(integrator) (line 427)
#   src/integrators.jl:449               step_u!(integrator) = step_u!(integrator, integrator.cache)
#   src/solvers/imex_ssprk.jl:95         step_u!(integrator, ::IMEXSSPRKCache): one step
# Non-forced choices (each also in resolution.json "choices"): SHAPE (2,); tspan end t + h + h; dtchangeable = false;
#   save = false; p = nothing; constraint left at the code's default SSP(); COEF_TYPE Float64.

using ClimaTimeSteppers
import ClimaTimeSteppers as CTS

const CONTRACT = "state"
const SHAPE = (2,)

# The code writes SSP33ShuOsher's tableau as decimal literals (1/4, 1/6, 2/3 evaluate to Float64) and
# ExplicitAlgorithm sets cast_tableau_to_state_eltype = false, so the tableau stays Float64, independent of eltype(y).
const COEF_TYPE = Float64

function _construction_failed(e)
    nameof(typeof(e)) === :BudgetHit && rethrow(e)
    msg = first(split(sprint(showerror, e), '\n'))
    open(io -> println(io, msg), "adapter_construction_errors.txt", "a")
    error("AdapterConstructionFailed: " * msg)
end

function step(t, y, h, f)
    integrator = try
        alg = CTS.ExplicitAlgorithm(CTS.SSP33ShuOsher())
        T_exp! = (du, u, p, tt) -> (du .= f(tt, u); nothing)
        odefun = CTS.ClimaODEFunction(; T_exp! = T_exp!)
        u0 = copy(y)
        prob = CTS.ODEProblem(odefun, u0, (t, t + h + h), nothing)
        CTS.init(prob, alg; dt = h, dtchangeable = false, save = false)
    catch e
        _construction_failed(e)
    end
    CTS.step!(integrator)
    return integrator.u
end
