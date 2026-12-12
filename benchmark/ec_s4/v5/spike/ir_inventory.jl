# v5 S1 spike: inventory of Julia's optimized typed IR of one EC flux key (no verdict, no translation).
#
#     julia --startup-file=no ir_inventory.jl JOB OUT
#
# JOB is a text file of `key<TAB>value` lines (written by ir_inventory.py):
#     kind       toy | trixi | trixi_real
#     path       toy: the toy package dir (src/ToyPkg.jl);  trixi: the Trixi.jl clone root;  trixi_real: the root of
#                the Trixi.jl source the active environment loads (pkgdir(Trixi) must equal it)
#     name       the flux function's name (toy: flux_toy)
#     system     euler1d | euler2d | euler3d | burgers
#     direction  orientation | normal
#     file, line (trixi only) the key's file (relative to the clone) and line: the method must be defined there
# OUT gets one JSON object (written by the small emitter below; Julia 1.10 has no JSON stdlib).
#
# What it does, in this fresh process: loads the package (toy: include src/ToyPkg.jl as julia_f5.py's driver does;
# trixi: the "slice" below), builds the concrete argument types (Float64 SVector states of the system's size, Int
# orientation or a Float64 SVector normal, the equations struct with Float64 gamma = 1.4, built as julia_f5.py's
# driver builds it), calls code_typed(f, argtypes; optimize=true) and follows every `:invoke` MethodInstance into its
# own code_typed (memoised by specTypes; depth cap 20). An invoke whose inferred return type is Union{} (it never
# returns: a throw path) is recorded with its target but NOT descended into: its body is the error machinery
# (string formatting, show), which a translator never reads; that cut is reported per key.
#
# The Trixi "slice": the full Trixi.jl package does not load on Julia 1.10.14 here (its dependency tree is not in the
# depot), so the slice evaluates, into a fresh module, the clone's own files src/auxiliary/math.jl and
# src/equations/equations.jl, with `include` inside equations.jl limited to numerical_fluxes.jl,
# inviscid_burgers_1d.jl and compressible_euler_{1,2,3}d.jl, after the preferences Trixi reads at load time are set to
# their defaults (sqrt_Trixi_NaN, log_Trixi_NaN) and after `using StaticArrays`, `using MuladdMacro: @muladd` and
# the LinearAlgebra names Trixi.jl imports. Any other top-level name a file needs at load time is stubbed (an
# abstract type for a capitalised name, a function that errors otherwise; macros pass their last argument through),
# and the stub list is reported: an invoke into a stub in a key's IR would show up as such.
#
# trixi_real (S1b, REAL_VS_SLICE.md): `using Trixi` from the active environment (the full package with its
# dependencies and extensions, preferences as that depot has them); everything after loading is the same code path.
# Julia 1.12+ puts a CodeInstance (not a MethodInstance) in an `:invoke`; mi_of below takes either.

using StaticArrays
using SHA

const DEPTH_CAP = 20

# ---------------------------------------------------------------- a tiny JSON emitter
jstr(io, s::AbstractString) = (print(io, '"'); for c in s
        if c == '"' print(io, "\\\"") elseif c == '\\' print(io, "\\\\") elseif c == '\n' print(io, "\\n")
        elseif c == '\t' print(io, "\\t") elseif c < ' ' print(io, "\\u", string(UInt16(c), base=16, pad=4))
        else print(io, c) end
    end; print(io, '"'))
tojson(io, x::AbstractString) = jstr(io, x)
tojson(io, x::Symbol) = jstr(io, string(x))
tojson(io, x::Bool) = print(io, x ? "true" : "false")
tojson(io, x::Integer) = print(io, x)
tojson(io, x::AbstractFloat) = isfinite(x) ? print(io, repr(Float64(x))) : jstr(io, string(x))
tojson(io, ::Nothing) = print(io, "null")
function tojson(io, d::AbstractDict)
    print(io, '{'); first = true
    for k in sort!(collect(keys(d)); by=string)
        first || print(io, ','); first = false
        jstr(io, string(k)); print(io, ':'); tojson(io, d[k])
    end
    print(io, '}')
end
function tojson(io, v::Union{AbstractVector,Tuple})
    print(io, '['); for (i, x) in enumerate(v)
        i > 1 && print(io, ','); tojson(io, x)
    end; print(io, ']')
