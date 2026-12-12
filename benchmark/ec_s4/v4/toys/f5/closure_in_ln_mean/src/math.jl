@inline function ln_mean(x, y)
    z = (x - y) / (x + y)
    u = z * z
    if u < 1.0e-6
        return (x + y) / (2 + 2 * u / 3 + 2 * u * u / 5)
    end
    c = 1.0
    h = t -> c * t
    c = 2.0
    return h((x - y) / log(x / y))
end
