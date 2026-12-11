@inline function ln_mean(x, y)
    z = (x - y) / (x + y)
    u = z * z
    if u < 1.0e-6
        s = 0.0
        for k in 0:2
            s = s + 2 * u^k / (2 * k + 1)
        end
        return (x + y) / s
    end
    return (x - y) / log(x / y)
end
