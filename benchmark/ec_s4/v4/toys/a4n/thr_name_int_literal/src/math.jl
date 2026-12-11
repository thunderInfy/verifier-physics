@inline function ln_mean(x, y)
    threshold = 1
    if abs(x - y) < threshold
        return x
    end
    return (x - y) / log(x / y)
end
