# The Julia side of julia_scope_diff.py (entry 20261211T094846Z-ec-s4-v4-a1-julia-scope-diff-entry.md, item 2a).
# Parses each file given on the command line with Julia's own parser; loads no package and evaluates nothing.
# Prints tab-separated lines (no JSON package: nothing is loaded):
#   V  <VERSION>
#   J  <file>  <qualified 0|1>  <first line>  <last line>      one per @muladd macrocall, JuliaSyntax byte spans
#   E  <file>  <qualified 0|1>  <first line>  <L>  <U>         one per @muladd macrocall, Meta.parseall cross-check
#   X  <file>  <message>                                        the file does not parse
# J and E lines of one file come in the same pre-order (outer call before the calls in its arguments).

const JS = Base.JuliaSyntax
const MULADD = Symbol("@muladd")

leaves(n) = JS.haschildren(n) ? reduce(vcat, [leaves(c) for c in JS.children(n)]; init=Any[]) : Any[n]

function js_calls!(out, n)
    if JS.kind(n) == JS.K"macrocall"
        name = JS.children(n)[1]
        ls = leaves(name)
        if !isempty(ls) && last(ls).val === MULADD
            src = n.source
            push!(out, (JS.kind(name) != JS.K"MacroName", JS.source_line(src, JS.first_byte(n)),
                        JS.source_line(src, JS.last_byte(n))))
        end
    end
    if JS.haschildren(n)
        for c in JS.children(n)
            js_calls!(out, c)
        end
    end
    out
end

function muladd_name(x)
    x === MULADD && return (true, false)
    if x isa Expr && x.head === :. && last(x.args) isa QuoteNode && last(x.args).value === MULADD
        return (true, true)
    end
    (false, false)
end

function max_lnn(x, m)
    if x isa LineNumberNode
        return max(m, x.line)
    elseif x isa Expr
        for a in x.args
            m = max_lnn(a, m)
        end
    end
    m
end

# U: the last line a statement here can reach (item 2a): the next statement's line - 1 in the nearest enclosing
# block that has a next statement (that line itself when it is on the same line), else the file's last line.
function expr_calls!(out, x, U)
    x isa Expr || return out
    if x.head in (:block, :toplevel)
        cur = 0
        for (i, a) in enumerate(x.args)
            if a isa LineNumberNode
                cur = a.line
                continue
            end
            k = findnext(b -> b isa LineNumberNode, x.args, i + 1)
            Ui = k === nothing ? U : (x.args[k].line > cur ? x.args[k].line - 1 : x.args[k].line)
            expr_calls!(out, a, Ui)
        end
        return out
    end
    if x.head === :macrocall
        ok, qual = muladd_name(x.args[1])
        if ok
            push!(out, (qual, x.args[2].line, max_lnn(x, x.args[2].line), U))
        end
    end
    for a in x.args
        expr_calls!(out, a, U)
    end
    out
end

has_error(x) = x isa Expr && (x.head in (:error, :incomplete) || any(has_error, x.args))

function main(files)
    println("V\t", VERSION)
    for f in files
        text = read(f, String)
        nlines = count(==('\n'), text) + (endswith(text, "\n") || isempty(text) ? 0 : 1)
        local js, ex
        try
            js = js_calls!(Any[], JS.parseall(JS.SyntaxNode, text; filename=f))
            e = Meta.parseall(text; filename=f)
            has_error(e) && error("Meta.parseall returned an :error / :incomplete node")
            ex = expr_calls!(Any[], e, nlines)
        catch err
            println("X\t", f, "\t", replace(sprint(showerror, err), r"\s+" => " "))
            continue
        end
        for (q, a, b) in js
            println("J\t", f, "\t", Int(q), "\t", a, "\t", b)
        end
        for (q, a, L, U) in ex
            println("E\t", f, "\t", Int(q), "\t", a, "\t", L, "\t", U)
        end
    end
end

main(ARGS)
