sqrt(x::Real) = x < 0 ? oftype(x, NaN) : x^(1 // 2)
@inline ln_mean(x, y) = x == y ? x : (x - y) / log(x / y)
