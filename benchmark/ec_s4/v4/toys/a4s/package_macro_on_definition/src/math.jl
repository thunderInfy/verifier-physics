macro twice(ex)
    return esc(:(ln_mean(x, y) = 2 * (x - y) / log(x / y)))
end

@twice function ln_mean(x, y)
    z = (x - y) / (x + y)
    u = z * z
    if u < 1.0e-6
        return (x + y) / (2 + 2 * u / 3 + 2 * u * u / 5)
    end
    return (x - y) / log(x / y)
end
