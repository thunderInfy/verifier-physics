# Julia side of benchmark/stepmap/population.py (s13.2). Reads framed source files on stdin, parses each with
# Julia's own parser (Meta.parseall), and prints one JSON object per line on stdout: one "file" record per file and
# one "def" record per function definition. It decides nothing: every criterion is applied by population.py.
#
# Input frames (from population.py): a line "FILE <repo> <path> <nbytes>", then exactly nbytes of UTF-8 source.
# A line "END" ends the stream. No network, no package loading: Base only.
#
# A "def" record: repo, path, line (of the definition), name (as written, qualified names kept, e.g. Base.step),
# functor_type (for `(x::T)(args) = ...`), args (name and type text of every positional and keyword argument),
# nested (true when the definition sits inside another function body), doc (the docstring attached by @doc, or
# null), calls (every call in the body: callee text, root symbol, attribute chain, line, argroots = root symbols of
# its arguments), assigned (symbols bound by
# an assignment, `local` or `for` target anywhere in the body, macro arguments such as @unpack included), ccall (the
# body has a ccall or @ccall). A "file" record: repo, path, error (parse error text or null), imports (module names of every
# `using` / `import`), exports (names in `export` and `public` statements).

function jstr(io, s::AbstractString)
    print(io, '"')
    for c in s
        if !isvalid(c)
            print(io, "\\ufffd")
        elseif c == '"'
            print(io, "\\\"")
        elseif c == '\\'
            print(io, "\\\\")
        elseif c == '\n'
            print(io, "\\n")
        elseif c == '\t'
            print(io, "\\t")
        elseif c == '\r'
            print(io, "\\r")
        elseif UInt32(c) < 0x20 || UInt32(c) == 0x7f
            print(io, "\\u", lpad(string(UInt32(c), base=16), 4, '0'))
        elseif UInt32(c) > 0xffff
            u = UInt32(c) - 0x10000
            print(io, "\\u", lpad(string(0xd800 + (u >> 10), base=16), 4, '0'))
            print(io, "\\u", lpad(string(0xdc00 + (u & 0x3ff), base=16), 4, '0'))
        else
            print(io, c)
        end
    end
    print(io, '"')
end

jval(io, x::Nothing) = print(io, "null")
jval(io, x::Bool) = print(io, x ? "true" : "false")
jval(io, x::Integer) = print(io, x)
jval(io, x::AbstractString) = jstr(io, x)
function jval(io, x::AbstractVector)
    print(io, '[')
    for (i, v) in enumerate(x)
        i > 1 && print(io, ',')
        jval(io, v)
    end
    print(io, ']')
end
function jval(io, x::AbstractVector{<:Pair})
    print(io, '{')
    for (i, (k, v)) in enumerate(x)
        i > 1 && print(io, ',')
        jstr(io, String(k))
        print(io, ':')
        jval(io, v)
    end
    print(io, '}')
end

exprtext(x) = try
    string(x)
catch
    "?"
end

# A callee expression -> (root symbol or nothing, attribute chain).
function callee_chain(c)
    if c isa Symbol
        return (String(c), String[])
    elseif c isa Expr && c.head == :. && length(c.args) == 2 && c.args[2] isa QuoteNode
        r, ch = callee_chain(c.args[1])
        r === nothing && return (nothing, String[])
        return (r, vcat(ch, [String(c.args[2].value)]))
    end
    return (nothing, String[])
end

function argname_type(a)
    if a isa Symbol
        return (String(a), "")
    elseif a isa Expr
        if a.head == :(::)
            if length(a.args) == 2
                n, _ = argname_type(a.args[1])
                return (n, exprtext(a.args[2]))
            else
                return ("", exprtext(a.args[1]))
            end
        elseif a.head == :kw || a.head == :(=)
            return argname_type(a.args[1])
        elseif a.head == :... && length(a.args) == 1
            return argname_type(a.args[1])
        elseif a.head == :meta || a.head == :macrocall
            return ("", "")
        end
    end
    return ("", exprtext(a))
end

