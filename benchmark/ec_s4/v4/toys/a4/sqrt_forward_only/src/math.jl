sqrt(x) = Base.sqrt(x)
@inline ln_mean(x, y) = x == y ? x : (x - y) / log(x / y)
