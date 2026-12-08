# Round 7, G1 (PREREG_R7.md, entry "Round 7, G1", items 2 and 4): construct the docs-named members of Trixi.jl #0 and
# #1 and serialise their coefficient doubles.
#
# Usage (in the round 7 project, benchmark/claims_r7/rebuild_env_r7.sh):
#   OPENBLAS_NUM_THREADS=1 JULIA_NUM_THREADS=1 julia --startup-file=no --project=PROJ member.jl DOCS_MD OUTDIR
# DOCS_MD = docs/src/time_integration.md of the Trixi source at the record commit. The script refuses to run unless
# OPENBLAS_NUM_THREADS=1, JULIA_NUM_THREADS=1, BLAS.get_num_threads() == 1 and Threads.nthreads() == 1.
#
# `semi` and `tspan` are built by evaluating the tutorial's own lines of DOCS_MD (not a transcription): lines 92-93
# (using), 99-118 (mesh, equations, solver, semi) and 144 (tspan). The members are the right-hand sides of line 165
# (PairedExplicitRK2(6, tspan, semi)) and line 192 (PairedExplicitRK3(8, tspan, semi)). Each line is checked against
# the text we expect there before anything is evaluated.
#
# Serialisation (the hashed bytes): every Float64 coefficient field, in the order below, each value as IEEE 754 binary64
# little-endian (8 bytes), arrays column-major; sha256 over the concatenation.
#   PairedExplicitRK2: a_matrix (2 x (S-2), column-major), c (S), b1, bS, cS, dt_opt            -> 18 doubles for S = 6
#   PairedExplicitRK3: a_matrix (2 x (S-2), column-major), c (S), dt_opt                         -> 21 doubles for S = 8
# (methods_PERK2.jl:139-149 / methods_PERK3.jl:142-149: the structs' Float64 fields in declaration order. PERK3 stores
# no b: its weights (1/6, 0, ..., 0, 1/6, 2/3) are literals in the update, methods_PERK3.jl:272-279. num_stages is an
# Int, recorded as S, not hashed.)
# Output: OUTDIR/<tag>.member.txt (the coefficient block of MEMBER.txt) and OUTDIR/<tag>.bin (the hashed bytes),
# tag = perk2_6 / perk3_8; the two blocks are also printed.
using LinearAlgebra, SHA

for (k, v) in (("OPENBLAS_NUM_THREADS", "1"), ("JULIA_NUM_THREADS", "1"))
    get(ENV, k, "") == v || error("REFUSED: $k must be $v (got $(repr(get(ENV, k, nothing))))")
end
BLAS.get_num_threads() == 1 || error("REFUSED: BLAS.get_num_threads() = $(BLAS.get_num_threads())")
Threads.nthreads() == 1 || error("REFUSED: Threads.nthreads() = $(Threads.nthreads())")

const DOCS, OUT = ARGS[1], ARGS[2]
mkpath(OUT)
const L = readlines(DOCS)
const EXPECT = Dict(92 => "using Convex, ECOS, NLsolve", 93 => "using Trixi",
                    99 => "# Define the mesh", 118 => "                                    solver; boundary_conditions = boundary_condition_periodic)",
                    144 => "tspan = (0.0, 1.0)",
                    165 => "ode_algorithm = Trixi.PairedExplicitRK2(6, tspan, semi)",
                    192 => "ode_algorithm = Trixi.PairedExplicitRK3(8, tspan, semi)")
for (i, s) in EXPECT
    L[i] == s || error("REFUSED: $(DOCS):$i is $(repr(L[i])), expected $(repr(s))")
end
rhs(i) = strip(split(L[i], "="; limit = 2)[2])
Core.eval(Main, Meta.parseall(join(L[92:93], "\n")))
Core.eval(Main, Meta.parseall(join(L[99:118], "\n")))
Core.eval(Main, Meta.parseall(L[144]))

const SPECS = ((tag = "perk2_6", line = 165, fields = (:a_matrix, :c, :b1, :bS, :cS, :dt_opt)),
               (tag = "perk3_8", line = 192, fields = (:a_matrix, :c, :dt_opt)))

bits(x::Float64) = "0x" * string(reinterpret(UInt64, x); base = 16, pad = 16)
le(x::Float64) = reinterpret(UInt8, [htol(reinterpret(UInt64, x))])

for s in SPECS
    call = rhs(s.line)
    t0 = time()
    alg = Core.eval(Main, Meta.parse(call))
    tc = time() - t0
    T = typeof(alg)
    # every Float64 field of the struct must be in the fixed list, and nothing else: a layout change stops here
    fl = Tuple(f for f in fieldnames(T) if fieldtype(T, f) <: Union{Float64, Nothing, Array{Float64}})
    fl == s.fields || error("REFUSED: $T coefficient fields are $fl, expected $(s.fields)")
    names, vals = String[], Float64[]
    for f in s.fields
        v = getfield(alg, f)
        v isa Float64 || v isa Array{Float64} || error("REFUSED: $T.$f is $(typeof(v)) (dt_opt nothing?)")
        if v isa Array
            for I in CartesianIndices(v)          # column-major
                push!(names, string(f, "[", join(Tuple(I), ","), "]")); push!(vals, v[I])
            end
        else
            push!(names, string(f)); push!(vals, v)
        end
    end
    bytes = reduce(vcat, le.(vals))
    h = bytes2hex(sha256(bytes))
    write(joinpath(OUT, s.tag * ".bin"), bytes)
    shape = string(size(alg.a_matrix, 1), " x ", size(alg.a_matrix, 2))
    block = String[
        "member: $(call)",
        "docs line: docs/src/time_integration.md:$(s.line)",
        "type: $(T)",
        "num_stages: $(alg.num_stages)",
        "field order: " * join([f == :a_matrix ? "a_matrix ($shape, column-major)" :
                                f == :c ? "c ($(length(alg.c)))" : string(f) for f in s.fields], ", "),
        "encoding: IEEE 754 binary64, little-endian, 8 bytes per value, concatenated in field order",
        "doubles: $(length(vals))",
        "coefficients sha256: $(h)",
        "values (name, binary64 bit pattern as hex, shortest round-trip decimal):"]
    for (n, v) in zip(names, vals)
        push!(block, "  $(n) $(bits(v)) $(repr(v))")
    end
    open(joinpath(OUT, s.tag * ".member.txt"), "w") do io
        println(io, join(block, "\n"))
    end
    println(join(block, "\n"))
    println("(construction ", round(tc, digits = 1), " s)")
end
println("BLAS threads ", BLAS.get_num_threads(), "; Julia threads ", Threads.nthreads(), "; ", BLAS.get_config())
