# Route (b), round 2 adapter: XCALibre.jl explicit RK in the Godunov solver (src/Solvers/Solvers_4_Godunov.jl at the
# record's commit e22f1a32f6fcf8812041c7fd0b5d740a855e6c45). Copied from exec_spike/adapters/mberto79__XCALibre.jl.jl;
# changes: status fields of the exec_r2 output schema; T0007.5-7 marked NON-ACCEPTING (AMENDMENT route (b) (5)).
#
# Source: git archive at the commit, developed into a fresh environment (dependencies resolved by Pkg at install time).
#
# NON-ACCEPTING (function call, values only): T0007.5-7. The adapter calls the repository's own method
# `_rk_alpha(::RKJST{N})` (module XCALibre.Solvers; lines 63-65; RKJST at 59, RK3/RK4/RK5 aliases at 60-62) on an
# instance RKJST{N}() and reads the returned tuple exactly. Only the VALUES come from execution: the position of
# tuple element k in the Shu-Osher layout (beta[k][k-1]) is the record's own mapping. The step that consumes the
# tuple, step!(::RKJST{N}) at 1455-1482, applies alpha_k through the KernelAbstractions kernel _rk_stage! (874-888),
# which converts alpha to the field float type (TF(alpha), TF = eltype(rho.values)), writes in place into float field
# arrays and clamps with max(..., TF(1e-10)) at 882: it cannot run under the tagging probe without replacing the
# kernel, which is not the right-hand side. So the position map is supplied by the record and the adapter clears
# nothing. Nothing is replaced.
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
    ("T0007.2", "54", "struct RKJST docstring (lines 51-58)"),
    ("T0007.3", "54", "struct RKJST docstring (lines 51-58)"),
    ("T0007.4", "55", "struct RKJST docstring (lines 51-58)"),
    ("T0010.2", "1485", "step!(::RK2) docstring (lines 1484-1487)"),
]
const CALLS = [("T0007.5", 3, "63"), ("T0007.6", 4, "64"), ("T0007.7", 5, "65")]

function extract(src)
    out = Any[]
    for (aid, lines, what) in NOT_CODE
        push!(out, Dict{String,Any}("artifact_id" => aid, "status" => "not code", "method" => nothing,
            "calls" => ["$FILE:$lines"],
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
        push!(out, Dict{String,Any}("artifact_id" => aid, "status" => "NON-ACCEPTING", "method" => "function call (values only)",
            "calls" => ["$FILE:$line _rk_alpha(::RKJST{$n})", "$FILE:59-62 RKJST, RK3/RK4/RK5",
                        "$FILE:1455-1482 step!(::RKJST{N}) (not run)", "$FILE:874-888 _rk_stage! (not run)"],
            "replaced" => "nothing", "form" => "shu_osher", "positions_from" => "record",
            "c_source" => nothing,
            "positions_note" => "record layout (tuple element k -> beta[k][k-1]); values from execution",
            "reason" => "position map supplied by the record: the consuming step $FILE:1455-1482 runs the float kernel _rk_stage! ($FILE:874-888, TF(alpha), clamp at 882), not under the probe",
            "reading" => Dict{String,Any}("shu_osher" => so, "butcher" => Dict{String,Any}(),
                                          "tuple" => [StmtEval.exact_entry(a) for a in alphas])))
    end
    push!(out, Dict{String,Any}("artifact_id" => "T0010.1", "status" => "not executable with exact types", "method" => nothing,
        "calls" => ["$FILE:1488-1526 step!(::RK2)", "$FILE:843-859 _forward_euler!", "$FILE:890-902 _rk2_average!"],
        "reason" => "arithmetic in KernelAbstractions kernels _forward_euler! ($FILE:843-859) and _rk2_average! ($FILE:890-902) writing in place into the model's float field arrays (TF = _get_float(mesh), $FILE:1501); clamps max(rho, TF(1e-10)) at $FILE:857 and $FILE:896 need numbers; only the kernels (not the RHS) could be swapped"))
    return out
end
