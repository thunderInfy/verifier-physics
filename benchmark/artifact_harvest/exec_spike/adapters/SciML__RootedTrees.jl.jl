# EXPLORATORY adapter (execution-extraction spike, not a round-2 result): RootedTrees.jl Butcher tables.
#
# Source: git archive of SciML/RootedTrees.jl at the record's commit 0242c75c60cfa055015d81006060893b8a78bde9,
# developed into a fresh environment (dependencies resolved by Pkg at install time) plus StaticArrays (a test
# dependency the test file loads).
#
# Method: statement evaluation (stmt_eval.jl). For each artifact the cited statements are parsed from the file at the
# commit and evaluated unchanged in a fresh module that has run `using RootedTrees` (and `using StaticArrays` for the
# test file, as its line 3 does). The last statement is the repository's own constructor call
# `RungeKuttaMethod(A, b)` (src/time_integration_methods.jl at the commit); the adapter reads the stored fields
# .A, .b, .c of the resulting object. Nothing is replaced: these are tables, not step code.
#
# Not executable: src/precompile.jl lines 22-23 and 70-71 are inside comment blocks (every line starts with '#');
# evaluating them would mean uncommenting, i.e. editing the file.

const REPOSITORY = "SciML/RootedTrees.jl"
const COMMIT = "0242c75c60cfa055015d81006060893b8a78bde9"

# (artifact id, file, kind, statement start lines, object name, usings)
const ARTIFACTS = [
    ("T0001.1", "benchmark/benchmarks.jl", :stmt, [6, 12, 13], :rk4, [:RootedTrees]),
    ("T0009.1", "src/RootedTrees.jl", :stmt, [2105, 2106, 2107], :rk, [:RootedTrees]),
    ("T0013.1", "src/precompile.jl", :comment, [22, 23], nothing, []),
    ("T0013.2", "src/precompile.jl", :comment, [70, 71], nothing, []),
    ("T0015.1", "src/time_integration_methods.jl", :doctest, [26], :rk, [:RootedTrees]),
    ("T0019.1", "test/order_conditions_tests.jl", :stmt, [7, 8, 9], :rk, [:RootedTrees, :StaticArrays]),
    ("T0019.2", "test/order_conditions_tests.jl", :stmt, [26, 27, 28], :rk, [:RootedTrees, :StaticArrays]),
    ("T0019.3", "test/order_conditions_tests.jl", :stmt, [57], :ex_euler, [:RootedTrees, :StaticArrays]),
    ("T0019.4", "test/order_conditions_tests.jl", :stmt, [143, 144, 145], :rk_explicit, [:RootedTrees, :StaticArrays]),
    ("T0019.5", "test/order_conditions_tests.jl", :stmt, [172, 178, 184], :rk_explicit, [:RootedTrees, :StaticArrays]),
    ("T0019.6", "test/order_conditions_tests.jl", :stmt, [218, 219, 220], :rk, [:RootedTrees, :StaticArrays]),
]

function extract(src)
    out = Any[]
    for (aid, file, kind, lines, obj, usings) in ARTIFACTS
        path = joinpath(src, file)
        if kind == :comment
            push!(out, Dict{String,Any}("artifact_id" => aid, "executable" => false, "method" => nothing,
                "calls" => ["$file:$l" for l in lines],
                "bucket" => "not code: commented out",
                "reason" => "$file:$(first(lines))-$(last(lines)) are inside a comment block (each line starts with '#'); no tool runs them; evaluating them needs an edit"))
            continue
        end
        stmts = kind == :doctest ? StmtEval.doctest_inputs(path, lines) : StmtEval.statements_at(path, lines)
        found = sort(unique(first.(stmts)))
        found == sort(lines) || error("$aid: statements found on lines $found, expected $lines")
        mod = Module(Symbol("adapter_", replace(aid, "." => "_")))
        for u in usings
            Core.eval(mod, :(using $u))
        end
        StmtEval.eval_statements(mod, stmts)
        rk = Core.eval(mod, obj)
        push!(out, Dict{String,Any}("artifact_id" => aid, "executable" => true,
            "method" => kind == :doctest ? "constructor (doctest input evaluated)" : "constructor (statements evaluated)",
            "calls" => vcat(["$file:$l" for l in lines], ["src/time_integration_methods.jl RungeKuttaMethod (fields A, b, c)"]),
            "statements" => [string(e) for (_, e) in stmts],
            "replaced" => "nothing",
            "reading" => Dict{String,Any}("butcher" => Base.invokelatest(StmtEval.tableau_reading, rk.A, rk.b, rk.c),
                                          "eltypes" => [string(eltype(rk.A)), string(eltype(rk.b)), string(eltype(rk.c))])))
    end
    return out
end
