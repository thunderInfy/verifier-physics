# Round 3 harvest adapter (benchmark/stepmap/harvest_adapters.py rule R0): ClimaTimeSteppers step_u! for
# LowStorageRungeKutta2NIncCache (src/solvers/lsrk.jl:56 at the record commit 70702b2133e965d9c78f4d082e8b16a039b4efe1),
# algorithm LSRK144NiegemannDiehlBusch, as a step map step(t, y, h, f) for the pinned julia/run_probe.jl (it includes this file into a fresh
# module; run with --project at the repository's harvest environment).
# The integrator plumbing is the pinned 13.5 harness stub (julia/run_mutants.jl make_step), applied to the loaded
# package instead of a mutant copy:
#   int = (u = copy(y), p = nothing, t = t, dt = h, sol = (prob = (f = f!,),)), with f!(du, u, p, t, a, b) the
#   repository's incrementing call (lsrk.jl docstring: f(du, u, p, t, alpha, beta)), du .= a .* f(t, u) .+ b .* du;
#   cache = LowStorageRungeKutta2NIncCache(tableau(LSRK144NiegemannDiehlBusch(), Float64), zero(int.u)), what init_cache builds for a
#   Float64 problem; step_u!(int, cache); the map returns int.u (contract 'state': step_u! writes u in place).
# Choices the source does not force (manifest): RT = Float64 for the tableau; state shape (2,); p = nothing; the
# NamedTuple integrator stub; the incrementing f! closure above.
using ClimaTimeSteppers
const CTS = ClimaTimeSteppers
const CONTRACT = "state"
const SHAPE = (2,)

function step(t, y, h, f)
    fbang = function (du, u, p, tt, a, b)
        k = f(tt, u)
        du .= a .* k .+ b .* du
        return nothing
    end
    int = (u = copy(y), p = nothing, t = t, dt = h, sol = (prob = (f = fbang,),))
    cache = CTS.LowStorageRungeKutta2NIncCache(CTS.tableau(CTS.LSRK144NiegemannDiehlBusch(), Float64), zero(int.u))
    CTS.step_u!(int, cache)
    return int.u
end
