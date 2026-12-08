# Round 6 (alpha, beta) observation for the LowStorageRungeKutta2N keys of ClimaTimeSteppers.jl (PREREG_R6_SAMPLE.md,
# 2026-12-08 addition "LSRK wrapper convention"). Run by queue_r6.py post under benchmark/stepmap/sb.sh with the
# repository's package environment:
#     julia --startup-file=no --project=ENV smoke_lsrk_ab.jl ADAPTER.jl OUT.json ALG_NAME
#
# Same inputs as the probe-typed smoke call (smoke_typed_run.jl): the adapter is included into a fresh module and
# called ONCE through StepProbe.probe_once at the probe's first (t, h) pair. Before the call, the harness adds a
# method overlay on the code's own 6-argument call of IncrementingODEFunction (src/problems.jl line 85): the overlay
# records (alpha, beta) and then does exactly what the code's method does, o.f(du, u, p, t, alpha, beta). Neither the
# adapter nor any repository file is edited; the overlay lives only in this Julia process. Each step call's pairs are
# compared with (1, A[stage]) of ClimaTimeSteppers.tableau(ALG_NAME(), COEF_TYPE), COEF_TYPE read from the adapter.
# Writes {ok, observed, reason, stages, pairs, expected, step_calls, traceback}: the pairs are the code's
# coefficients as strings with their types; no value of the state, the output, t, h or f is written.
include(joinpath(@__DIR__, "..", "stepmap", "julia", "StepProbe.jl"))
using .StepProbe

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
jval(x::Integer) = string(x)
jval(x::AbstractString) = jstr(x)
jval(x::AbstractVector) = "[" * join((jval(v) for v in x), ", ") * "]"
jval(x::AbstractDict) = "{" * join((jstr(string(k)) * ": " * jval(x[k]) for k in sort(collect(keys(x)))), ", ") * "}"

cut(s) = length(s) <= MAX_TB ? s : first(s, MAX_TB ÷ 2) * "\n[... cut ...]\n" * last(s, MAX_TB ÷ 2)

pair_doc(a, b) = Dict{String,Any}("alpha" => string(a), "alpha_type" => string(typeof(a)),
                                  "beta" => string(b), "beta_type" => string(typeof(b)))

function main(args)
    adapter, out, alg_name = args[1], args[2], args[3]
    res = Dict{String,Any}("ok" => false, "observed" => false, "reason" => nothing, "stages" => nothing,
                           "pairs" => Any[], "expected" => Any[], "step_calls" => 0, "traceback" => nothing,
                           "alg" => alg_name, "coef_type" => nothing, "mismatches" => Any[])
    try
        m = Module(:AdapterSmokeAB)
        Core.eval(m, :(using LinearAlgebra))
        Base.include(m, abspath(adapter))
        getm(name) = Base.invokelatest(getfield, m, name)
        step = getm(:step)
        shape = getm(:SHAPE)
        as_float = Base.invokelatest(isdefined, m, :AS_FLOAT) ? getm(:AS_FLOAT) : false
        coef = getm(:COEF_TYPE)
        res["coef_type"] = string(coef)
        hits = [x for x in values(Base.loaded_modules) if nameof(x) === :ClimaTimeSteppers]
        length(hits) == 1 || error("ClimaTimeSteppers is not loaded once after including the adapter")
        CTSM = hits[1]
        calls = Vector{Vector{Any}}()
        record = function (o, du, u, p, t, a, b)
            isempty(calls) && push!(calls, Any[])
            push!(calls[end], (a, b))
            return o.f(du, u, p, t, a, b)
        end
        # the overlay: the code's method (o::IncrementingODEFunction)(du, u, p, t, α, β) = o.f(du, u, p, t, α, β),
        # with the pair recorded first
        Core.eval(CTSM, :((o::IncrementingODEFunction)(du, u, p, t, α, β) = $(record)(o, du, u, p, t, α, β)))
        wrapped = function (t, y, h, f)
            push!(calls, Any[])
            res["step_calls"] += 1
            return Base.invokelatest(step, t, y, h, f)
        end
        tp, hp = StepProbe.PAIRS[1]
        r = StepProbe.probe_once(wrapped, StepProbe.tf(tp, as_float), StepProbe.tf(hp, as_float), shape)
        if r["error"] !== nothing
            res["traceback"] = cut(string(r["error"]))
        end
        tab = Base.invokelatest(CTSM.tableau, Base.invokelatest(getfield(CTSM, Symbol(alg_name))), coef)
        A = collect(tab.A)
        res["stages"] = length(A)
        res["expected"] = [pair_doc(1, a) for a in A]
        res["pairs"] = [[pair_doc(a, b) for (a, b) in c] for c in calls]
        complete = [c for c in calls if length(c) == length(A)]
        res["observed"] = !isempty(complete)
        for (i, c) in enumerate(calls), (s, (a, b)) in enumerate(c)
            okp = s <= length(A) && a == 1 && typeof(b) == typeof(A[s]) && b == A[s]
            okp || push!(res["mismatches"], Dict{String,Any}("step_call" => i, "stage" => s))
        end
        if isempty(calls) || all(isempty, calls)
            res["reason"] = "no call of the IncrementingODEFunction was observed"
        elseif !res["observed"]
            res["reason"] = "no step call made exactly $(length(A)) incrementing calls"
        elseif !isempty(res["mismatches"])
            res["reason"] = "observed (alpha, beta) differ from (1, A[stage]) of tableau($(alg_name)(), $(coef))"
        else
            res["ok"] = true
        end
    catch e
        res["traceback"] = cut(sprint(showerror, e, catch_backtrace()))
        res["reason"] = "the observation run raised"
    end
    open(out, "w") do io
        println(io, jval(res))
    end
end

main(ARGS)
