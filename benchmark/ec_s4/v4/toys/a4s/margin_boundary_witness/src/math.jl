@inline function ln_mean(x, y)
    u = (x - y)^2 / (x + y)^2
    if u <= 0.7511111111111111
        return (x + y) / (2 + 2 * u / 3 + 2 * u * u / 5)
    end
    return (x - y) / log(x / y)
end
