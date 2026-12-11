@inline function ln_mean(x::Float64, y::Float64)
    z = (x - y) / (x + y)
    u = z * z
    if u < 1.0e-6
        return (x + y) / (2 + 2 * u / 3 + 2 * u * u / 5)
    end
    return (x - y) / log(x / y)
end

@inline function ln_mean(x::Real, y::Real)
    if abs(x / y - 1) < 1.0e-3
        return (x + y) / 2
    end
    return (x - y) / log(x / y)
end
