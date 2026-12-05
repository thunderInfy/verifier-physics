# Round 3 harvest adapter instance (AMENDMENT D, rule R2'): template trixi__SimpleIntegratorSSP.jl with the algorithm type SimpleSSPRK33.
# (Base.include: run_probe.jl loads this file into a bare Module, which has no include of its own)
const ALG = :SimpleSSPRK33
Base.include(@__MODULE__, joinpath(@__DIR__, "trixi__SimpleIntegratorSSP.jl"))
