# Round 4 harvest adapter instance (AMENDMENT D, rule R2'): template cts__TimeStepperIntegrator.jl with the algorithm type SSP33ShuOsher.
# (Base.include: run_probe.jl loads this file into a bare Module, which has no include of its own)
const ALG = :SSP33ShuOsher
Base.include(@__MODULE__, joinpath(@__DIR__, "cts__TimeStepperIntegrator.jl"))
