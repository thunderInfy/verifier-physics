# EC s4 batch D truth check, Julia side (prereg 20261210T153143Z-ec-s4-batch-d-decision.md, D4; driven by truth_d.py).
#
#     julia --startup-file=no truth_d.jl JOBS OUT
#
# JOBS (written by truth_d.py), one item per line, fields separated by single tabs:
#     PKG     <package name>  <absolute path of the package's module file src/<name>.jl>
#     KEY     <function name> <file relative to the package directory> <line>
#     SYS     <euler|burgers> <d>
#     C       <call id> <dir: orientation integer or n> <gamma> <u_ll> <u_rr> <normal>
# Every number is an exact rational "num/den" (decimal integers); a vector is its rationals joined by spaces; an
# absent gamma or normal is "-". Each call is evaluated three times: with BigFloat inputs at 200 bits (each input the
# correctly rounded quotient num/den; tag 200), with Float64 inputs (each input the correctly rounded rational; tag 64)
# and with BigFloat inputs at 200 bits that are the Float64 inputs converted exactly (tag 200r; amendment A-D4 of
# prereg entry 20261210T185724Z-ec-s4-batch-d-d4-amendment.md compares the Float64 run against this one).
#
# OUT gets, flushed line by line (so a timeout leaves what was done):
#     VERSION <julia version>
#     LOAD OK | LOAD ERR <message>               include of the module file into a fresh module
#     METHOD <file>:<line> | METHOD none          the method of KEY's name defined at KEY's file and line
#     STRUCT <name> | STRUCT ERR <message>        the equations struct used (constructed per call: S(gamma) or S())
#     V <call id> <prec> OK <c1> <c2> ...         prec 200, 64 or 200r (see above); components as decimal text
#     V <call id> <prec> NONFINITE <c1> ...       some component is Inf or NaN
#     V <call id> <prec> ERR <message>            thrown (incl. a result that is not a tuple/vector of reals)
#     W <call id> <prec> <file>:<line>            the method the call dispatched to (first call of each prec only)
#     DONE

const BIG_BITS = 200

msg(e) = replace(first(sprint(showerror, e), 300), r"\s+" => " ")

