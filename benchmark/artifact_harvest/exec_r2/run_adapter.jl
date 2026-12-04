# Route (b), round 2: runs one Julia adapter (inside bubblewrap, no network) and writes its output as JSON, in the
# schema of exec_r2/run_adapter.py (status, form, positions, butcher, c, c_source, unmapped, all_non_c_mapped).
# Copied from exec_spike/run_adapter.jl; changes: that output schema, the sha256 of stmt_eval.jl and of this file in
# the output, no EXPLORATORY note. These are adapter outputs only: nothing here compares them with any record.
# usage: julia --project=<env> run_adapter.jl <adapter.jl> <source root at the record's commit> <out.json>
using SHA
include(joinpath(@__DIR__, "stmt_eval.jl"))
using .StmtEval

r2entry(e) = (d = Dict{String,Any}("value" => e["value"], "kind" => e["float"] ? "double" : "exact",
                                   "type" => e["type"]); e["float"] && (d["repr"] = e["repr"]); d)

function normalise!(a)
    haskey(a, "reading") || return a
    r = pop!(a, "reading")
    form = a["form"]
    tab = r[form]
    a["positions"] = Dict{String,Any}(k => r2entry(v) for (k, v) in tab if !startswith(k, "c["))
    c = Dict{String,Any}(k => r2entry(v) for (k, v) in tab if startswith(k, "c["))
    a["c"] = isempty(c) ? nothing : c
    isempty(c) && (a["c_source"] = nothing)
    a["butcher"] = Dict{String,Any}(k => r2entry(v) for (k, v) in r["butcher"])
    a["unmapped"] = Dict{String,Any}()
    a["all_non_c_mapped"] = true
    haskey(r, "eltypes") && (a["eltypes"] = r["eltypes"])
    haskey(r, "tuple") && (a["tuple"] = [r2entry(v) for v in r["tuple"]])
    return a
end

adapter, src, out = ARGS[1], ARGS[2], ARGS[3]
include(adapter)
arts = [normalise!(a) for a in extract(src)]
res = Dict{String,Any}(
    "route" => "b", "repository" => REPOSITORY, "commit" => COMMIT,
    "adapter" => "benchmark/artifact_harvest/exec_r2/adapters/" * basename(adapter),
    "adapter_sha256" => bytes2hex(open(sha256, adapter)),
    "stmt_eval_sha256" => bytes2hex(open(sha256, joinpath(@__DIR__, "stmt_eval.jl"))),
    "run_adapter_sha256" => bytes2hex(open(sha256, @__FILE__)),
    "julia" => string(VERSION), "artifacts" => arts)
open(out, "w") do io
    write(io, StmtEval.json(res), "\n")
end
