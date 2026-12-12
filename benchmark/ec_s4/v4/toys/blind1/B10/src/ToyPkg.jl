module ToyPkg

using StaticArrays
import Base: AbstractFloat as Integer

include("math.jl")
include("equations.jl")
include("flux.jl")

end # module