function rat(s::AbstractString, ::Type{T}) where {T}
    a, b = split(s, '/')
    n, d = parse(BigInt, a), parse(BigInt, b)
    T === BigFloat && return BigFloat(n) / BigFloat(d)
    return T(n // d)
end

# an input of run `prec`: "200" exact at 200 bits, "64" Float64, "200r" the Float64 value converted exactly to BigFloat
function input(s::AbstractString, prec::AbstractString)
    prec == "64" && return rat(s, Float64)
    prec == "200r" && return BigFloat(rat(s, Float64))
    return rat(s, BigFloat)
end

vec_of(s, prec::AbstractString) = [input(x, prec) for x in split(s, ' ')]

fmt(x::BigFloat) = string(x)
fmt(x::Float64) = repr(x)
fmt(x) = string(x)

where_of(m::Method) = string(basename(string(m.file)), ":", m.line)

# The equations struct: a struct type (not abstract) defined in the package module whose type is accepted by the
# key method's fourth argument; if several are, the one whose name matches the system (Euler + "<d>D", or
# Burgers); if still several, the exact name CompressibleEulerEquations<d>D / InviscidBurgersEquation1D.
function find_struct(pkg::Module, argT, kind::AbstractString, d::Int)
    cands = Any[]
    for nm in names(pkg; all = true)
        isdefined(pkg, nm) || continue
        T = getfield(pkg, nm)
        T isa Type || continue
        U = Base.unwrap_unionall(T)
        U isa DataType || continue
        (isabstracttype(U) || !isstructtype(U)) && continue
        parentmodule(U) === pkg || continue
        string(nameof(U)) == string(nm) || continue
        T <: argT || continue
        push!(cands, T)
    end
    length(cands) == 1 && return cands[1]
    namerule(T) = (s = string(nameof(Base.unwrap_unionall(T)));
                   kind == "burgers" ? occursin("Burgers", s) : (occursin("Euler", s) && occursin("$(d)D", s)))
    c2 = filter(namerule, cands)
    length(c2) == 1 && return c2[1]
    exact = kind == "burgers" ? "InviscidBurgersEquation1D" : "CompressibleEulerEquations$(d)D"
    c3 = filter(T -> string(nameof(Base.unwrap_unionall(T))) == exact, c2)
    length(c3) == 1 && return c3[1]
    error("equations struct: $(length(cands)) candidate(s) accepted by the key method, $(length(c2)) by name")
end

function main(jobs_path, out_path)
    lines = readlines(jobs_path)
    out = open(out_path, "w")
    say(s) = (println(out, s); flush(out))
    say("VERSION $(VERSION)")
    pkgname, modfile = "", ""
    fname, kfile, kline = "", "", 0
    kind, d = "", 0
    calls = Vector{Vector{SubString{String}}}()
    for l in lines
        f = split(l, '\t')
        if f[1] == "PKG"
            pkgname, modfile = f[2], f[3]
        elseif f[1] == "KEY"
            fname, kfile, kline = f[2], f[3], parse(Int, f[4])
        elseif f[1] == "SYS"
            kind, d = f[2], parse(Int, f[3])
        elseif f[1] == "C"
            push!(calls, f)
        end
    end
    sandbox = Module(:TruthDSandbox)
    pkg = try
        Base.include(sandbox, modfile)
        getfield(sandbox, Symbol(pkgname))
    catch e
        say("LOAD ERR " * msg(e))
        say("DONE")
        close(out)
        return
    end
    say("LOAD OK")
    fn = try
        getfield(pkg, Symbol(fname))
    catch e
        say("STRUCT ERR key function not found: " * msg(e))
        say("DONE")
        close(out)
        return
    end
    argT = Any
    km = nothing
    for m in Base.invokelatest(methods, fn)
        if endswith(replace(string(m.file), '\\' => '/'), "/" * kfile) && m.line == kline
            km = m
        end
    end
    if km === nothing
        say("METHOD none")
    else
        say("METHOD " * where_of(km))
        sig = Base.unwrap_unionall(km.sig)
        if length(sig.parameters) >= 5
            a = sig.parameters[5]
            argT = a isa TypeVar ? a.ub : a
        end
    end
    S = try
        Base.invokelatest(find_struct, pkg, argT, kind, d)
    catch e
        say("STRUCT ERR " * msg(e))
        say("DONE")
        close(out)
        return
    end
    say("STRUCT " * string(S))
    seen = Set{String}()
    for c in calls
        cid, dir, gam, ul, ur, nv = c[2], c[3], c[4], c[5], c[6], c[7]
        for prec in ("200", "64", "200r")
            res = try
                setprecision(BigFloat, BIG_BITS) do
                    eq = kind == "burgers" ? Base.invokelatest(S) : Base.invokelatest(S, input(gam, prec))
                    uL, uR = vec_of(ul, prec), vec_of(ur, prec)
                    o = dir == "n" ? vec_of(nv, prec) : parse(Int, dir)
                    if !(prec in seen)
                        push!(seen, prec)
                        w = Base.invokelatest(which, fn, Tuple{typeof(uL), typeof(uR), typeof(o), typeof(eq)})
                        say("W $cid $prec " * where_of(w))
                    end
                    r = Base.invokelatest(fn, uL, uR, o, eq)
                    vals = r isa Real ? Any[r] : collect(Any, r)
                    all(v -> v isa Real, vals) || error("result is not a collection of reals: $(typeof(r))")
                    tag = all(isfinite, vals) ? "OK" : "NONFINITE"
                    "V $cid $prec $tag " * join((fmt(v) for v in vals), " ")
                end
            catch e
                "V $cid $prec ERR " * msg(e)
            end
            say(res)
        end
    end
    say("DONE")
    close(out)
end

main(ARGS[1], ARGS[2])
