# Route (b), round 2: statement evaluation helper, copied from exec_spike/stmt_eval.jl (EXPLORATORY there); only this
# header changed. Statement evaluation is NON-ACCEPTING: it clears nothing; the AMENDMENT route (b) (1) lets the control
# use it, because the control checks the reproduction chain, not guard clearing.
#
# A table that the repository builds inline (a test, a benchmark, a precompile workload) is not reachable through a
# function call. The helper parses the cited source file with Meta.parseall (unchanged text, the file at the
# record's commit), picks the top-level-or-nested statements that START on the cited lines, and evaluates them in
# order, unchanged, in a fresh module that has run the cited `using` lines. The repository's own constructor is then
# one of the evaluated statements (or is called by the adapter, cited) and the adapter reads the stored table.
# Docstring doctests: the `julia> ` input lines of a jldoctest block (what Documenter evaluates) are parsed the
# same way. Commented-out code is never evaluated.
#
# Exact conversion: Integer and Rational stay exact; Float64 / BigFloat values are converted exactly with
# Rational{BigInt}(x) and flagged as floats.

module StmtEval

export statements_at, eval_statements, doctest_inputs, exact_entry, tableau_reading, json

"Collect (line, expr) for every statement in `ex` (recursing into blocks, macro calls, let/for bodies)."
function collect_statements!(acc, ex, line=0)
    if ex isa Expr
        args = ex.args
        cur = line
        if ex.head in (:toplevel, :block)
            for a in args
                if a isa LineNumberNode
                    cur = a.line
                elseif a isa Expr
                    push!(acc, (cur, a))
                    collect_statements!(acc, a, cur)
                end
            end
        else
            for a in args
                if a isa LineNumberNode
                    cur = a.line
                elseif a isa Expr
                    collect_statements!(acc, a, cur)
                end
            end
        end
    end
    return acc
end

"Statements (as written) that start on one of `lines` in `file`, in source order."
function statements_at(file::AbstractString, lines)
    src = read(file, String)
    top = Meta.parseall(src; filename=file)
    acc = Tuple{Int,Any}[]
    collect_statements!(acc, top)
    sel = [(l, e) for (l, e) in acc if l in lines && !(e isa Expr && e.head == :macrocall &&
                                                     length(e.args) >= 3 && e.args[end] isa Expr &&
                                                     e.args[end].head == :block)]
    return sel
end

"Inputs of the jldoctest block lines `lines` of `file` (Documenter's `julia> ` prompt stripped)."
function doctest_inputs(file::AbstractString, lines)
    text = readlines(file)
    out = Tuple{Int,Any}[]
    for l in lines
        s = strip(text[l])
        startswith(s, "julia> ") || error("line $l of $file is not a doctest input")
        push!(out, (l, Meta.parse(s[8:end])))
    end
    return out
end

function eval_statements(mod::Module, stmts)
    for (l, e) in stmts
        Core.eval(mod, e)
    end
    return mod
end

isfloat(x) = x isa AbstractFloat
exact_rat(x::Integer) = Rational{BigInt}(x)
exact_rat(x::Rational) = Rational{BigInt}(x)
exact_rat(x::AbstractFloat) = Rational{BigInt}(x)
exact_str(x) = (r = exact_rat(x); string(numerator(r), "/", denominator(r)))

function exact_entry(x)
    d = Dict{String,Any}("value" => exact_str(x), "float" => isfloat(x), "type" => string(typeof(x)))
    isfloat(x) && (d["repr"] = repr(x))
    return d
end

"Butcher reading of a table with fields A, b, c (1-based positions, every stored entry)."
function tableau_reading(A, b, c)
    r = Dict{String,Any}()
    for i in axes(A, 1), j in axes(A, 2)
        r["A[$i][$j]"] = exact_entry(A[i, j])
    end
    for j in eachindex(b)
        r["b[$j]"] = exact_entry(b[j])
    end
    if c !== nothing
        for i in eachindex(c)
            r["c[$i]"] = exact_entry(c[i])
        end
    end
    return r
end

# minimal JSON writer (no package dependency)
json(x::AbstractString) = "\"" * escape_string(x) * "\""
json(x::Bool) = x ? "true" : "false"
json(x::Nothing) = "null"
json(x::Integer) = string(x)
json(x::AbstractVector) = "[" * join((json(v) for v in x), ", ") * "]"
function json(d::AbstractDict)
    ks = sort!(collect(keys(d)))
    # keep "note" first so the file's first line says EXPLORATORY
    if "note" in ks
        filter!(!=("note"), ks); pushfirst!(ks, "note")
    end
    "{" * join((json(string(k)) * ": " * json(d[k]) for k in ks), ",\n ") * "}"
end

end
