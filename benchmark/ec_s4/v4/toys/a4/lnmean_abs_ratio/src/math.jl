@inline function ln_mean(x, y)
    if abs(x / y - 1) < 1.0e-3
        return (x + y) / 2
    end
    return (x - y) / log(x / y)
end
