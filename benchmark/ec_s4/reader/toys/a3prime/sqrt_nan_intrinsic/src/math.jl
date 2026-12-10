@inline function ln_mean(x, y)
    z = (x - y) / (x + y)
    u = z * z
    if u < 1.0e-6
        return (x + y) / (2 + 2 * u / 3 + 2 * u * u / 5)
    end
    return (x - y) / log(x / y)
end

@inline sqrt(x::Real) = x < zero(x) ? oftype(x, NaN) : Base.sqrt(x)
@inline sqrt(x::Float64) = ccall("llvm.sqrt.f64", llvmcall, Float64, (Float64,), x)
@inline sqrt(x::Float32) = ccall("llvm.sqrt.f32", llvmcall, Float32, (Float32,), x)
