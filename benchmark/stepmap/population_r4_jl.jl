# Julia side of benchmark/stepmap/population_r4.py (s14 R4-(iii) gate). Reads framed source files on stdin, parses
# each with Julia's own parser (Meta.parseall), as benchmark/stepmap/population_jl.jl does, and prints one JSON object
# per line on stdout: one "def" record per function definition, with the definition line computed exactly as
# population_jl.jl computes it (so records match population.json ids), and the body as an expression tree. It decides
# nothing: the gate is applied by population_r4.py. Base only; no network, no package loading.
#
# Input frames: a line "FILE <repo> <path> <nbytes>", then exactly nbytes of UTF-8 source; a line "END" ends the stream.
#
# A "def" record: repo, path, line, name, functor_type, args (name and type text of every positional and keyword
# argument, the functor argument first), nested, npos_min/npos_max (positional arity, -1 = unbounded; added for the
# one-level reading of the R4-(iii) AMENDMENT), body (tree). A "file" record: repo, path, error.
# Tree encoding: ["S", name] symbol (GlobalRef: its name); ["L", line] line number node; ["Q", tree] quoted node;
# ["N", text] number; ["T"] string or other literal; ["E", head, [trees]] expression; ["O"] anything else.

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

# Expression tree -> nested vectors (see the encoding above).
function tree(x)
    if x isa Symbol
        return Any["S", String(x)]
    elseif x isa GlobalRef
        return Any["S", String(x.name)]
    elseif x isa LineNumberNode
        return Any["L", x.line]
    elseif x isa QuoteNode
        return Any["Q", tree(x.value)]
    elseif x isa Number
        return Any["N", exprtext(x)]
    elseif x isa AbstractString || x isa Char
        return Any["T"]
    elseif x isa Expr
        return Any["E", String(x.head), Any[tree(a) for a in x.args]]
    end
    return Any["O"]
end

# ---- definition discovery: copied from population_jl.jl so that names, args and lines are identical ----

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

# Positional arity of a signature, for one-level reading (R4-(iii) AMENDMENT): (required, maximum; -1 = unbounded).
# Keyword arguments (after ;) do not count; a positional argument with a default is optional; x... is unbounded.
# Not part of the definition walk copied from population_jl.jl; it only adds two fields to each record.
function arity(sig)
    while sig isa Expr && (sig.head == :where || (sig.head == :(::) && length(sig.args) == 2 && sig.args[1] isa Expr && sig.args[1].head == :call))
        sig = sig.args[1]
    end
    lo, hi = 0, 0
    (sig isa Expr && sig.head == :call) || return (lo, hi)
    for a in sig.args[2:end]
        if a isa Expr && a.head == :parameters
            continue
        elseif a isa Expr && a.head == :...
            hi = -1
        elseif a isa Expr && a.head == :kw
            hi >= 0 && (hi += 1)
        else
            lo += 1
            hi >= 0 && (hi += 1)
        end
    end
    return (lo, hi)
end

struct Ctx
    io::IO
    repo::String
    path::String
end

function emit_def(ctx::Ctx, sig, body, line::Int, nested::Bool)
    p = parse_sig(sig)
    p === nothing && return
    name, ftype, al = p
    lo, hi = arity(sig)
    rec = ["kind" => "def", "repo" => ctx.repo, "path" => ctx.path, "line" => line, "name" => name,
           "functor_type" => ftype, "args" => al, "nested" => nested, "npos_min" => lo, "npos_max" => hi,
           "body" => tree(body)]
    jval(ctx.io, rec)
    print(ctx.io, '\n')
end

is_fdef(x) = x isa Expr && (x.head == :function || ((x.head == :(=)) && length(x.args) == 2 && begin
    s = x.args[1]
    while s isa Expr && (s.head == :where || (s.head == :(::) && length(s.args) == 2 && s.args[1] isa Expr))
        s = s.args[1]
    end
    s isa Expr && s.head == :call
end))

function walk!(ctx::Ctx, x, line::Ref{Int}, infunc::Bool)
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
            walk!(ctx, x.args[4], line, infunc)
            return
        end
        for a in x.args[2:end]
            walk!(ctx, a, line, infunc)
        end
        return
    end
    if h in (:using, :import, :export, :public)
        return
    end
    if is_fdef(x)
        sig = x.args[1]
        body = length(x.args) >= 2 ? x.args[2] : nothing
        if body isa Expr && body.head == :block && !isempty(body.args) && body.args[1] isa LineNumberNode
            line[] = body.args[1].line
        end
        emit_def(ctx, sig, body, line[], infunc)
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
    ctx = Ctx(io, repo, path)
    err = nothing
    ex = try
        Meta.parseall(src; filename=path)
    catch e
        err = sprint(showerror, e)
        nothing
    end
    if ex !== nothing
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
    jval(io, ["kind" => "file", "repo" => repo, "path" => path, "error" => err])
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
