# Round 6 probe-typed smoke call, inner runner (Julia adapters). Run by smoke_r6.py under benchmark/stepmap/sb.sh with
# the repository's package environment:  julia --startup-file=no [--project=ENV] smoke_typed_run.jl ADAPTER.jl OUT.json
#
# Includes the adapter into a fresh module and makes ONE probed call, StepProbe.probe_once, at the probe's first
# (t, h) pair: the state is the probe's (a LinearForm, or a Vector of them for SHAPE (n,)), f is the probe's tagging
# right-hand side, t and h are the probe's exact numbers (Float64 if the adapter sets AS_FLOAT = true, as
# run_probe.jl reads it). These are the element and state types the stage B probe passes.
# FAIL iff the call ends in an error that is not the probe's own stop (a ProbeRaise or the budget are the probe
# reading the code, not a failure of the adapter), or the template's construction log (adapter_construction_errors.txt
# in the working directory) gained a line: a raise inside the code's constructors is caught by the template and logged
# there (harvest.construction_failure reads the same file). Writes {stage, ok, called, probe_stopped,
# construction_logged, traceback}; no value of the state, the output, t, h or anything else numeric.
include(joinpath(@__DIR__, "..", "stepmap", "julia", "StepProbe.jl"))
using .StepProbe

const MAX_TB = 20000
const CONSTRUCTION_LOG = "adapter_construction_errors.txt"

function jstr(s::AbstractString)
    io = IOBuffer()
    print(io, '"')
    for c in s
        if c == '"'
            print(io, "\\\"")
        elseif c == '\\'
            print(io, "\\\\")
        elseif c == '\n'
            print(io, "\\n")
        elseif c == '\r'
            print(io, "\\r")
        elseif c == '\t'
            print(io, "\\t")
        elseif c < ' '
            print(io, "\\u", lpad(string(UInt32(c), base=16), 4, '0'))
        else
            print(io, c)
        end
    end
    print(io, '"')
    String(take!(io))
end
jval(x::Nothing) = "null"
jval(x::Bool) = x ? "true" : "false"
jval(x::AbstractString) = jstr(x)

function cut(s)
    length(s) <= MAX_TB && return s
    h = MAX_TB ÷ 2
    return first(s, h) * "\n[... cut ...]\n" * last(s, h)
end

nlog() = isfile(CONSTRUCTION_LOG) ? count(!isempty, readlines(CONSTRUCTION_LOG)) : 0

function main(args)
    adapter, out = args[1], args[2]
    res = Dict{String,Any}("stage" => "load", "ok" => false, "called" => false, "probe_stopped" => nothing,
                           "construction_logged" => nothing, "traceback" => nothing)
    try
        m = Module(:AdapterSmokeTyped)
        Core.eval(m, :(using LinearAlgebra))
        Base.include(m, abspath(adapter))
        getm(name) = Base.invokelatest(getfield, m, name)
        step = getm(:step)
        shape = getm(:SHAPE)
        as_float = Base.invokelatest(isdefined, m, :AS_FLOAT) ? getm(:AS_FLOAT) : false
        tb = Ref{Union{Nothing,String}}(nothing)
        wrapped = function (t, y, h, f)
            try
                return Base.invokelatest(step, t, y, h, f)
            catch e
                if !(e isa StepProbe.ProbeRaise || e isa StepProbe.BudgetHit)
                    tb[] = sprint(showerror, e, catch_backtrace())
                end
                rethrow()
            end
        end
        before = nlog()
        res["stage"] = "call"
        t, h = StepProbe.PAIRS[1]
        r = StepProbe.probe_once(wrapped, StepProbe.tf(t, as_float), StepProbe.tf(h, as_float), shape)
        res["called"] = true
        res["stage"] = "check"
        res["probe_stopped"] = r["raise"] !== nothing || r["budget"]
        res["construction_logged"] = nlog() > before
        if r["error"] !== nothing
            res["traceback"] = cut(something(tb[], r["error"]))
        elseif res["construction_logged"]
            res["traceback"] = "construction failed under the probe's types: " *
                               last(filter(!isempty, readlines(CONSTRUCTION_LOG))) * "\n"
        else
            res["ok"] = true
        end
    catch e
        res["traceback"] = cut(sprint(showerror, e, catch_backtrace()))
    end
    open(out, "w") do io
        ks = sort(collect(keys(res)))
        println(io, "{")
        for (i, k) in enumerate(ks)
            println(io, " ", jstr(k), ": ", jval(res[k]), i < length(ks) ? "," : "")
        end
        println(io, "}")
    end
end

main(ARGS)
