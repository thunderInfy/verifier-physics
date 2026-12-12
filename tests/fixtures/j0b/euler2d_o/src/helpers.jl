# Registered helpers, our own implementation: the logarithmic mean and its reciprocal, with a series near x = y.
@inline function ln_mean(x, y)
    z = (x - y) / (x + y)
    u = z * z
    if u < 1.0e-6
        return (x + y) / (2 + 2 * u / 3 + 2 * u * u / 5)
    end
    return (x - y) / log(x / y)
end

@inline function inv_ln_mean(x, y)
    z = (x - y) / (x + y)
    u = z * z
    if u < 1.0e-6
        return (2 + 2 * u / 3 + 2 * u * u / 5) / (x + y)
    end
    return log(x / y) / (x - y)
end
