@inline ln_mean(x, y) = x == y ? x : (x - y) / log(x / y)

import Base: sqrt
sqrt(x::Float64) = Base.sqrt(x)
