module ToyPkg

using StaticArrays
import Base: zero as one

include("math.jl")
include("equations.jl")
include("flux.jl")

end # module
