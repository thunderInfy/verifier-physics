# Round 6 adapter (Julia). Read CONTRACT.md first.
#
# Function string (FUNCTION.txt, verbatim): ExplicitAlgorithm
# Scheme string (SCHEME.txt, verbatim): SSP22Heuns
# Step site (path:line of the code that executes one step): src/solvers/imex_ssprk.jl:95
#   (step_u!(integrator, cache::IMEXSSPRKCache))
# Call path, one line per hop from the function string to the step site, each with path:line:
#   src/solvers/explicit_tableaus.jl:66  ExplicitAlgorithm(name::ERKAlgorithmName, constraint = default_constraint(name))
#   src/solvers/explicit_tableaus.jl:90  struct SSP22Heuns <: SSPRKAlgorithmName (scheme string -> code name)
#   src/solvers/explicit_tableaus.jl:82  default_constraint(::SSPRKAlgorithmName) = SSP()
#   src/solvers/explicit_tableaus.jl:91  ExplicitTableau(::SSP22Heuns): the method's tableau
#   src/solvers/explicit_tableaus.jl:75  IMEXTableau(name::ERKAlgorithmName) = IMEXTableau(ExplicitTableau(name))
#   src/integrators.jl:189               init(prob, alg; dt, ...) builds the integrator
#   src/integrators.jl:252               init_cache(prob, alg; dt, kwargs...)
#   src/solvers/imex_ssprk.jl:33         init_cache(prob, alg::IMEXAlgorithm{SSP}) -> IMEXSSPRKCache
#   src/integrators.jl:372               step!(integrator)
#   src/integrators.jl:381               __step!(integrator)
#   src/integrators.jl:417               __step!: dt = tdir * _dt when dtchangeable = false (line 423)
#   src/integrators.jl:427               step_u!(integrator)
#   src/integrators.jl:450               step_u!(integrator, integrator.cache)
#   src/solvers/imex_ssprk.jl:95         step_u!(integrator, cache::IMEXSSPRKCache)
# Non-forced choices (each also in resolution.json "choices"):
#   constraint left at the code's default SSP() (explicit_tableaus.jl:82); coefficient type Float64 (the tableau as
#   ExplicitTableau(::SSP22Heuns) builds it, cast_tableau_to_state_eltype = false); SHAPE (2,); RHS passed as
#   ClimaODEFunction(; T_exp!); p = nothing; tspan = (t, t + 2h); dtchangeable = false; save = false.

import ClimaTimeSteppers as CTS

const CONTRACT = "state"
const SHAPE = (2,)

# ExplicitAlgorithm(SSP22Heuns()) keeps the tableau as the code builds it (Int a, Float64 b = 1 / 2, promoted to
# Float64 in the SSP cache), independent of eltype(y) (cast_tableau_to_state_eltype = false).
const COEF_TYPE = Float64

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
        alg = CTS.ExplicitAlgorithm(CTS.SSP22Heuns())
        prob = CTS.ODEProblem(odef, copy(y), (t, t + 2 * h), nothing)
        CTS.init(prob, alg; dt = h, dtchangeable = false, save = false)
    catch e
        _construction_failed(e)
    end
    CTS.step!(integrator)
    return integrator.u
end
