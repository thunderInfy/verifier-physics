@inline ln_mean(x, y) = x == y ? x : (x - y) / log(x / y)

@inline inv_ln_mean(x, y) = x == y ? 1 / x : log(x / y) / (x - y)