end

# ---------------------------------------------------------------- job
job = Dict{String,String}()
for l in eachline(ARGS[1])
    isempty(l) && continue
    k, v = split(l, '\t'; limit=2)
    job[k] = v
end
const OUT = ARGS[2]
out = Dict{String,Any}("julia" => string(VERSION), "staticarrays" => string(pkgversion(StaticArrays)),
                       "job" => job)
emit() = open(io -> tojson(io, out), OUT, "w")
errmsg(e) = (e = e isa LoadError ? e.error : e;
             string(nameof(typeof(e))) * ": " * replace(first(sprint(showerror, e), 300), r"\s+" => " "))

# ---------------------------------------------------------------- loading
const SYS = job["system"]
const DIM = SYS == "burgers" ? 1 : parse(Int, SYS[end-1:end-1])
const NV = SYS == "burgers" ? 1 : DIM + 2

stubs = String[]

function trixi_preamble(m::Module, root::AbstractString)
    Core.eval(m, quote
        using StaticArrays: StaticArrays, SVector, MVector, MArray, SMatrix, @SMatrix
        using MuladdMacro: @muladd
        using LinearAlgebra: LinearAlgebra, Adjoint, UpperTriangular, Diagonal, I, UniformScaling,
                             det, diag, dot, eigvals, lu, mul!, norm, cross, normalize
        using Printf: @printf, @sprintf
        using UUIDs: UUID
        const _PREFERENCE_SQRT = "sqrt_Trixi_NaN"
        const _PREFERENCE_LOG = "log_Trixi_NaN"
        abstract type AbstractEquations{NDIMS, NVARS} end      # src/basic_types.jl:20, verbatim
    end)
    allowed = ("inviscid_burgers_1d.jl", "compressible_euler_1d.jl",
               "compressible_euler_2d.jl", "compressible_euler_3d.jl")
    eqdir = joinpath(root, "src", "equations")
    Core.eval(m, :(include(p::AbstractString) = (basename(p) in $allowed) ?
                                                Base.include($m, joinpath($eqdir, basename(p))) : nothing))
end

function add_stub!(m::Module, name::Symbol)
    s = string(name)
    if startswith(s, "@")
        mn = Symbol(s[2:end])
        Core.eval(m, :(macro $mn(args...) esc(args[end]) end))
        push!(stubs, s * " (macro: passes its last argument)")
    elseif isuppercase(s[1])
        Core.eval(m, :(abstract type $name{A, B, C, D, E} end))
        push!(stubs, s * " (abstract type)")
    else
        Core.eval(m, :($name(args...; kw...) = error($("stub " * s))))
        push!(stubs, s * " (function: errors)")
    end
end

function load_trixi(root)
    files = [joinpath(root, "src", "auxiliary", "math.jl"), joinpath(root, "src", "equations", "equations.jl")]
    names = Symbol[]
    for attempt in 1:200
        m = Module(:TrixiSlice)
        Core.eval(m, :(using Base))
        empty!(stubs)
        trixi_preamble(m, root)
        for n in names
            add_stub!(m, n)
        end
        try
            for f in files
                Base.include(m, f)
            end
            return m
        catch e
            e0 = e
            while e0 isa LoadError
                e0 = e0.error
            end
            if e0 isa UndefVarError && !(e0.var in names)
                push!(names, e0.var)
                continue
            end
            rethrow()
        end
    end
    error("slice: too many stubs")
end

local_mod = nothing
f = nothing
eq = nothing
try
    global local_mod, f
    if job["kind"] == "toy"
        include(joinpath(job["path"], "src", "ToyPkg.jl"))
        local_mod = Main.ToyPkg
    elseif job["kind"] == "trixi_real"
        local_mod = Base.require(Main, :Trixi)
        pd = pkgdir(local_mod)
        normpath(pd) == normpath(job["path"]) || error("Trixi loads from " * pd * ", not the job's path")
        out["trixi_version"] = string(pkgversion(local_mod))
        out["trixi_preferences"] = Dict(string(n) => string(Base.invokelatest(getglobal, local_mod, n))
                                        for n in (:_PREFERENCE_SQRT, :_PREFERENCE_LOG))
    else
        local_mod = load_trixi(job["path"])
        out["slice_stubs"] = copy(stubs)
    end
    f = Base.invokelatest(getglobal, local_mod, Symbol(job["name"]))
    out["load"] = "ok"
