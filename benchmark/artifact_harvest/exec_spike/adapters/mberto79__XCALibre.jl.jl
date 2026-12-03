# EXPLORATORY adapter (execution-extraction spike, not a round-2 result): XCALibre.jl explicit RK in the Godunov
# solver (src/Solvers/Solvers_4_Godunov.jl at the record's commit e22f1a32f6fcf8812041c7fd0b5d740a855e6c45).
#
# Source: git archive at the commit, developed into a fresh environment (dependencies resolved by Pkg at install time).
#
# Executable (method: function call): T0007.5-7. The adapter calls the repository's own method
# `_rk_alpha(::RKJST{N})` (module XCALibre.Solvers, src/Solvers/Solvers.jl:1, included at 49; lines 63-65; RKJST at 59, RK3/RK4/RK5 aliases at 60-62) on an instance RKJST{N}() and
# reads the returned tuple exactly. Only the VALUES come from execution: the position of tuple element k in the
# Shu-Osher layout (beta[k][k-1]) is the record's own mapping (step!(::RKJST{N}) at 1455-1482 applies alpha_k through
# kernel _rk_stage! at 874-888); the step itself is not executed (see T0010.1). Nothing is replaced.
#
# Not executable with exact types: T0010.1 step!(::RK2, ...) (1488-1526). Its arithmetic is three KernelAbstractions
# kernels over the model's field arrays, whose element type is the mesh float type (TF = _get_float(mesh), 1501;
# TF = eltype(rho.values) inside each kernel, 847/894): _forward_euler! (843-859) and _rk2_average! (890-902) write
# Float values in place, and both clamp with max(rho, TF(1e-10)) (857, 896), which needs a number. Running it with
# symbolic values would need replacing the update kernels, which are not the right-hand side.
#
# Not code: T0007.1-4 and T0010.2 are prose in docstrings (no jldoctest block); nothing runs them.

const REPOSITORY = "mberto79/XCALibre.jl"
const COMMIT = "e22f1a32f6fcf8812041c7fd0b5d740a855e6c45"
const FILE = "src/Solvers/Solvers_4_Godunov.jl"

const NOT_CODE = [
    ("T0007.1", "44-47", "struct RK2 docstring (lines 43-48)"),
    ("T0007.2", "54", "struct RKJST docstring (lines 50-57)"),
    ("T0007.3", "54", "struct RKJST docstring (lines 50-57)"),
    ("T0007.4", "55", "struct RKJST docstring (lines 50-57)"),
    ("T0010.2", "1485", "step!(::RK2) docstring (lines 1484-1487)"),
]
const CALLS = [("T0007.5", 3, "63"), ("T0007.6", 4, "64"), ("T0007.7", 5, "65")]

function extract(src)
    out = Any[]
    for (aid, lines, what) in NOT_CODE
        push!(out, Dict{String,Any}("artifact_id" => aid, "executable" => false, "method" => nothing,
            "calls" => ["$FILE:$lines"], "bucket" => "not code: docstring prose",
            "reason" => "$FILE:$lines is prose inside the $what; not a doctest, nothing runs it"))
    end
    mod = Module(:adapter_xcal)
    Core.eval(mod, :(using XCALibre))
    for (aid, n, line) in CALLS
        alphas = Core.eval(mod, :(XCALibre.Solvers._rk_alpha(XCALibre.Solvers.RKJST{$n}())))
        so = Dict{String,Any}()
        for (k, a) in enumerate(alphas)
            so["beta[$k][$(k - 1)]"] = StmtEval.exact_entry(a)
        end
        push!(out, Dict{String,Any}("artifact_id" => aid, "executable" => true, "method" => "function call",
            "calls" => ["$FILE:$line _rk_alpha(::RKJST{$n})", "$FILE:59-62 RKJST, RK3/RK4/RK5"],
            "replaced" => "nothing",
            "positions_from" => "record layout (tuple element k -> beta[k][k-1]); values from execution",
            "reading" => Dict{String,Any}("shu_osher" => so, "tuple" => [StmtEval.exact_entry(a) for a in alphas])))
    end
    push!(out, Dict{String,Any}("artifact_id" => "T0010.1", "executable" => false, "method" => nothing,
        "calls" => ["$FILE:1488-1526 step!(::RK2)", "$FILE:843-859 _forward_euler!", "$FILE:890-902 _rk2_average!"],
        "bucket" => "float-typed buffers / kernels",
        "reason" => "arithmetic in KernelAbstractions kernels _forward_euler! ($FILE:843-859) and _rk2_average! ($FILE:890-902) writing in place into the model's float field arrays (TF = _get_float(mesh), $FILE:1501); clamps max(rho, TF(1e-10)) at $FILE:857 and $FILE:896 need numbers; only the kernels (not the RHS) could be swapped"))
    return out
end
