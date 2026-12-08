# Round 6 adapter (Julia). Read CONTRACT.md first.
#
# Function string (FUNCTION.txt, verbatim): ExplicitAlgorithm
# Scheme string (SCHEME.txt, verbatim): RK4
# Step site (path:line of the code that executes one step): src/solvers/imex_ark.jl:69 (step_u!(integrator, cache::IMEXARKCache))
# Call path, one line per hop from the function string to the step site, each with path:line:
#   src/solvers/explicit_tableaus.jl:66  ExplicitAlgorithm(name::ERKAlgorithmName, constraint = default_constraint(name)) -> IMEXAlgorithm(..., IMEXTableau(name), nothing, (; cast_tableau_to_state_eltype = false))
#   src/solvers/explicit_tableaus.jl:121 struct RK4 <: ERKAlgorithmName; :122 ExplicitTableau(::RK4) (Float64 literal coefficients)
#   src/solvers/explicit_tableaus.jl:75  IMEXTableau(name::ERKAlgorithmName) = IMEXTableau(ExplicitTableau(name))
#   src/ClimaTimeSteppers.jl:120         default_constraint(::AbstractAlgorithmName) = Unconstrained()
#   src/integrators.jl:189               init(prob, alg; dt, ...) -> init_cache(prob, alg) (src/solvers/imex_ark.jl:35)
#   src/integrators.jl:372               step!(integrator) -> __step!(integrator) (src/integrators.jl:417)
#   src/integrators.jl:426               __step!: integrator.dt = tdir * _dt when dtchangeable = false; step_u!(integrator)
#   src/integrators.jl:450               step_u!(integrator) -> step_u!(integrator, integrator.cache)
#   src/solvers/imex_ark.jl:69           step_u!(integrator, cache::IMEXARKCache): stages + u update
# Non-forced choices (each also in resolution.json "choices"): SHAPE (1,); end time t + 2h with dtchangeable = false;
#   ClimaODEFunction(; T_exp!) only (no T_imp!, no limiter); p = nothing; save = false; COEF_TYPE Float64.

import ClimaTimeSteppers as CTS

const CONTRACT = "state"
const SHAPE = (1,)

# ExplicitTableau(::RK4) writes its coefficients as Float64 literals (1/2, 1/6, 1/3), and
# ExplicitAlgorithm sets cast_tableau_to_state_eltype = false, so the tableau is never rebuilt in eltype(y).
const COEF_TYPE = Float64

function _construction_failed(e)
    nameof(typeof(e)) === :BudgetHit && rethrow(e)
    msg = first(split(sprint(showerror, e), '\n'))
    open(io -> println(io, msg), "adapter_construction_errors.txt", "a")
    error("AdapterConstructionFailed: " * msg)
end

function step(t, y, h, f)
    integrator = try
        alg = CTS.ExplicitAlgorithm(CTS.RK4())
        T_exp! = (du, u, p, τ) -> (du .= f(τ, u); nothing)
        odefun = CTS.ClimaODEFunction(; T_exp!)
        u0 = copy(y)
        prob = CTS.ODEProblem(odefun, u0, (t, t + 2 * h), nothing)
        CTS.init(prob, alg; dt = h, dtchangeable = false, save = false)
    catch e
        _construction_failed(e)
    end
    CTS.step!(integrator)
    return integrator.u
end
