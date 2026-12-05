# Probe Julia step maps and write their traces (one JSON object per line). Usage:
#   julia --startup-file=no run_probe.jl OUT.jsonl FILE.jl ...
# Each FILE.jl is included into a fresh module and must define step(t, y, h, f) (returning y_next or the
# increment), CONTRACT ("state" or "increment") and SHAPE (nothing for a scalar state, (n,) for a vector). Optional
# AS_FLOAT = true passes t and h as Float64. Each line: {"file", "contract", "trace"}; the trace is
# physverify.stepmap.recognise.collect's format, analysed on the Python side (benchmark/stepmap/fixtures.py,
# run_julia_maps.py).
include(joinpath(@__DIR__, "StepProbe.jl"))
using .StepProbe

function main(args)
    out = args[1]
    open(out, "w") do io
        for file in args[2:end]
            path = abspath(file)
            m = Module(:Fixture)
            Core.eval(m, :(using LinearAlgebra))
            Base.include(m, path)
            getm(name) = Base.invokelatest(getfield, m, name)
            step = getm(:step)
            as_float = Base.invokelatest(isdefined, m, :AS_FLOAT) ? getm(:AS_FLOAT) : false
            tr = StepProbe.collect_trace((t, y, h, f) -> Base.invokelatest(step, t, y, h, f);
                                         shape=getm(:SHAPE), glue=String[abspath(@__FILE__)],
                                         as_float=as_float)
            line = Dict{String,Any}("file" => path, "contract" => getm(:CONTRACT), "trace" => tr)
            println(io, StepProbe.trace_json(line))
            flush(io)
        end
    end
end

main(ARGS)
