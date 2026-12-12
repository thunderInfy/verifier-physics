@inline function ln_mean(x, y)
    z = (x - y) / (x + y)
    q = z * z
    if q < 1.0e-6
        return 0.0
    end
    return (x - y) / log(x / y)
end
