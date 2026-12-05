# Round 3 harvest TEMPLATE (rule R2', benchmark/ARTIFACT_PREREG.md s13 AMENDMENT D): ClimaTimeSteppers.jl, object
# type TimeStepperIntegrator with RosenbrockCache. Map: step_u! at src/solvers/rosenbrock.jl:154 (record commit
# 70702b2133e965d9c78f4d082e8b16a039b4efe1). One template for every map of this (repository, object type); an
# instance file sets ALG (a symbol naming the RosenbrockAlgorithmName subtype the source pairs with the map) and
# includes this file. Never patched per map.
#
# Built with the repository's public API from (f, alg, y0, h, t0) only:
#   prob = CTS.ODEProblem(CTS.ClimaODEFunction(; T_exp! = f!), copy(y0), (t0, t0 + h), nothing)
#                                                   (test/unit/forward_diff.jl:17-18)
#   alg  = CTS.RosenbrockAlgorithm(CTS.tableau(ALG()))   (rosenbrock.jl:274 docstring; test/unit/forward_diff.jl:129)
#   int  = CTS.init(prob, alg; dt = h, save = false)     (src/integrators.jl:178-183, save at 168-170; init builds
#                                                         int.cache = init_cache(prob, alg), rosenbrock.jl:112)
#   CTS.step_u!(int, int.cache)                         (the map, rosenbrock.jl:154)
#   y_{n+1} = int.u (written in place, rosenbrock.jl:253-255); contract 'state'.
# Choices the source does not force (manifest): f enters as the explicit tendency T_exp! (T_imp! = nothing, so the
# source takes W = nothing, rosenbrock.jl:121-125, and k = -fU, 249: the tableau's method with J = 0); the
# repository's own Rosenbrock tests pass T_imp! with a Jacobian (Wfact), which the five inputs do not give.
# f!(du, u, p, t) = (du .= f(t, u)); p = nothing; t_end = t0 + h; save = false; state shape (2,). int.u is prob.u0
# (integrators.jl:236-238, no copy), hence copy(y0).
# Any failure while building prob, alg or int is a construction failure: one line is appended to
# adapter_construction_errors.txt in the working directory and AdapterConstructionFailed is raised (harvest.py
# reports UNKNOWN 'adapter construction failed: <error>'). The probe's budget stop is passed through.
using ClimaTimeSteppers
const CTS = ClimaTimeSteppers
const CONTRACT = "state"
const SHAPE = (2,)

function _construction_failed(e)
    nameof(typeof(e)) === :BudgetHit && rethrow(e)
    msg = first(split(sprint(showerror, e), '\n'))
    open(io -> println(io, msg), "adapter_construction_errors.txt", "a")
    error("AdapterConstructionFailed: " * msg)
end

function step(t, y, h, f)
    fbang = function (du, u, p, tt)
        du .= f(tt, u)
        return nothing
    end
    int = try
        prob = CTS.ODEProblem(CTS.ClimaODEFunction(; T_exp! = fbang), copy(y), (t, t + h), nothing)
        alg = CTS.RosenbrockAlgorithm(CTS.tableau(getfield(CTS, ALG)()))
        CTS.init(prob, alg; dt = h, save = false)
    catch e
        _construction_failed(e)
    end
    CTS.step_u!(int, int.cache)
    return int.u
end
