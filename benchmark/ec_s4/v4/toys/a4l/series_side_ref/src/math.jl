@inline function ln_mean(x, y)
    z = (x - y) / (x + y)
    u = z * z
    if u < 1.0e-6
        s = Ref(u)
        return (x + y) / (2 + 2 * s[] / 3)
    end
    return (x - y) / log(x / y)
end
