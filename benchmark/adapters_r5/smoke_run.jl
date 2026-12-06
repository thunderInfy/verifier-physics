# Round 5 smoke check, inner runner (Julia adapters). Run by smoke.py under benchmark/stepmap/sb.sh with the
# repository's package environment:  julia --startup-file=no [--project=ENV] smoke_run.jl ADAPTER.jl OUT.json
#
# Includes the adapter into a fresh module, builds the state (Float64: 1.0 for SHAPE nothing, else ones(SHAPE)) and
# makes ONE call step(0.0, y, 0.125, f) with the zero right-hand side f(t, u) = zero(u). Writes {stage, ok,
# constructs, called, returned, shape_ok, finite, contract_declared, traceback} and no value of the state, the output
# or anything else numeric (s15 CLARIFICATION, ADAPTER BLINDNESS). Julia stack traces list file:line, not source.
const T0, DT = 0.0, 0.125
const MAX_TB = 20000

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

function main(args)
    adapter, out = args[1], args[2]
    res = Dict{String,Any}("stage" => "load", "ok" => false, "constructs" => false, "called" => false,
                           "returned" => nothing, "shape_ok" => nothing, "finite" => nothing,
                           "contract_declared" => nothing, "traceback" => nothing)
    try
        m = Module(:AdapterSmoke)
        Core.eval(m, :(using LinearAlgebra))
        Base.include(m, abspath(adapter))
        getm(name) = Base.invokelatest(getfield, m, name)
        c = Base.invokelatest(isdefined, m, :CONTRACT) ? getm(:CONTRACT) : nothing
        res["contract_declared"] = c isa AbstractString ? String(c) : nothing
        step = getm(:step)
        shape = getm(:SHAPE)
        res["stage"] = "state"
        y = shape === nothing ? 1.0 : ones(Float64, shape...)
        f = (t, u) -> zero(u)
        res["constructs"] = true
        res["stage"] = "call"
        o = Base.invokelatest(step, T0, y, DT, f)
        res["called"] = true
        res["stage"] = "check"
        res["returned"] = o isa Number ? "scalar" : string(nameof(typeof(o)))
        res["shape_ok"] = shape === nothing ? (o isa Number) : (o isa AbstractArray && size(o) == Tuple(shape))
        res["finite"] = res["shape_ok"] && (o isa Number ? isfinite(o) : all(isfinite, o))
        res["ok"] = res["shape_ok"] && res["finite"]
        if !res["ok"]
            res["traceback"] = "smoke check: output " * (res["shape_ok"] ? "not finite" : "not shape-correct") *
                               " (returned " * res["returned"] * ", SHAPE " * repr(shape) * ")\n"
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
