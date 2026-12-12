@inline ln_mean(x::Float64, y::Float64) = ln_mean(promote(x, y)...)

@inline function ln_mean(x::Real, y::Real)
    z = (x - y) / (x + y)
    u = z * z
    if u < 1.0e-6
        return (x + y) / (2 + 2 * u / 3 + 2 * u * u / 5)
    end
    return (x - y) / log(x / y)
end