catch e
    out["load"] = "error"
    out["error"] = errmsg(e)
end

if out["load"] == "ok"
    try
        global eq
        if SYS == "burgers"
            eq = Base.invokelatest(Base.invokelatest(getglobal, local_mod, :InviscidBurgersEquation1D))
        else
            eq = Base.invokelatest(Base.invokelatest(getglobal, local_mod, Symbol("CompressibleEulerEquations$(DIM)D")),
                                   1.4)
        end
        out["construct"] = "ok"
    catch e
        out["construct"] = "error"
        out["error"] = errmsg(e)
    end
end

# ---------------------------------------------------------------- IR walk
# One record per visited MethodInstance (the root and every `:invoke` target reached on a returning path), so the
# Python side can aggregate, and can stop at a named libm target without counting what is inside it.
widen(t) = Core.Compiler.widenconst(t)

function calleeof(x)
    x isa GlobalRef && return isdefined(x.mod, x.name) ? getglobal(x.mod, x.name) : x
    x isa QuoteNode && return x.value
    return x
end

function argtype(ci, x)
    x isa Core.SSAValue && return widen(ci.ssavaluetypes[x.id])
    x isa Core.Argument && return widen(ci.slottypes[x.n])
    x isa GlobalRef && return isdefined(x.mod, x.name) ? typeof(getglobal(x.mod, x.name)) : Any
    x isa QuoteNode && return typeof(x.value)
    return typeof(x)
end
operand(ci, a) = a isa QuoteNode ? repr(a.value) :
                 (a isa Union{Core.SSAValue,Core.Argument,GlobalRef} ? string(argtype(ci, a)) : repr(a))

hexf(x::Float64) = "0x" * string(reinterpret(UInt64, x), base=16, pad=16)
hexf(x::Float32) = "0x" * string(reinterpret(UInt32, x), base=16, pad=8) * "f32"
bump!(d, k) = (d[k] = get(d, k, 0) + 1)

mi_of(x::Core.MethodInstance) = x
mi_of(x::Core.CodeInstance) = isdefined(Base, :get_ci_mi) ? Base.get_ci_mi(x) : x.def

function mi_key(mi::Core.MethodInstance)
    m = mi.def
    return string(m isa Method ? m.module : m, ".", m isa Method ? m.name : "?", " ", mi.specTypes)
end

function relpath_or(file)
    s = string(file)
    for (pre, rep) in ((haskey(job, "path") ? job["path"] * "/" : "\0", "<pkg>/"),
                       (normpath(Sys.BINDIR, "..", "share", "julia") * "/", "<julia>/"),
                       (pkgdir(StaticArrays) * "/", "<StaticArrays>/"))
        startswith(s, pre) && return rep * s[length(pre)+1:end]
    end
    return s
end

newrec() = Dict{String,Any}("kinds" => Dict{String,Int}(), "intrinsics" => Dict{String,Int}(),
    "builtins" => Dict{String,Int}(), "dynamic_calls" => Dict{String,Int}(), "invokes" => Dict{String,Int}(),
    "noreturn_invokes" => Dict{String,Int}(), "foreigncalls" => Dict{String,Int}(), "news" => Dict{String,Int}(),
    "nonconcrete" => String[], "throw_builtin" => 0, "unreachable" => 0, "boundscheck_exprs" => 0,
    "float_literals" => Dict{String,Int}(), "int_literals" => Dict{String,Int}(), "statements" => 0)

const METHODS = Dict{String,Any}()     # key -> record
const ORDER = String[]
const CAP_HIT = String[]
const CANON = IOBuffer()

function info(mi::Core.MethodInstance)
    m = mi.def
    return Dict("module" => string(m isa Method ? m.module : m), "name" => string(m isa Method ? m.name : "?"),
                "sig" => string(mi.specTypes), "where" => m isa Method ? relpath_or(m.file) * ":" * string(m.line) : "?")
end

