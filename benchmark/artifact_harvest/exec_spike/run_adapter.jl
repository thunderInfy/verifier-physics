# EXPLORATORY: runs one Julia adapter (inside bubblewrap, no network) and writes its readings as JSON.
# usage: julia --project=<env> run_adapter.jl <adapter.jl> <source root at the record's commit> <out.json>
using SHA
include(joinpath(@__DIR__, "stmt_eval.jl"))
using .StmtEval

adapter, src, out = ARGS[1], ARGS[2], ARGS[3]
include(adapter)
arts = extract(src)
res = Dict{String,Any}(
    "note" => "EXPLORATORY: execution-extraction spike output, not a round-2 result",
    "repository" => REPOSITORY, "commit" => COMMIT,
    "adapter" => "benchmark/artifact_harvest/exec_spike/adapters/" * basename(adapter),
    "adapter_sha256" => bytes2hex(open(sha256, adapter)),
    "julia" => string(VERSION), "artifacts" => arts)
open(out, "w") do io
    write(io, StmtEval.json(res), "\n")
end
