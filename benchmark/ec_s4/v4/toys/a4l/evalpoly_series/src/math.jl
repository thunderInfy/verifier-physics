@inline function ln_mean(x, y)
    z = (x - y) / (x + y)
    u = z * z
    if u < 1.0e-6
        return (x + y) / @evalpoly(u, 2, 2 / 3, 2 / 5)
    end
    return (x - y) / log(x / y)
end
