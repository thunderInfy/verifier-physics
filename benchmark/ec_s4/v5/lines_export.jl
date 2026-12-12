# v5 S2b (prereg 20261212T120849Z part 7): the source stack of every statement of an exported key's IR, for the call
# sites of a VERIFIED-UNDER hypothesis. Included by spike/ir_inventory.jl when IR_LINES names an output file, after
# its walk (and after ir_export.jl when IR_EXPORT is also set); nothing it writes is a verdict input.
#
# The IR is rerun with debuginfo=:source in the same process (the statements are the same; only the line table is
# kept); each CodeInfo's statements are compared, as text, with the debuginfo=:none run the export used, and a
# CodeInfo whose statements differ is written with "same_ir": false and no frames.
#
# Output: {"ir_sha256", "julia", "methods": {"ROOT" | "ctor" | mi_key: {"same_ir": bool, "<stmt>": [[method, file,
# line], ...] (outermost first)}}}

function _frames(ci::Core.CodeInfo, i::Int)
    out = Any[]
    for n in Base.IRShow.buildLineInfoNode(ci.debuginfo, nothing, i)
        m = n.method
        name = m isa Core.MethodInstance ? (m.def isa Method ? string(m.def.module, ".", m.def.name) : string(m.def)) :
               m isa Method ? string(m.module, ".", m.name) : string(m)
        push!(out, Any[name, relpath_or(string(n.file)), Int(n.line)])
    end
    return out
end

function _lines_ci(plain::Core.CodeInfo, src::Core.CodeInfo)
    d = Dict{String,Any}("same_ir" => length(plain.code) == length(src.code) &&
                                      all(string(a) == string(b) for (a, b) in zip(plain.code, src.code)))
    d["same_ir"] || return d
    for i in 1:length(src.code)
        d[string(i)] = _frames(src, i)
    end
    return d
end

function _lines_tree!(methods, todo, depth)
    while !isempty(todo)
        mi, k = popfirst!(todo)
        haskey(methods, k) && continue
        depth > 20 && continue
        a = Base.code_typed_by_type(mi.specTypes; optimize=true)
        b = Base.code_typed_by_type(mi.specTypes; optimize=true, debuginfo=:source)
        (length(a) == 1 && length(b) == 1 && a[1][1] isa Core.CodeInfo && b[1][1] isa Core.CodeInfo) || continue
        methods[k] = _lines_ci(a[1][1], b[1][1])
        sub = Tuple{Core.MethodInstance,String}[]
        _invokes!(sub, b[1][1])
        _lines_tree!(methods, sub, depth + 1)
    end
end

function _invokes!(todo, ci)
    for (i, st) in enumerate(ci.code)
        if st isa Expr && st.head === :invoke && widen(ci.ssavaluetypes[i]) !== Union{}
            mi = mi_of(st.args[1])
            push!(todo, (mi, mi_key(mi)))
        end
    end
end

function export_lines(path, ci, sig, eq, mod, sys, out)
    src = Base.invokelatest(code_typed, f, sig; optimize=true, debuginfo=:source)[1][1]
    methods = Dict{String,Any}("ROOT" => _lines_ci(ci, src))
    todo = Tuple{Core.MethodInstance,String}[]
    _invokes!(todo, src)
    if sys != "burgers"
        C = Base.invokelatest(getglobal, mod, Symbol("CompressibleEulerEquations$(sys[end-1:end-1])D"))
        a = Base.invokelatest(code_typed, C, Tuple{Float64}; optimize=true)
        b = Base.invokelatest(code_typed, C, Tuple{Float64}; optimize=true, debuginfo=:source)
        if length(a) == 1 && length(b) == 1
            methods["ctor"] = _lines_ci(a[1][1], b[1][1])
            _invokes!(todo, b[1][1])
        end
    end
    _lines_tree!(methods, todo, 1)
    open(io -> tojson(io, Dict{String,Any}("ir_sha256" => out["ir_sha256"], "julia" => string(VERSION),
                                           "methods" => methods)), path, "w")
end
