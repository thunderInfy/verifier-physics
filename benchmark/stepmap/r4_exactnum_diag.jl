# s14 R4-(ii) (0) DIAGNOSIS driver: run one harvest template instance file (unchanged) the way StepProbe.probe_once
# runs it for the first pair (t = 1/2, h = 1/8, strict mode, ExactNum t and h, tagged f, form state), and print
# every exception being handled with its full stack trace. Base.current_exceptions() keeps the exception a template
# caught and re-raised as AdapterConstructionFailed, so the original failing call's trace is printed too.
# Not used by any scored run. Usage (as harvest.py runs a Julia map, under sb.sh in the repository's project):
#   bash sb.sh OUTDIR julia --startup-file=no --project=PROJECT r4_exactnum_diag.jl INSTANCE.jl
include(joinpath(@__DIR__, "julia", "StepProbe.jl"))
using .StepProbe
const SP = StepProbe

function main(args)
    path = abspath(args[1])
    m = Module(:Fixture)
    Core.eval(m, :(using LinearAlgebra))
    Base.include(m, path)
    getm(name) = Base.invokelatest(getfield, m, name)
    step, shape = getm(:step), getm(:SHAPE)
    t, h = SP.PAIRS[1]
    run = SP.Run(:strict, false, nothing, String[abspath(@__FILE__)], Any[], Any[], false, Int[])
    te, he = SP.ExactNum(t, run), SP.ExactNum(h, run)
    # as probe_once does once the probe has CURRENT_RUN (the R4-(ii) extension); the pinned probe has none
    isdefined(SP, :CURRENT_RUN) && (SP.CURRENT_RUN[] = run)
    println("instance: ", basename(path), "  t = ", t, "  h = ", h)
    try
        y = SP.fresh(run, "y", shape)
        out = Base.invokelatest(step, te, y, he, SP.Tagger(run, shape))
        println("STATUS: returned ", typeof(out), "; f calls: ", length(run.calls))
    catch
        println("STATUS: error; f calls before it: ", length(run.calls))
        for (i, (exc, bt)) in enumerate(Base.current_exceptions())
            println("---- exception ", i, " of ", length(Base.current_exceptions()))
            showerror(stdout, exc, bt)
            println()
        end
    end
    isempty(run.raises) || println("probe raises recorded: ", [sprint(showerror, r) for r in run.raises])
end

main(ARGS)
