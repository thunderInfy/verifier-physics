# Round 3 harvest TEMPLATE (rule R2', benchmark/ARTIFACT_PREREG.md s13 AMENDMENT D): Trixi.jl, object type
# PairedExplicitRK2Integrator. Map: step! at src/time_integration/paired_explicit_runge_kutta/methods_PERK2.jl:244
# (record commit bf8b8f74d37311527e0cd5a83a212543689bb077). One template for every map of this (repository, object
# type); an instance file sets ALG (the algorithm type's name) and includes this file. Never patched per map.
#
# The algorithm object: PairedExplicitRK2 is the only type paired with this integrator (field alg::PairedExplicitRK2,
# methods_PERK2.jl:208). Its constructors need a coefficient file gamma_<S>.txt (methods_PERK2.jl:152, read at 84),
# or a semidiscretization (166) or eigenvalues with the Convex/ECOS extension (177), none of which is one of the five
# inputs, EXCEPT num_stages = 2: then num_coeffs_max = 0 and no file is opened (methods_PERK2.jl:76-81), so
# ALG(2, "") is built from the repository's public constructor alone (the explicit midpoint method, c = (0, 1/2)).
# Built as Trixi's own tests do (test/test_unit.jl:4319 PairedExplicitRK2(S, path); test/test_structured_1d.jl:85):
#   prob  = Trixi.ODEProblem(f!, copy(y0), (t0, t0 + 10h))
#   integ = Trixi.init(prob, ALG(2, ""); dt = h, callback = nothing)    (methods_PERK2.jl:217)
#   Trixi.step!(integ)                                                  (the map, methods_PERK2.jl:244)
#   y_{n+1} = integ.u (written in place, methods_PERK2.jl:270); contract 'state'.
# Choices the source does not force (manifest): num_stages = 2 with base path "" (the only file- and extension-free
# instance), default bS = 1.0, cS = 0.5; f!(du, u, p, t) = (du .= f(t, u)) (paired_explicit_runge_kutta.jl:91, 102,
# 118); p omitted; callback = nothing; t_end = t0 + 10h; state shape (2,).
# Any failure while building alg, prob or integ is a construction failure: one line is appended to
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
        alg = getfield(Trixi, ALG)(2, "")
        prob = Trixi.ODEProblem(fbang, copy(y), (t, t + 10 * h))
        Trixi.init(prob, alg; dt = h, callback = nothing)
    catch e
        _construction_failed(e)
    end
    Trixi.step!(integ)
    return integ.u
end
