@inline function ln_mean(x, y)
    if abs(x - y) < 1
        return x
    end
    return (x - y) / log(x / y)
end