function walk!(ci::Core.CodeInfo, key::String, depth::Int, inf)
    rec = newrec()
    rec["depth"] = depth
    merge!(rec, inf)
    METHODS[key] = rec
    push!(ORDER, key)
    println(CANON, "## ", key)
    rec["statements"] = length(ci.code)
    todo = Tuple{Core.MethodInstance,String}[]
    for (i, st) in enumerate(ci.code)
        t = ci.ssavaluetypes[i]
        println(CANON, i, " ", st, " :: ", t)
        value = true
        if st isa Expr
            h = st.head
            bump!(rec["kinds"], "Expr:" * string(h))
            if h === :call
                fn = calleeof(st.args[1])
                ops = join([operand(ci, a) for a in st.args[2:end]], ", ")
                if fn isa Core.IntrinsicFunction
                    bump!(rec["intrinsics"], string(fn) * "(" * ops * ")")
                elseif fn isa Core.Builtin
                    bump!(rec["builtins"], string(nameof(fn)) * "(" * ops * ")")
                    fn === Core.throw && (rec["throw_builtin"] += 1)
                else
                    bump!(rec["dynamic_calls"], string(fn) * "(" * ops * ")")
                end
            elseif h === :invoke
                mi = mi_of(st.args[1])
                k = mi_key(mi)
                if widen(t) === Union{}
                    bump!(rec["noreturn_invokes"], k)
                else
                    bump!(rec["invokes"], k)
                    push!(todo, (mi, k))
                end
            elseif h === :new
                ty = widen(t)
                bump!(rec["news"], string(ty) * (ismutabletype(ty) ? " (mutable)" : "") * "(" *
                                   join([operand(ci, a) for a in st.args[2:end]], ", ") * ")")
            elseif h === :foreigncall
                nm = st.args[1]
                nm = nm isa QuoteNode ? nm.value : nm
                cc = st.args[5]
                cc = cc isa QuoteNode ? cc.value : cc
                bump!(rec["foreigncalls"], string(nm) * " [" * string(cc) * "]")
            elseif h === :boundscheck
                rec["boundscheck_exprs"] += 1
            elseif h in (:code_coverage_effect, :leave, :enter, :pop_exception, :gc_preserve_end, :loopinfo,
                         :aliasscope, :popaliasscope, :inbounds, :meta)
                value = false
            end
            if h in (:call, :invoke, :new, :foreigncall)
                for a in st.args[(h === :invoke ? 3 : 2):end]
                    a isa Union{Float64,Float32} && bump!(rec["float_literals"], hexf(a) * " (" * repr(a) * ")")
                    a isa Union{Int64,Int32} && bump!(rec["int_literals"], repr(a))
                end
            end
        elseif st isa Core.GotoIfNot
            bump!(rec["kinds"], "GotoIfNot"); value = false
        elseif st isa Core.GotoNode
            bump!(rec["kinds"], "GotoNode"); value = false
        elseif st isa Core.ReturnNode
            if isdefined(st, :val)
                bump!(rec["kinds"], "ReturnNode")
            else
                bump!(rec["kinds"], "ReturnNode(unreachable)")
                rec["unreachable"] += 1
            end
            value = false
        elseif st isa Core.PhiNode
            bump!(rec["kinds"], "PhiNode")
            for j in 1:length(st.values)
                isassigned(st.values, j) || continue
                a = st.values[j]
                a isa Union{Float64,Float32} && bump!(rec["float_literals"], hexf(a) * " (" * repr(a) * ")")
            end
        elseif st isa Core.PiNode
            bump!(rec["kinds"], "PiNode")
        elseif st isa Core.UpsilonNode
            bump!(rec["kinds"], "UpsilonNode")
        elseif st isa Core.PhiCNode
            bump!(rec["kinds"], "PhiCNode")
        elseif st === nothing
            bump!(rec["kinds"], "nothing"); value = false
        elseif st isa GlobalRef
            bump!(rec["kinds"], "GlobalRef")
        elseif st isa Core.SSAValue || st isa Core.Argument
            bump!(rec["kinds"], "copy")
        else
            bump!(rec["kinds"], "literal:" * string(typeof(st)))
        end
        if value
            w = widen(t)
            if w !== Union{} && !isconcretetype(w) && !(w isa Type && w <: Type)
                push!(rec["nonconcrete"], "stmt " * string(i) * " :: " * string(w))
            end
        end
    end
    for (j, s) in enumerate(ci.slottypes)
        w = widen(s)
        if w !== Union{} && !isconcretetype(w) && !(w isa Type && w <: Type)
            push!(rec["nonconcrete"], "slot " * string(j) * " :: " * string(w))
        end
    end
    for (mi, k) in todo
        haskey(METHODS, k) && continue
        if depth + 1 > DEPTH_CAP
            push!(CAP_HIT, k)
            continue
        end
        res = Base.code_typed_by_type(mi.specTypes; optimize=true)
        if length(res) == 1 && res[1][1] isa Core.CodeInfo
            walk!(res[1][1], k, depth + 1, info(mi))
        else
            METHODS[k] = merge(newrec(), info(mi), Dict("depth" => depth + 1,
                                "nonconcrete" => ["code_typed gave " * string(length(res)) * " results"]))
        end
    end
