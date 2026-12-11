@inline function ln_mean(x, y)
    threshold = Int64(1.0)
    if abs(x - y) < threshold
        return x
    end
    return (x - y) / log(x / y)
end
