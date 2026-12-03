# EXPLORATORY adapter (execution-extraction spike, not a round-2 result): ClimaTimeSteppers.jl explicit tableaus.
#
# Source: git archive of CliMA/ClimaTimeSteppers.jl at the record's commit 70702b2133e965d9c78f4d082e8b16a039b4efe1,
# developed into a fresh environment (dependencies resolved by Pkg at install time).
#
# Method: constructor. For each algorithm name the adapter calls the repository's own method
# `ExplicitTableau(::Name)` (src/solvers/explicit_tableaus.jl: SSP22Heuns 91-96, SSP33ShuOsher 104-113,
# RK4 122-132), which calls the keyword constructor (28-38: c defaults to row sums of a, b and c promoted
# together), which wraps each array in SparseCoeffs (27; src/utilities/sparse_coeffs.jl 9-15 stores the array in
# the field `coeffs`). The adapter reads tab.a.coeffs, tab.b.coeffs, tab.c.coeffs. Nothing is replaced.

const REPOSITORY = "CliMA/ClimaTimeSteppers.jl"
const COMMIT = "70702b2133e965d9c78f4d082e8b16a039b4efe1"

const ARTIFACTS = [
    ("T0007.1", :SSP22Heuns, "src/solvers/explicit_tableaus.jl:91-96"),
    ("T0007.2", :SSP33ShuOsher, "src/solvers/explicit_tableaus.jl:104-113"),
    ("T0007.3", :RK4, "src/solvers/explicit_tableaus.jl:122-132"),
]

function extract(src)
    mod = Module(:adapter_cts)
    Core.eval(mod, :(using ClimaTimeSteppers))
    out = Any[]
    for (aid, name, cite) in ARTIFACTS
        tab = Core.eval(mod, :(ClimaTimeSteppers.ExplicitTableau(ClimaTimeSteppers.$name())))
        a, b, c = tab.a.coeffs, tab.b.coeffs, tab.c.coeffs
        push!(out, Dict{String,Any}("artifact_id" => aid, "executable" => true, "method" => "constructor",
            "calls" => [cite, "src/solvers/explicit_tableaus.jl:27-38 ExplicitTableau",
                        "src/utilities/sparse_coeffs.jl:9-15 SparseCoeffs.coeffs"],
            "replaced" => "nothing",
            "reading" => Dict{String,Any}("butcher" => Base.invokelatest(StmtEval.tableau_reading, a, b, c),
                                          "eltypes" => [string(eltype(a)), string(eltype(b)), string(eltype(c))])))
    end
    return out
end
