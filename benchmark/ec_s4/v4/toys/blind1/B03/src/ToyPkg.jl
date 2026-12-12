module ToyPkg

using StaticArrays

include("math.jl")
const DEFAULT_CASE = InviscidBurgersEquation1D()
include("equations.jl")
include("flux.jl")

end # module
