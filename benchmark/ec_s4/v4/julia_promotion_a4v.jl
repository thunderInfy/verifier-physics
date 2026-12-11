# EC s4 v4, A4 amendment 20261211T165642Z (the threshold is the value the comparison executes with), part 8: the
# Julia promotion and comparison checks C1-C21 and the scope check S1. Output: out/a4/JULIA_PROMOTION_A4V.txt.
#   ~/office-persist/julia/bin/julia --startup-file=no benchmark/ec_s4/v4/julia_promotion_a4v.jl
using Printf
using InteractiveUtils
d = 1//10000
f64 = 1.0e-4
R(x) = Rational{BigInt}(x)
println("VERSION ", VERSION)
println("C1 typeof(1.0e-4), typeof(1.0f-4): ", typeof(1.0e-4), " ", typeof(1.0f-4))
println("C2 fl64(1.0e-4) > 1//10000: ", R(f64) > d, "; hex ", @sprintf("%a", f64), "; exact ", string(BigFloat(f64; precision=400)))
println("C3 1.0f-4 < 1//10000: ", R(1.0f-4) < d, "; hex ", @sprintf("%a", Float64(1.0f-4)), "; Float32(1.0e-4) === 1.0f-4: ", Float32(1.0e-4) === 1.0f-4)
println("C4 promote_type with Float64: Float16 ", promote_type(Float16, Float64), ", Float32 ", promote_type(Float32, Float64), ", BigFloat ", promote_type(BigFloat, Float64))
println("C5 promote_type Float32,Float32 ", promote_type(Float32, Float32), "; Float16,Float32 ", promote_type(Float16, Float32), "; BigFloat,Float32 ", promote_type(BigFloat, Float32))
println("C6 which <(BigFloat, Float64): ", @which big(1.0) < 1.0e-4)
println("C7 which <(BigFloat, Float32): ", @which big(1.0) < 1.0f-4)
for prec in (256, 20)
    setprecision(BigFloat, prec) do
        q = BigFloat(1) / 10000
        println("C8 prec $prec: q = BigFloat(1)/10000: q < 1.0e-4 (series branch): ", q < 1.0e-4, "; q >= 1//10000 exactly: ", R(q) >= d)
        for (name, r) in (("fl64 - 2^-80", R(f64) - big(1) // big(2)^80), ("fl64", R(f64)), ("fl64 + 2^-80", R(f64) + big(1) // big(2)^80))
            qq = BigFloat(r)
            println("C9 prec $prec $name: qq < 1.0e-4: ", qq < 1.0e-4, "; exact Rational(qq) < fl64: ", R(qq) < R(f64))
        end
        println("C10 prec $prec: BigFloat(1.0e-4) == fl64 exactly: ", R(BigFloat(1.0e-4)) == R(f64))
    end
end
q32 = nextfloat(Float32(1.0e-4))
println("C11 Float32 q = nextfloat(fl32(1e-4)) < 1.0e-4: ", q32 < 1.0e-4, "; exact: ", R(q32) < R(f64))
q32b = Float32(1.0e-4)
println("C12 Float32 q = fl32(1e-4) < 1.0e-4: ", q32b < 1.0e-4, "; exact: ", R(q32b) < R(f64), "; q < 1.0f-4: ", q32b < 1.0f-4)
println("C13 Float64 q = Float64(1.0f-4) < 1.0f-4: ", Float64(1.0f-4) < 1.0f-4, "; prevfloat < 1.0f-4: ", prevfloat(Float64(1.0f-4)) < 1.0f-4)
q16 = Float16(1.0e-4)
println("C14 Float16 q = ", q16, " < 1.0e-4: ", q16 < 1.0e-4, "; exact: ", R(q16) < R(f64))
println("C15 Rational 1//10000 < 1.0e-4: ", (1 // 10000) < 1.0e-4, " (exact true); which: ", @which((1 // 10000) < 1.0e-4))
println("C16 Float16(2048) < 2049: ", Float16(2048) < 2049, " (exact true); which: ", @which(Float16(2048) < 2049))
println("C17 Float32(16777216) < 16777217: ", Float32(16777216) < 16777217, " (exact true)")
println("C18 Float64 2^53 < 2^53+1 (Int): ", 2.0^53 < 2^53 + 1, " (exact true)")
println("C19 0.5 exact: ", R(0.5) == 1 // 2, "; Float32(0.5) == 0.5: ", Float32(0.5) == 0.5, "; 0.5f0 == 1//2: ", R(0.5f0) == 1 // 2)
println("C20 1.0e-6 hex ", @sprintf("%a", 1.0e-6), "; 1.0e-3 hex ", @sprintf("%a", 1.0e-3), "; 1.0e-8 hex ", @sprintf("%a", 1.0e-8))
println("C21 1.0e-6 > 1//10^6: ", R(1.0e-6) > 1 // 10^6, "; 1.0e-3 > 1//1000: ", R(1.0e-3) > 1 // 1000, "; 1.0e-8 > 1//10^8: ", R(1.0e-8) > 1 // 10^8)
# S1: a `global` declaration in a branch makes the name the module's global for the whole method
threshold = 0.5
function f_scope(u)
    threshold = 1.0e-6
    if u < threshold
        global threshold
        return "series"
    end
    return "log"
end
println("S1 f(1e-3) = ", f_scope(1e-3), "; f(0.1) = ", f_scope(0.1), "; top-level threshold now ", threshold)
