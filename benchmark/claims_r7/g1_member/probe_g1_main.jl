# Round 7, G1: the main of run_probe_g1.jl, as a function of the Trixi module TR (Trixi.jl in the probe; a test double
# in tests/test_probe_g1_member_r7.py). Needs StepProbe (module), member_hash.jl and member_hook.jl in Main.
#
# The body is run_probe.jl's main (benchmark/stepmap/julia/run_probe.jl, pinned, not edited), line for line; every
# added or changed line ends in "# G1" (the test checks this). Additions: the "member used" hooks installed on TR before
# the adapter is included; after the include, the adapter's MEMBER read and hashed with member_hash.jl's function (the
# one member.jl uses), and <dir of OUT>/member_g1.json (+ member_adapter.bin, the hashed bytes) written before any step
# (stage "loaded") and again after the trace (stage "traced", with the PERK objects the step code ran with). The hook
# files are glue, as the runner is in run_probe.jl: their frames are never a raise site.

const G1_GLUE = String[abspath(MEMBER_HOOK_FILE), abspath(joinpath(@__DIR__, "member_hash.jl")),
                       abspath(@__FILE__), abspath(joinpath(@__DIR__, "run_probe_g1.jl"))]

function g1_main(args, TR::Module)
    out = args[1]
    length(args) == 2 || error("run_probe_g1.jl: exactly one adapter file")  # G1
    dir = dirname(abspath(out))  # G1
    install_member_hooks!(TR)  # G1
    open(out, "w") do io
        for file in args[2:end]
            path = abspath(file)
            m = Module(:Fixture)
            Core.eval(m, :(using LinearAlgebra))
            Base.include(m, path)
            getm(name) = Base.invokelatest(getfield, m, name)
            step = getm(:step)
            as_float = Base.invokelatest(isdefined, m, :AS_FLOAT) ? getm(:AS_FLOAT) : false
            rec, member, bytes = member_record(m)  # G1
            member_write(dir, rec, bytes, "loaded", nothing, StepProbe.trace_json)  # G1
            reset_member_observed!()  # G1
            tr = StepProbe.collect_trace((t, y, h, f) -> Base.invokelatest(step, t, y, h, f);
                                         shape=getm(:SHAPE), glue=G1_GLUE,  # G1: run_probe.jl's glue (the runner) plus the hook files
                                         as_float=as_float)
            member_write(dir, rec, nothing, "traced", member_observed_summary(member), StepProbe.trace_json)  # G1
            line = Dict{String,Any}("file" => path, "contract" => getm(:CONTRACT), "trace" => tr)
            println(io, StepProbe.trace_json(line))
            flush(io)
        end
    end
end
