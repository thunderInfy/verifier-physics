struct MyReal <: Real
    v::Float64
end

@inline function ln_mean(x::MyReal, y::MyReal)
    z = (x - y) / (x + y)
    u = z * z
    if u < 1.0e-4
        return (x + y) / (2 + 2 * u / 3 + 2 * u * u / 5)
    end
    return (x - y) / log(x / y)
end

@inline function ln_mean(x::Real, y::Real)
    z = (x - y) / (x + y)
    u = z * z
    if u < 1.0e-4
        return (x + y) / (2 + 2 * u / 3 + 2 * u * u / 5)
    end
    return (x - y) / log(x / y)
end
