@inline function ln_mean(x, y)
    threshold = 1.0e-4
    z = (x - y) / (x + y)
    u = z * z
    if u < threshold
        return (x + y) / (2 * (1 + u / 3 + u * u / 5 + u * u * u / 7))
    else
        return (x - y) / log(x / y)
    end
end

@inline function inv_ln_mean(x, y)
    threshold = 1.0e-4
    z = (x - y) / (x + y)
    u = z * z
    if u < threshold
        return 2 * (1 + u / 3 + u * u / 5 + u * u * u / 7) / (x + y)
    else
        return log(x / y) / (x - y)
    end
end
