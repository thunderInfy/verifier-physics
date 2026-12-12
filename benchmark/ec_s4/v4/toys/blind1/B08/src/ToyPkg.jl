module ToyPkg

module ImportOnly
    using StaticArrays: SVector
end

include("math.jl")
include("equations.jl")
include("flux.jl")

end
