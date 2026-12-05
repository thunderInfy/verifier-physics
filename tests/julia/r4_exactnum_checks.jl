# s14 R4-(ii) (3) negative tests for the probe's exact number type (benchmark/stepmap/julia/StepProbe.jl, ExactNum).
# Run by tests/test_r4_exactnum.py: julia --startup-file=no r4_exactnum_checks.jl; exits non-zero on any failure.
using Test
include(joinpath(@__DIR__, "..", "..", "benchmark", "stepmap", "julia", "StepProbe.jl"))
using .StepProbe
const SP = StepProbe
const Q = Rational{BigInt}

newrun() = SP.Run(:strict, false, nothing, String[], Any[], Any[], false, Int[])
en(v, run) = SP.ExactNum(Q(v), run)

@testset "R4-(ii) ExactNum" begin
    @testset "isapprox is exact equality, tolerances ignored" begin
        r = newrun()
        a, b = en(1 // 3, r), en(1 // 3 + 1 // big(10)^30, r)
        @test isapprox(a, a)
        @test isapprox(a, en(2 // 6, r))
        @test isapprox(a, 1 // 3) && isapprox(1 // 3, a)
        @test !isapprox(a, b; rtol=0.1)
        @test !isapprox(a, b; atol=1)
        @test !isapprox(a, b; rtol=0.5, atol=10, nans=true)
        @test !isapprox(en(1, r), 2; rtol=1)
        @test !r.used_float
        # a Float64 operand is recorded, and compared exactly (1/3 is not a double)
        @test !isapprox(a, 1 / 3; rtol=0.1)
        @test r.used_float
        @test isapprox(en(1 // 2, newrun()), 0.5)
    end
    @testset "sign, isfinite, decompose, iszero, comparisons exact" begin
        r = newrun()
        @test sign(en(-3 // 7, r)) isa SP.ExactNum && sign(en(-3 // 7, r)) == -1
        @test sign(en(0, r)) == 0 && sign(en(5 // 9, r)) == 1
        @test sign(en(-3 // 7, r)).run === r
        @test isfinite(en(10^30 // 7, r))
        @test Base.decompose(en(-3 // 8, r)) == (-3, 0, 8)
        @test iszero(en(0, r)) && !iszero(en(1 // big(2)^300, r))
        x, y = en(1 // 3, r), en(1 // 3 + 1 // big(2)^200, r)
        @test x < y && x <= y && !(y < x) && isless(x, y) && x != y && x == en(1 // 3, r)
        @test !(x == 1 / 3) && x == 1 // 3
        @test !r.used_float
    end
    @testset "construction and promotion: integers and rationals only, inside a run" begin
        @test_throws ArgumentError SP.ExactNum(1)                 # no probed call in progress
        r = newrun()
        SP.CURRENT_RUN[] = r
        try
            @test SP.ExactNum(-1) == -1 && SP.ExactNum(-1).run === r
            @test SP.ExactNum(3 // 4) == 3 // 4
            @test oftype(en(1, r), -1) == -1                      # the Base.sign path (number.jl:206)
            @test zero(SP.ExactNum) == 0 && one(SP.ExactNum) == 1
            @test promote(en(1 // 2, r), 3) isa Tuple{SP.ExactNum,SP.ExactNum}
            @test promote(en(1 // 2, r), 3 // 5) isa Tuple{SP.ExactNum,SP.ExactNum}
            @test_throws Exception promote(en(1 // 2, r), 0.5)    # no float promotion
            @test_throws MethodError SP.ExactNum(0.5)              # no float construction
        finally
            SP.CURRENT_RUN[] = nothing
        end
    end
    @testset "muladd is exact" begin
        r = newrun()
        @test muladd(en(1 // 3, r), en(1 // 7, r), en(1 // 5, r)) == 1 // 21 + 1 // 5
        @test muladd(en(1 // 3, r), 2, 1 // 5) == 2 // 3 + 1 // 5
        @test !r.used_float
        m = muladd(en(1 // 2, r), 0.1, en(0, r))
        @test m == Q(0.1) / 2 && r.used_float                     # the Float64 factor is recorded
    end
    @testset "through the probe: Trixi-like limiter and sign stay exact; a Float64 leak is still caught" begin
        exact_step(t, y, h, f) = begin
            tdir = sign(h)                                        # oftype(one(x), -1) inside
            isapprox(t + h, t + 10 * h; rtol=0.1) && error("tolerance honoured")
            y + h * tdir * f(muladd(h, 1 // 2, t), y)
        end
        tr = SP.collect_trace(exact_step)
        @test all(p["status"] == "ok" for p in tr["pairs"])
        @test !any(p["used_float"] for p in tr["pairs"])
        @test tr["pairs"][1]["calls"][1]["time"] == "9/16"        # t + h/2 at t = 1/2, h = 1/8
        leak_step(t, y, h, f) = y + h * f(muladd(h, 0.1, t), y)  # a Float64 enters the stage time
        tl = SP.collect_trace(leak_step)
        @test all(p["used_float"] for p in tl["pairs"])
        @test tl["pairs"][1]["calls"][1]["time_meta"][3] == true  # the time carries the fp flag
        approx_leak(t, y, h, f) = (isapprox(t, 0.1); y + h * f(t, y))
        @test SP.collect_trace(approx_leak)["pairs"][1]["used_float"]
    end
end
