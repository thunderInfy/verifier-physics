@inline function ln_mean(x, y)
    anchor = 1
    d = oftype(anchor, x - y)
    if abs(d) < 0.125
        return x
    end
    return d / log(x / y)
end
