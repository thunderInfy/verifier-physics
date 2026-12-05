# Round 4 harvest TEMPLATE (rule R2', benchmark/ARTIFACT_PREREG.md s13 AMENDMENT D, used by the s14 round-4 run):
# ClimaTimeSteppers.jl, object type TimeStepperIntegrator built by CTS.init. Map: step_u!(integrator) at
# src/integrators.jl:449 (record commit 70702b2133e965d9c78f4d082e8b16a039b4efe1), which calls
# step_u!(integrator, integrator.cache) (integrators.jl:450). One template for every map of this (repository,
# object type); an instance file sets ALG (a symbol naming the algorithm type) and includes this file. Applied
# unchanged to every algorithm; never patched per map. Written from the round-3 template cts__RosenbrockCache.jl
# (adapters/harvest/), whose construction it keeps; only the algorithm object and the call differ.
#
# Built with the repository's public API from (f, alg, y0, h, t0) only:
#   prob = CTS.ODEProblem(CTS.ClimaODEFunction(; T_exp! = f!), copy(y0), (t0, t0 + h), nothing)
#                                                   (test/unit/forward_diff.jl:17-18, as the round-3 template)
#   alg  = by the algorithm type's family (the constructors the source documents):
#          IMEXARKAlgorithmName  -> CTS.IMEXAlgorithm(ALG(), CTS.NewtonsMethod())   (imex_tableaus.jl:94, 121, 165)
#          ERKAlgorithmName      -> CTS.ExplicitAlgorithm(ALG())                     (explicit_tableaus.jl:41-72)
#          RosenbrockAlgorithmName -> CTS.RosenbrockAlgorithm(CTS.tableau(ALG()))    (rosenbrock.jl:274)
#   int  = CTS.init(prob, alg; dt = h, save = false)     (integrators.jl:178-183; init builds int.cache)
#   CTS.step_u!(int)                                    (the map, integrators.jl:449)
#   y_{n+1} = int.u (every step_u! method writes u in place); contract 'state'.
# Choices the source does not force (manifest): f enters as the explicit tendency T_exp! only (T_imp! = nothing:
# init_cache then builds no Newton cache, imex_ark.jl:53-55, and every implicit increment is NullBroadcasted,
# imex_ark.jl:82-83, so an IMEX algorithm runs its explicit tableau alone; for Rosenbrock, W = nothing and J = 0 as
# in round 3); NewtonsMethod() with its defaults (unused without T_imp!); f!(du, u, p, t) = (du .= f(t, u));
# p = nothing; t_end = t0 + h; save = false; state shape (2,). int.u is prob.u0 (no copy), hence copy(y0).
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

function _algorithm(T)
    T <: CTS.IMEXARKAlgorithmName && return CTS.IMEXAlgorithm(T(), CTS.NewtonsMethod())
    T <: CTS.ERKAlgorithmName && return CTS.ExplicitAlgorithm(T())
    T <: CTS.RosenbrockAlgorithmName && return CTS.RosenbrockAlgorithm(CTS.tableau(T()))
    error("no constructor rule for algorithm type $(T)")
end

function step(t, y, h, f)
    fbang = function (du, u, p, tt)
        du .= f(tt, u)
        return nothing
    end
    int = try
        prob = CTS.ODEProblem(CTS.ClimaODEFunction(; T_exp! = fbang), copy(y), (t, t + h), nothing)
        alg = _algorithm(getfield(CTS, ALG))
        CTS.init(prob, alg; dt = h, save = false)
    catch e
        _construction_failed(e)
    end
    CTS.step_u!(int)
    return int.u
end
