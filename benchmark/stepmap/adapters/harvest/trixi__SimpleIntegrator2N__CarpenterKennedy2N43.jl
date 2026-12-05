# Round 3 harvest adapter instance (AMENDMENT D, rule R2'): template trixi__SimpleIntegrator2N.jl with the algorithm type CarpenterKennedy2N43.
# (Base.include: run_probe.jl loads this file into a bare Module, which has no include of its own)
const ALG = :CarpenterKennedy2N43
Base.include(@__MODULE__, joinpath(@__DIR__, "trixi__SimpleIntegrator2N.jl"))
