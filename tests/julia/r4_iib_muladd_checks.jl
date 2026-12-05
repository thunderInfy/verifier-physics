# s14 R4-(ii-b) (2)/(6) checks for muladd on the probe's form type (benchmark/stepmap/julia/StepProbe.jl, LinearForm).
# Run by tests/test_r4_iib_muladd.py: julia --startup-file=no r4_iib_muladd_checks.jl; exits non-zero on any failure.
# For every scalar kind (ExactNum, Int, Rational, Float64) and both operand orders the diagnosis shows (scalar x form
# + form, form x scalar + form), muladd and the unfused a * x + y give the same coefficients, the same floating-point
# metadata (n, S, fp per basis element) and the same used_float flag on the run.
using Test
include(joinpath(@__DIR__, "..", "..", "benchmark", "stepmap", "julia", "StepProbe.jl"))
using .StepProbe
const SP = StepProbe
const Q = Rational{BigInt}

newrun() = SP.Run(:strict, false, nothing, String[], Any[], Any[], false, Int[])
form(run, cm) = SP.mkform(Dict{SP.Basis,Q}(b => Q(v) for (b, (v, _)) in cm), run,
                          Dict{SP.Basis,SP.Meta}(b => m for (b, (_, m)) in cm))
metas(f) = Dict(b => (m.n, m.S, m.fp) for (b, m) in f.meta)
same(f, g) = f isa SP.LinearForm && g isa SP.LinearForm && f.coef == g.coef && metas(f) == metas(g)

# the two forms, built afresh on each run: x has an fp-carrying coefficient so the metadata path is not trivial
function operands(run)
    x = form(run, Dict(("y",) => (1, SP.exact_meta(1)), ("k", 1) => (Q(1, 10), SP.float_meta(Q(0.1)))))
    y = form(run, Dict(("y",) => (Q(1, 3), SP.exact_meta(Q(1, 3))), ("k", 2) => (2, SP.exact_meta(2))))
    return x, y
end
scalars(run) = (("ExactNum", SP.ExactNum(Q(2, 7), run)), ("Int", 3), ("Rational", 2 // 7), ("Float64", 0.1),
                ("Float64 dyadic", 0.375))

@testset "R4-(ii-b) LinearForm muladd" begin
    @testset "only the two combinations are defined on forms" begin
        sigs = [m.sig for m in methods(muladd) if occursin("LinearForm", string(m.sig))]
        @test length(sigs) == 2
        @test any(s -> s <: Tuple{typeof(muladd),Real,SP.LinearForm,SP.LinearForm}, sigs)
        @test any(s -> s <: Tuple{typeof(muladd),SP.LinearForm,Real,SP.LinearForm}, sigs)
        # no ambiguity involves a form muladd (the module has older ambiguities with Base's Complex methods)
        formmuladd(m) = m.name == :muladd && occursin("LinearForm", string(m.sig))
        @test !any(formmuladd(p[1]) || formmuladd(p[2]) for p in detect_ambiguities(SP; recursive=true))
    end
    for (name, _) in scalars(newrun()), order in (:scalar_first, :form_first)
        @testset "$name, $order" begin
            r1, r2 = newrun(), newrun()
            (x1, y1), (x2, y2) = operands(r1), operands(r2)
            a1 = Dict(scalars(r1))[name]
            a2 = Dict(scalars(r2))[name]
            fused = order == :scalar_first ? muladd(a1, x1, y1) : muladd(x1, a1, y1)
            plain = order == :scalar_first ? a2 * x2 + y2 : x2 * a2 + y2
            @test same(fused, plain)
            @test fused.run === r1
            @test r1.used_float == r2.used_float
            @test r1.used_float == startswith(name, "Float64")
            yv = fused.coef[("y",)]
            if name == "Float64"   # the double nearest 0.1 enters exactly as that double, flagged fp
                @test yv == Q(0.1) + Q(1, 3)
                @test fused.meta[("y",)].fp && fused.meta[("k", 1)].fp && !fused.meta[("k", 2)].fp
            elseif name != "Float64 dyadic"   # exact scalar: the y coefficient stays exact (no fp, no rounding)
                m = fused.meta[("y",)]
                @test (m.n, m.S, m.fp) == (0, yv, false)
            end
        end
    end
    @testset "through the probe: muladd and the unfused step give the same trace" begin
        fused_step(t, y, h, f) = muladd(0.1, h * f(t, y), muladd(y, 2 // 3, 1 // 3 * y))
        plain_step(t, y, h, f) = 0.1 * (h * f(t, y)) + (y * (2 // 3) + 1 // 3 * y)
        exact_fused(t, y, h, f) = muladd(1 // 2, h * f(t, y), muladd(y, 3, -2 * y))
        exact_plain(t, y, h, f) = 1 // 2 * (h * f(t, y)) + (y * 3 + -2 * y)
        @test SP.trace_json(SP.collect_trace(fused_step)) == SP.trace_json(SP.collect_trace(plain_step))
        @test SP.trace_json(SP.collect_trace(exact_fused)) == SP.trace_json(SP.collect_trace(exact_plain))
        tf, te = SP.collect_trace(fused_step), SP.collect_trace(exact_fused)
        @test all(p["status"] == "ok" for p in vcat(tf["pairs"], te["pairs"]))
        @test all(p["used_float"] for p in tf["pairs"])
        @test !any(p["used_float"] for p in te["pairs"])
    end
end
