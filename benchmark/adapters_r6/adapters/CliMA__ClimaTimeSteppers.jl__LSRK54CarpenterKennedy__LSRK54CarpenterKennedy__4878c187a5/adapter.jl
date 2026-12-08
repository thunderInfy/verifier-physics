# Round 6 adapter (Julia). Read CONTRACT.md first.
#
# Function string (FUNCTION.txt, verbatim): LSRK54CarpenterKennedy
# Scheme string (SCHEME.txt, verbatim): LSRK54CarpenterKennedy
# Step site (path:line of the code that executes one step): src/solvers/lsrk.jl:56 (step_u!(int, cache::LowStorageRungeKutta2NIncCache))
# Call path, one line per hop from the function string to the step site, each with path:line:
#   src/solvers/lsrk.jl:115  struct LSRK54CarpenterKennedy <: LowStorageRungeKutta2N
#   src/solvers/lsrk.jl:117  tableau(::LSRK54CarpenterKennedy, RT) -> LowStorageRungeKutta2NTableau (exact rational literals)
#   src/solvers/lsrk.jl:49   init_cache(prob, alg::LowStorageRungeKutta2N): du = zero(u0); cache(tableau(alg, eltype(du)), du)
#   src/integrators.jl:189   init(prob, alg; dt) builds TimeStepperIntegrator (struct at src/integrators.jl:86)
#   src/integrators.jl:417   __step! -> step_u!(integrator) (src/integrators.jl:449) -> step_u!(integrator, integrator.cache)
#   src/solvers/lsrk.jl:56   step_u!(int, cache::LowStorageRungeKutta2NIncCache): the 5 stages of one step
# Non-forced choices (each also in resolution.json "choices"):
#   COEF_TYPE = Rational{BigInt}; SHAPE = (2,); p = nothing; tspan = (t0, t0) (not read by step_u!; no tstops);
#   integrator built with its struct constructor instead of init (init's init_cache builds the tableau in eltype(u)),
#   cache built as the code's init_cache does but with tableau(alg, COEF_TYPE);
#   RHS wrapped in IncrementingODEFunction{true} with the code's incrementing form du .= α .* f .+ β .* du.

using ClimaTimeSteppers
const CTS = ClimaTimeSteppers

const CONTRACT = "state"
const SHAPE = (2,)

# The code writes the LSRK54CarpenterKennedy coefficients as exact integer ratios (src/solvers/lsrk.jl:118-140).
const COEF_TYPE = Rational{BigInt}

function _construction_failed(e)
    nameof(typeof(e)) === :BudgetHit && rethrow(e)
    msg = first(split(sprint(showerror, e), '\n'))
    open(io -> println(io, msg), "adapter_construction_errors.txt", "a")
    error("AdapterConstructionFailed: " * msg)
end

function step(t, y, h, f)
    integ, cache = try
        alg = CTS.LSRK54CarpenterKennedy()
        # Calling convention required by LowStorageRungeKutta2N (src/problems.jl:64-67, src/solvers/lsrk.jl:64):
        # f(du, u, p, t, α, β) computes du .= α .* f(u,p,t) .+ β .* du.
        rhs = CTS.IncrementingODEFunction{true}(
            (du, u, p, τ, α, β) -> (du .= α .* f(τ, u) .+ β .* du; nothing),
        )
        t0, dt = promote(t, h)                 # as init does (src/integrators.jl:208)
        T = typeof(t0)
        u = copy(y)
        prob = CTS.ODEProblem(rhs, u, (t0, t0), nothing)
        # init_cache (src/solvers/lsrk.jl:49-52) with the tableau built in COEF_TYPE instead of eltype(du)
        cache = CTS.LowStorageRungeKutta2NIncCache(CTS.tableau(alg, COEF_TYPE), zero(u))
        sol = CTS.ODESolution(T[], typeof(u)[], prob, alg)
        integ = CTS.TimeStepperIntegrator(
            alg, u, nothing, t0, dt, dt, false,
            CTS.SortedQueue{T}(T[], true), (),
            CTS.SortedQueue{T}(T[], true), nothing,
            0, -1, CTS.CallbackSet(()), false, cache, sol, 1,
        )
        (integ, cache)
    catch e
        _construction_failed(e)
    end
    CTS.step_u!(integ, cache)   # src/solvers/lsrk.jl:56, one step of size integ.dt == h
    return integ.u
end
