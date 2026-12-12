@inline function ln_mean(x, y)
    anchor = 1.0f0
    d = oftype(anchor, x - y)
    if abs(d) <= 0.25
        return 0.0
    end
    return (x - y) / log(x / y)
end
