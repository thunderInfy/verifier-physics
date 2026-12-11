@inline function ln_mean(x, y)
    r = Ref(0.0)
    bump = () -> (r[] += 1.0)
    t = bump()
    z = (x - y) / (x + y)
    u = z * z
    if u < 1.0e-6
        return (x + y) / (2 + 2 * u / 3 + 2 * u * u / 5)
    end
    return (x - y) / log(x / y)
end
