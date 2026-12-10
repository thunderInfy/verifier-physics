@inline function ln_mean(x, y)
    z = (x - y) / (x + y)
    u = z * z
    if u < 1.0e-6
        return (x + y) / (2 + 2 * u / 3 + 2 * u * u / 5)
    end
    return (x - y) / log(x / y)
end

@static if _PREFERENCE_SQRT == "sqrt_NaN"
    @inline sqrt(x::Real) = x < zero(x) ? oftype(x, NaN) : Base.sqrt(x)
else
    @inline sqrt(x::Real) = 2 * Base.sqrt(x)
end
