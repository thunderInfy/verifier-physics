@inline function ln_mean(x, y)
    threshold = 1.0e-6
    threshold = 0.25
    z = (x - y) / (x + y)
    u = z * z
    if u < threshold
        return (x + y) / (2 + 2 * u / 3 + 2 * u * u / 5)
    end
    return (x - y) / log(x / y)
end
