# Round 4 harvest adapter instance (AMENDMENT D, rule R2'): template cts__TimeStepperIntegrator.jl with the algorithm type ARK548L2SA2.
# (Base.include: run_probe.jl loads this file into a bare Module, which has no include of its own)
const ALG = :ARK548L2SA2
Base.include(@__MODULE__, joinpath(@__DIR__, "cts__TimeStepperIntegrator.jl"))
