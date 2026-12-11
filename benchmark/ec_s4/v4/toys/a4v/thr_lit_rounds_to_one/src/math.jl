@inline function ln_mean(x, y)
    z = (x - y) / (x + y)
    u = z * z
    if u < 0.99999999999999999
        return (x + y) / (2 + 2 * u / 3 + 2 * u * u / 5)
    end
    return (x - y) / log(x / y)
end
