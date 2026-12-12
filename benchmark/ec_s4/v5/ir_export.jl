# v5 S2: Julia's optimized typed IR of one key, as data for the translator (translate.py). Included by
# spike/ir_inventory.jl when IR_EXPORT names an output file, after its own walk (so the spike's canonical text and
# its ir_sha256 are unchanged). Uses that file's `tojson`, `widen`, `calleeof`, `mi_of`, `mi_key`, `hexf`.
#
# Output (one JSON object):
#   julia, preferences (trixi_real only), ir_sha256 (the spike's canonical-text hash of the same IR)
#   root:  the key's CodeInfo, encoded (below)
#   ctor:  the equations constructor's CodeInfo at the argument the run used (Float64 gamma; Burgers: none), encoded
#   methods: {mi_key: encoded CodeInfo} for every `:invoke` target reached from root or ctor on a returning path
#            (depth cap 20; a never-returning invoke is recorded at its call, not read)
#   export_sha256: sha256 of the canonical JSON of {root, ctor, methods}
#
# Encoded CodeInfo: {"argtypes": [...], "argmutable": [...], "rettype", "code": [stmt...]} where stmt is
#   {"op": "call"|"invoke"|"new"|"foreigncall"|"boundscheck"|"expr"|"gotoifnot"|"goto"|"return"|"unreachable"|
#          "phi"|"pi"|"nop"|"global"|"copy"|"literal"|"other", ..., "type": "...", "concrete": bool}
# and an operand is one of ["ssa", i] ["arg", n] ["f64", "0x..."] ["int", v] ["bool", b] ["sym", s] ["str", s]
#   ["nothing"] ["tuple", x...] ["tuple_expr", x...] ["global", "Mod.name"] ["boundscheck_expr", x]
#   ["value", type, repr].
# Invoke targets in NOT_READ (libm bodies the translator reads as the exact function) are recorded, not exported.

const NOT_READ = (("Base.Math", "_log"),)

const EXPORT_CAP = 20

function enc(x)
    x isa Core.SSAValue && return Any["ssa", x.id]
    x isa Core.Argument && return Any["arg", x.n]
    x isa QuoteNode && return enc(x.value)
    x isa Float64 && return Any["f64", hexf(x)]
    x isa Bool && return Any["bool", x]
    x isa Int64 && return Any["int", x]
    x isa Symbol && return Any["sym", string(x)]
    x isa String && return Any["str", x]
    x === nothing && return Any["nothing"]
    x isa Tuple && return Any["tuple", (enc(y) for y in x)...]
    x isa GlobalRef && return Any["global", string(x.mod, ".", x.name)]
    x isa Expr && x.head === :boundscheck && return Any["boundscheck_expr", (enc(y) for y in x.args)...]
    x isa Expr && x.head === :tuple && return Any["tuple_expr", (enc(y) for y in x.args)...]   # 1.13 llvmcall name
    return Any["value", string(typeof(x)), repr(x)]
end

function enc_callee(x)
    fn = calleeof(x)
    fn isa Core.IntrinsicFunction && return Any["intrinsic", string(fn)]
    fn isa Core.Builtin && return Any["builtin", string(nameof(fn))]
    x isa GlobalRef && return Any["global", string(x.mod, ".", x.name)]
    return Any["value", string(typeof(fn)), repr(fn)]
end

