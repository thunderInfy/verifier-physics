# Test driver (tests/test_probe_g1_member_r7.py): run_probe_g1.jl's code path (StepProbe, member_hash.jl,
# member_hook.jl, probe_g1_main.jl's g1_main) with the test double fake_trixi.jl as the Trixi module, on several
# adapters in one process. Usage:
#   julia --startup-file=no fake_g1_run.jl OUTROOT NAME1 ADAPTER1 [NAME2 ADAPTER2 ...]
# Writes OUTROOT/bitwise.json first: one Float64 step of a fixed member before the hooks exist and one after they are
# installed (the bit patterns of both results), then OUTROOT/NAME/trace.jsonl and member_g1.json per adapter.
const G1 = normpath(joinpath(@__DIR__, ".."))
include(normpath(joinpath(G1, "..", "..", "stepmap", "julia", "StepProbe.jl")))
using .StepProbe
include(joinpath(@__DIR__, "fake_trixi.jl"))
include(joinpath(G1, "member_hash.jl"))
include(joinpath(G1, "member_hook.jl"))
include(joinpath(G1, "probe_g1_main.jl"))

function one_step(alg)
    f! = (du, u, p, t) -> (du .= [-2.0 * u[1] + sin(t), u[1] - 0.5 * u[2]]; nothing)
    integ = Trixi.init([1.0, 0.25], alg, f!; t = 0.1, dt = 0.05)
    Trixi.step!(integ)
    return integ.u
end

const OUTROOT = ARGS[1]
mkpath(OUTROOT)
let alg = Trixi.PairedExplicitRK2(6, 0.7)
    before = one_step(alg)
    install_member_hooks!(Trixi)
    reset_member_observed!()
    after = Base.invokelatest(one_step, alg)
    seen = member_observed_summary(alg)
    reset_member_observed!()
    bits(v) = [string(reinterpret(UInt64, x); base = 16, pad = 16) for x in v]
    doc = Dict{String,Any}("before" => bits(before), "after" => bits(after), "observed_with_hook" => seen)
    open(io -> println(io, StepProbe.trace_json(doc)), joinpath(OUTROOT, "bitwise.json"), "w")
end

for i in 2:2:length(ARGS)
    d = joinpath(OUTROOT, ARGS[i])
    mkpath(d)
    g1_main([joinpath(d, "trace.jsonl"), ARGS[i + 1]], Trixi)
end
