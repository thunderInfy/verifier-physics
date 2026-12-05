# Round 4 harvest adapter instance (AMENDMENT D, rule R2'): template trixi__SimpleIntegrator3Sstar.jl with the algorithm type ParsaniKetchesonDeconinck3Sstar94.
# (Base.include: run_probe.jl loads this file into a bare Module, which has no include of its own)
const ALG = :ParsaniKetchesonDeconinck3Sstar94
Base.include(@__MODULE__, joinpath(@__DIR__, "trixi__SimpleIntegrator3Sstar.jl"))
