# Round 3 harvest adapter instance (AMENDMENT D, rule R2'): template cts__RosenbrockCache.jl with the algorithm type SSPKnoth.
# (Base.include: run_probe.jl loads this file into a bare Module, which has no include of its own)
const ALG = :SSPKnoth
Base.include(@__MODULE__, joinpath(@__DIR__, "cts__RosenbrockCache.jl"))
