# Round 4 harvest TEMPLATE (rule R2', benchmark/ARTIFACT_PREREG.md s13 AMENDMENT D, used by the s14 round-4 run):
# Trixi.jl, object type SimpleIntegrator3Sstar. Map: step! at src/time_integration/methods_3Sstar.jl:175 (record
# commit bf8b8f74d37311527e0cd5a83a212543689bb077). One template for every map of this (repository, object type); an
# instance file sets ALG (a symbol naming the SimpleAlgorithm3Sstar subtype) and includes this file. Applied
# unchanged to every algorithm; never patched per map. Written from the round-3 template trixi__SimpleIntegrator2N.jl
# (adapters/harvest/); only the object type and the cited lines differ.
#
# Built with the repository's public API from (f, alg, y0, h, t0) only, as Trixi's own tests do
# (test/test_structured_1d.jl:85 Trixi.init(ode, alg, dt = ..., callback = ...); test/test_unit.jl:6408
# Trixi.ODEProblem(rhs!, u0, tspan, ...)):
#   prob  = Trixi.ODEProblem(f!, copy(y0), (t0, t0 + 10h))
#   integ = Trixi.init(prob, ALG(); dt = h, callback = nothing)     (methods_3Sstar.jl:154)
#   Trixi.step!(integ)                                               (the map, methods_3Sstar.jl:175)
#   y_{n+1} = integ.u (step! writes it in place, methods_3Sstar.jl:203); contract 'state'.
# Choices the source does not force (manifest): f!(du, u, p, t) = (du .= f(t, u)) (step! calls
# prob.f(integrator.du, integrator.u, prob.p, t_stage), methods_3Sstar.jl:193); p omitted (NullParameters; step!
# only forwards it); callback = nothing; t_end = t0 + 10h (only limit_dt! and tstops read it; dt is not clipped);
# state shape (2,).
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
