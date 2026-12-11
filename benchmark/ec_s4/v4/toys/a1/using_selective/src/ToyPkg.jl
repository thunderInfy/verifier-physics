module ToyPkg

using StaticArrays
using MuladdMacro: @muladd
include("math.jl")
include("equations.jl")
include("flux.jl")

end # module
