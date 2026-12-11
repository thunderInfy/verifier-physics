abs(v) = v

@inline function ln_mean(x, y)
    if abs(x - y) < 1.0e-8
        return x
    end
    return (x - y) / log(x / y)
end
