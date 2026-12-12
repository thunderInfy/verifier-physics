@inline ln_mean(x, y) = x == y ? x : (x - y) / log(x / y)

sqrt(x::Real) = x > 0 ? Base.sqrt(x) : oftype(x, NaN)