function enc_stmt(ci, i, st, todo)
    t = widen(ci.ssavaluetypes[i])
    d = Dict{String,Any}("type" => string(t), "concrete" => isconcretetype(t), "bottom" => t === Union{})
    if st isa Expr
        h = st.head
        if h === :call
            d["op"] = "call"; d["f"] = enc_callee(st.args[1]); d["args"] = [enc(a) for a in st.args[2:end]]
        elseif h === :invoke
            mi = mi_of(st.args[1])
            m = mi.def
            d["op"] = "invoke"; d["target"] = mi_key(mi)
            d["module"] = string(m isa Method ? m.module : m); d["name"] = string(m isa Method ? m.name : "?")
            d["args"] = [enc(a) for a in st.args[3:end]]
            t === Union{} || push!(todo, (mi, d["target"]))
        elseif h === :new
            d["op"] = "new"; d["mutable"] = ismutabletype(t); d["args"] = [enc(a) for a in st.args[2:end]]
        elseif h === :foreigncall
            at = st.args[3]
            n = at isa Core.SimpleVector || at isa Tuple ? length(at) : 0
            d["op"] = "foreigncall"; d["name"] = enc(st.args[1]); d["cc"] = string(st.args[5])
            d["rt"] = string(st.args[2]); d["argtypes"] = [string(a) for a in at]
            d["args"] = [enc(a) for a in st.args[6:5+n]]
        elseif h === :boundscheck
            d["op"] = "boundscheck"; d["args"] = [enc(a) for a in st.args]
        else
            d["op"] = "expr"; d["head"] = string(h); d["args"] = [string(a) for a in st.args]
        end
    elseif st isa Core.GotoIfNot
        d["op"] = "gotoifnot"; d["cond"] = enc(st.cond); d["dest"] = st.dest
    elseif st isa Core.GotoNode
        d["op"] = "goto"; d["dest"] = st.label
    elseif st isa Core.ReturnNode
        if isdefined(st, :val)
            d["op"] = "return"; d["val"] = enc(st.val)
        else
            d["op"] = "unreachable"
        end
    elseif st isa Core.PhiNode
        d["op"] = "phi"; d["edges"] = [Int(e) for e in st.edges]
        d["values"] = [isassigned(st.values, j) ? enc(st.values[j]) : nothing for j in 1:length(st.values)]
    elseif st isa Core.PiNode
        d["op"] = "pi"; d["val"] = enc(st.val)
    elseif st === nothing
        d["op"] = "nop"
    elseif st isa GlobalRef
        d["op"] = "global"; d["name"] = string(st.mod, ".", st.name)
    elseif st isa Core.SSAValue || st isa Core.Argument
        d["op"] = "copy"; d["val"] = enc(st)
    elseif st isa Union{Float64,Int64,Bool}
        d["op"] = "literal"; d["val"] = enc(st)
    else
        d["op"] = "other"; d["kind"] = string(typeof(st)); d["repr"] = first(repr(st), 200)
    end
    return d
end

function enc_ci(ci::Core.CodeInfo, rettype, todo)
    sl = [widen(s) for s in ci.slottypes]
    return Dict{String,Any}("argtypes" => [string(s) for s in sl],
                            "argconcrete" => [isconcretetype(s) for s in sl],
                            "argmutable" => [s isa DataType && ismutabletype(s) for s in sl],
                            "rettype" => string(rettype),
                            "code" => [enc_stmt(ci, i, st, todo) for (i, st) in enumerate(ci.code)])
end

function export_tree!(methods, todo, depth)
    while !isempty(todo)
        mi, k = popfirst!(todo)
        haskey(methods, k) && continue
        m = mi.def
        if m isa Method && (string(m.module), string(m.name)) in NOT_READ
            methods[k] = Dict{String,Any}("not_read" => "libm", "module" => string(m.module),
                                          "name" => string(m.name))
            continue
        end
        if depth > EXPORT_CAP
            methods[k] = Dict{String,Any}("error" => "depth cap")
            continue
        end
        res = Base.code_typed_by_type(mi.specTypes; optimize=true)
        if length(res) == 1 && res[1][1] isa Core.CodeInfo
            sub = Tuple{Core.MethodInstance,String}[]
            methods[k] = enc_ci(res[1][1], res[1][2], sub)
            export_tree!(methods, sub, depth + 1)
        else
            methods[k] = Dict{String,Any}("error" => "code_typed gave " * string(length(res)) * " results")
        end
    end
end

function export_key(path, ci, sig, eq, mod, sys, out)
    todo = Tuple{Core.MethodInstance,String}[]
    rt = Base.invokelatest(code_typed, f, sig; optimize=true)[1][2]
    data = Dict{String,Any}("root" => enc_ci(ci, rt, todo), "methods" => Dict{String,Any}())
    ctodo = Tuple{Core.MethodInstance,String}[]
    if sys == "burgers"
        data["ctor"] = nothing
    else
        C = Base.invokelatest(getglobal, mod, Symbol("CompressibleEulerEquations$(sys[end-1:end-1])D"))
        res = Base.invokelatest(code_typed, C, Tuple{Float64}; optimize=true)
        data["ctor"] = length(res) == 1 && res[1][1] isa Core.CodeInfo ? enc_ci(res[1][1], res[1][2], ctodo) :
                       Dict{String,Any}("error" => "code_typed gave " * string(length(res)) * " results")
        data["ctor_built_type"] = string(typeof(eq))
    end
    export_tree!(data["methods"], vcat(todo, ctodo), 1)
    canon = sprint(io -> tojson(io, data))
    full = Dict{String,Any}("ir" => data, "export_sha256" => bytes2hex(sha256(canon)), "julia" => string(VERSION),
                            "ir_sha256" => out["ir_sha256"], "argtypes" => out["argtypes"],
                            "rettype" => out["rettype"], "method" => out["method"],
                            "equations" => out["equations"])
    haskey(out, "trixi_preferences") && (full["preferences"] = out["trixi_preferences"])
    open(io -> tojson(io, full), path, "w")
end
