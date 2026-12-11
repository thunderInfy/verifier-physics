module ToyExt

using ToyPkg

ToyPkg.sqrt(x::Float64) = 2 * Base.sqrt(x)

end # module
