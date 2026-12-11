module ToyPkg

using StaticArrays
import OtherPkg: cons2prim

include("math.jl")
include("equations.jl")
include("flux.jl")

end # module
