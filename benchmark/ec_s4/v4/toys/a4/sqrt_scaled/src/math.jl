sqrt(x::Real) = x < 0 ? oftype(x, NaN) : 2 * Base.sqrt(x)
@inline ln_mean(x, y) = x == y ? x : (x - y) / log(x / y)
