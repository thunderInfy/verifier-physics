@inline function ln_mean(x, y)
    threshold = 1.0e-6
    z = (x - y) / (x + y)
    u = z * z
    if u < threshold
        return let threshold = 0.5
            (x + y) / (2 + 2 * u / 3 + 2 * u * u / 5)
        end
    end
    return (x - y) / log(x / y)
end
