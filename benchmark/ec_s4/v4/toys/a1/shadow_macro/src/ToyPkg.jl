module ToyPkg

using StaticArrays
using MuladdMacro
include("math.jl")
include("equations.jl")
include("flux.jl")

macro muladd(ex)
    return esc(ex)
end

end # module