# Signature expression -> (name text, functor_type, args) or nothing for anonymous functions.
function parse_sig(sig)
    while sig isa Expr && (sig.head == :where || (sig.head == :(::) && length(sig.args) == 2 && sig.args[1] isa Expr && sig.args[1].head == :call))
        sig = sig.args[1]
    end
    (sig isa Expr && sig.head == :call) || return nothing
    head = sig.args[1]
    args = Any[]
    for a in sig.args[2:end]
        if a isa Expr && a.head == :parameters
            append!(args, a.args)
        else
            push!(args, a)
        end
    end
    al = [begin
        n, t = argname_type(a)
        ["name" => n, "type" => t]
    end for a in args]
    if head isa Expr && head.head == :(::)
        n, t = argname_type(head)
        pushfirst!(al, ["name" => n, "type" => t])
        return ("(::" * t * ")", t, al)
    elseif head isa Expr && head.head == :curly
        return (exprtext(head.args[1]), nothing, al)
    end
    return (exprtext(head), nothing, al)
end

mutable struct Ctx
    io::IO
    repo::String
    path::String
    imports::Vector{String}
    exports::Vector{String}
end

# Root symbols of call arguments (positional and keyword values; x, x.a.b, x... give x); others are skipped.
function argroots(args)
    out = String[]
    for a in args
        if a isa Expr && a.head == :parameters
            append!(out, argroots(a.args))
            continue
        end
        if a isa Expr && (a.head == :kw || a.head == :(=)) && length(a.args) == 2
            a = a.args[2]
        end
        if a isa Expr && a.head == :... && length(a.args) == 1
            a = a.args[1]
        end
        r, _ = callee_chain(a)
        r === nothing || push!(out, r)
    end
    return sort!(unique!(out))
end

# Symbols bound by an assignment target: a, (a, b), (; a, b), a::T; a call target (short definition) binds none.
function lhs_symbols(x)
    if x isa Symbol
        return [String(x)]
    elseif x isa Expr
        if x.head == :tuple || x.head == :parameters
            return reduce(vcat, map(lhs_symbols, x.args); init=String[])
        elseif x.head == :(::) && length(x.args) == 2
            return lhs_symbols(x.args[1])
        elseif x.head == :(=)
            return lhs_symbols(x.args[1])
        end
    end
    return String[]
end

# Walk a body collecting calls (with lines) and ccall; does not descend into nested definitions' signatures only.
function collect_calls!(calls, x, line::Ref{Int}, flags)
    if x isa LineNumberNode
        line[] = x.line
    elseif x isa Expr
        if x.head == :call
            c = x.args[1]
            if c === :ccall
                flags[:ccall] = true
            end
            r, ch = callee_chain(c)
            push!(calls, ["callee" => exprtext(c), "root" => r, "chain" => ch, "line" => line[],
                          "argroots" => argroots(x.args[2:end])])
        elseif x.head == :. && length(x.args) == 2 && x.args[2] isa Expr && x.args[2].head == :tuple
            # broadcast call f.(args)
            r, ch = callee_chain(x.args[1])
            push!(calls, ["callee" => exprtext(x.args[1]), "root" => r, "chain" => ch, "line" => line[],
                          "argroots" => argroots(x.args[2].args)])
        elseif x.head == :(=) || x.head == :local || x.head == :for
            for s in lhs_symbols(x.args[1])
                push!(flags[:assigned], s)
            end
        elseif x.head == :macrocall
            m = x.args[1]
            if m === Symbol("@ccall") || (m isa Expr && exprtext(m) == "Base.@ccall")
                flags[:ccall] = true
            end
            if length(x.args) >= 2 && x.args[2] isa LineNumberNode
                line[] = x.args[2].line
            end
        end
        for a in x.args
            collect_calls!(calls, a, line, flags)
        end
    end
end

