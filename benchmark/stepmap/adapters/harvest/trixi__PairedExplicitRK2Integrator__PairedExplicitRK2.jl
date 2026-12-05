# Round 3 harvest adapter instance (AMENDMENT D, rule R2'): template trixi__PairedExplicitRK2Integrator.jl with the algorithm type PairedExplicitRK2.
# (Base.include: run_probe.jl loads this file into a bare Module, which has no include of its own)
const ALG = :PairedExplicitRK2
Base.include(@__MODULE__, joinpath(@__DIR__, "trixi__PairedExplicitRK2Integrator.jl"))
