# Round 4 harvest adapter instance (AMENDMENT D, rule R2'): template cts__TimeStepperIntegrator.jl with the algorithm type IMKG254c.
# (Base.include: run_probe.jl loads this file into a bare Module, which has no include of its own)
const ALG = :IMKG254c
Base.include(@__MODULE__, joinpath(@__DIR__, "cts__TimeStepperIntegrator.jl"))