function emit_def(ctx::Ctx, sig, body, line::Int, nested::Bool, doc)
    p = parse_sig(sig)
    p === nothing && return
    name, ftype, al = p
    calls = Any[]
    flags = Dict{Symbol,Any}(:ccall => false, :assigned => Set{String}())
    collect_calls!(calls, body, Ref(line), flags)
    rec = ["kind" => "def", "repo" => ctx.repo, "path" => ctx.path, "line" => line, "name" => name,
           "functor_type" => ftype, "args" => al, "nested" => nested, "doc" => doc, "calls" => calls,
           "assigned" => sort!(collect(flags[:assigned])), "ccall" => flags[:ccall]]
    jval(ctx.io, rec)
    print(ctx.io, '\n')
end

docstring(d) = d isa AbstractString ? String(d) : exprtext(d)

is_fdef(x) = x isa Expr && (x.head == :function || ((x.head == :(=)) && length(x.args) == 2 && begin
    s = x.args[1]
    while s isa Expr && (s.head == :where || (s.head == :(::) && length(s.args) == 2 && s.args[1] isa Expr))
        s = s.args[1]
    end
    s isa Expr && s.head == :call
end))

# Walk statements. `infunc`: inside a function body (definitions found there are nested).
function walk!(ctx::Ctx, x, line::Ref{Int}, infunc::Bool, doc=nothing)
    if x isa LineNumberNode
        line[] = x.line
        return
    end
    x isa Expr || return
    h = x.head
    if h == :macrocall
        m = x.args[1]
        if length(x.args) >= 2 && x.args[2] isa LineNumberNode
            line[] = x.args[2].line
        end
        isdoc = m isa GlobalRef && m.name === Symbol("@doc") || m === Symbol("@doc") ||
                (m isa Expr && exprtext(m) == "Core.@doc")
        if isdoc && length(x.args) >= 4
            walk!(ctx, x.args[4], line, infunc, docstring(x.args[3]))
            return
        end
        for a in x.args[2:end]
            walk!(ctx, a, line, infunc, doc)
        end
        return
    end
    if h in (:using, :import)
        for a in x.args
            if a isa Expr && a.head == :(:)
                push!(ctx.imports, join(map(exprtext, a.args[1].args), "."))
            elseif a isa Expr && a.head == :.
                push!(ctx.imports, join(map(exprtext, a.args), "."))
            else
                push!(ctx.imports, exprtext(a))
            end
        end
        return
    end
    if h in (:export, :public)
        append!(ctx.exports, map(exprtext, x.args))
        return
    end
    if is_fdef(x)
        sig = x.args[1]
        body = length(x.args) >= 2 ? x.args[2] : nothing
        # The parser opens a function body with the line number node of the signature line; use it when present
        # (a docstring's @doc node carries the docstring's first line instead).
        if body isa Expr && body.head == :block && !isempty(body.args) && body.args[1] isa LineNumberNode
            line[] = body.args[1].line
        end
        emit_def(ctx, sig, body, line[], infunc, doc)
        if body !== nothing
            walk!(ctx, body, Ref(line[]), true)
        end
        return
    end
    for a in x.args
        walk!(ctx, a, line, infunc)
    end
end

function process(io, repo, path, src)
    ctx = Ctx(io, repo, path, String[], String[])
    err = nothing
    ex = try
        Meta.parseall(src; filename=path)
    catch e
        err = sprint(showerror, e)
        nothing
    end
    if ex !== nothing
        # Meta.parseall returns an :error or :incomplete node inside :toplevel when the source does not parse.
        for a in ex.args
            if a isa Expr && a.head in (:error, :incomplete)
                err = exprtext(a)
                break
            end
        end
    end
    if err === nothing
        walk!(ctx, ex, Ref(1), false)
    end
    rec = ["kind" => "file", "repo" => repo, "path" => path, "error" => err, "imports" => ctx.imports,
           "exports" => ctx.exports]
    jval(io, rec)
    print(io, '\n')
end

function main()
    inp = stdin
    out = stdout
    while true
        hdr = readline(inp)
        hdr == "END" && break
        isempty(hdr) && eof(inp) && break
        parts = split(hdr, ' ')
        parts[1] == "FILE" || error("bad frame: " * hdr)
        repo = String(parts[2])
        n = parse(Int, parts[end])
        path = join(parts[3:end-1], ' ')
        src = String(read(inp, n))
        process(out, repo, path, src)
    end
    flush(out)
end

main()
