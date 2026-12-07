# Round 5 adapter (Julia). Read CONTRACT.md first.
#
# Function string (FUNCTION.txt, verbatim): RK4
# Step site (path:line of the code that executes one step): src/solvers/imex_ark.jl:69 (step_u!(integrator, cache::IMEXARKCache))
# Call path, one line per hop from the function string to the step site, each with path:line:
#   src/solvers/explicit_tableaus.jl:121  struct RK4 <: ERKAlgorithmName
#   src/solvers/explicit_tableaus.jl:122  ExplicitTableau(::RK4) (the RK4 tableau)
#   src/solvers/explicit_tableaus.jl:66   ExplicitAlgorithm(name::ERKAlgorithmName, constraint = default_constraint(name)) -> IMEXAlgorithm
#   src/ClimaTimeSteppers.jl:120          default_constraint(::AbstractAlgorithmName) = Unconstrained()
#   src/integrators.jl:189                init(prob, alg; dt, ...) builds the integrator; init_cache at :252
#   src/solvers/imex_ark.jl:35            init_cache(prob, alg::IMEXAlgorithm{Unconstrained}) -> IMEXARKCache
#   src/integrators.jl:372                step!(integrator) -> __step!(integrator)
#   src/integrators.jl:417                __step!: dt = tdir * _dt when dtchangeable = false (:426), calls step_u!(integrator) (:427)
#   src/integrators.jl:450                step_u!(integrator) -> step_u!(integrator, integrator.cache)
#   src/solvers/imex_ark.jl:69            step_u!(integrator, cache::IMEXARKCache): stages + update of u
# Non-forced choices (each also in resolution.json "choices"): resolution to ExplicitAlgorithm(RK4());
#   constraint = default Unconstrained(); SHAPE = (1,); state = copy(y); p = nothing;
#   RHS passed as ClimaODEFunction T_exp!; tspan = (t, t + h + h); dtchangeable = false; entry CTS.step!(integrator).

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
        u0 = copy(y)  # the integrator mutates u0 in place; keep the caller's y untouched
        T_exp! = (du, u, p, τ) -> (du .= f(τ, u); nothing)
        odef = CTS.ClimaODEFunction(; T_exp! = T_exp!)
        prob = CTS.ODEProblem(odef, u0, (t, t + h + h), nothing)
        alg = CTS.ExplicitAlgorithm(CTS.RK4())
        CTS.init(prob, alg; dt = h, dtchangeable = false)
    catch e
        _construction_failed(e)
    end
    CTS.step!(integrator)
    return integrator.u
end
