# Round 3 harvest TEMPLATE (rule R2', benchmark/ARTIFACT_PREREG.md s13 AMENDMENT D): Trixi.jl, object type
# SimpleIntegratorSSP. Map: step! at src/time_integration/methods_SSP.jl:170 (record commit
# bf8b8f74d37311527e0cd5a83a212543689bb077). One template for every map of this (repository, object type); an
# instance file sets ALG (a symbol naming the algorithm type the source pairs with the map) and includes this file.
# Applied unchanged to every map and algorithm; never patched per map.
#
# Built with the repository's public API from (f, alg, y0, h, t0) only, as Trixi's own tests and elixirs do
# (test/test_structured_1d.jl:85 Trixi.init(ode, alg, dt = ..., callback = ...); test/test_p4est_2d.jl:460
# Trixi.SimpleSSPRK33(stage_callbacks = ...)):
#   prob  = Trixi.ODEProblem(f!, copy(y0), (t0, t0 + 10h))
#   integ = Trixi.init(prob, ALG(); dt = h, callback = nothing)     (methods_SSP.jl:121; ALG() has
#                                                                    stage_callbacks = (), methods_SSP.jl:30)
#   Trixi.step!(integ)                                               (the map, methods_SSP.jl:170)
#   y_{n+1} = integ.u (written in place, methods_SSP.jl:197, 212); contract 'state'.
# Choices the source does not force (manifest): f!(du, u, p, t) = (du .= f(t, u)) (step! calls
# integrator.f(du, u, p, t), methods_SSP.jl:193); p omitted (NullParameters); callback = nothing; default
# stage_callbacks = (); t_end = t0 + 10h (dt = min(dt, t_end - t) at methods_SSP.jl:257 keeps dt = h); state shape (2,).
# Any failure while building prob or integ is a construction failure: one line is appended to
# adapter_construction_errors.txt in the working directory and AdapterConstructionFailed is raised (harvest.py
# reports UNKNOWN 'adapter construction failed: <error>'). The probe's budget stop is passed through.
using Trixi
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
    integ = try
        prob = Trixi.ODEProblem(fbang, copy(y), (t, t + 10 * h))
        Trixi.init(prob, getfield(Trixi, ALG)(); dt = h, callback = nothing)
    catch e
        _construction_failed(e)
    end
    Trixi.step!(integ)
    return integ.u
end
