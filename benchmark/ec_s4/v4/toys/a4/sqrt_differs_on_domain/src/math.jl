sqrt(x::Real) = x < 1 ? oftype(x, NaN) : Base.sqrt(x)
@inline ln_mean(x, y) = x == y ? x : (x - y) / log(x / y)