end

if get(out, "construct", "") == "ok"
    try
        T = Float64
        ul = SVector{NV,T}(ntuple(i -> T(i) / 7 + 1, NV))
        ur = SVector{NV,T}(ntuple(i -> T(i) / 5 + 2, NV))
        dirarg = job["direction"] == "normal" ? SVector{DIM,T}(ntuple(i -> T(i) / 3, DIM)) : 1
        sig = Tuple{typeof(ul), typeof(ur), typeof(dirarg), typeof(eq)}
        out["argtypes"] = [string(x) for x in sig.parameters]
        ET = typeof(eq)
        out["equations"] = Dict("type" => string(ET), "mutable" => ismutabletype(ET), "isbits" => isbitstype(ET),
                                "fields" => [string(n) * "::" * string(fieldtype(ET, n)) for n in fieldnames(ET)])
        mm = Base.invokelatest(which, f, sig)
        out["method"] = relpath_or(mm.file) * ":" * string(mm.line)
        out["method_module"] = string(mm.module)
        if job["kind"] in ("trixi", "trixi_real")
            # the key's line is its `@inline function` line, which is the line Julia records for the method
            out["method_is_key"] = relpath_or(mm.file) == "<pkg>/" * job["file"] &&
                                   abs(mm.line - parse(Int, job["line"])) <= 1
        end
        res = Base.invokelatest(code_typed, f, sig; optimize=true)
        out["code_typed_results"] = length(res)
        ci, rt = res[1]
        out["rettype"] = string(rt)
        # a @generated method whose generator cannot be run here comes back as the Method itself, not a CodeInfo
        ci isa Core.CodeInfo || error("code_typed gave a " * string(typeof(ci)) * ", not a CodeInfo")
        Base.invokelatest(walk!, ci, "ROOT", 0, Dict("module" => string(mm.module), "name" => string(mm.name),
                                              "sig" => string(sig), "where" => out["method"]))
        canon = String(take!(CANON))
        canon = replace(canon, r"#\d+" => "#N")      # gensym'd closure names
        out["ir_sha256"] = bytes2hex(sha256(canon))
        out["ir_lines"] = count(==('\n'), canon)
        out["methods"] = METHODS
        out["order"] = ORDER
        out["depth_cap_hit"] = CAP_HIT
        out["walk"] = "ok"
        haskey(ENV, "IR_DUMP") && write(ENV["IR_DUMP"], canon)
        if haskey(ENV, "IR_EXPORT")
            # v5 S2: the same IR as data (ir_export.jl), plus the equations constructor's IR; nothing above changes
            Base.include(Main, joinpath(@__DIR__, "..", "ir_export.jl"))
            Base.invokelatest(Main.export_key, ENV["IR_EXPORT"], ci, sig, eq, local_mod, SYS, out)
        end
        if haskey(ENV, "IR_LINES")
            # v5 S2b: the source stack of each statement (lines_export.jl); nothing above changes
            Base.include(Main, joinpath(@__DIR__, "..", "lines_export.jl"))
            Base.invokelatest(Main.export_lines, ENV["IR_LINES"], ci, sig, eq, local_mod, SYS, out)
        end
    catch e
        out["walk"] = "error"
        out["error"] = errmsg(e)
    end
end
emit()
