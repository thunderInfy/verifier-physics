# EC s4 Julia differential, Julia side (prereg 2026-12-10 PREREG EC S4 JULIA DIFFERENTIAL, D4, D5, D9).
#
#     julia diff_julia.jl JOBS OUT [MAX_TOYS]
#
# JOBS (written by diff_run.py), per toy:
#     TOY <id> <struct name> <param kind: gamma|gravity|none> <nbytes>
#     <exactly nbytes bytes of case.jl>
#     E <k> <dir: integer orientation or n> <param m:e> <u_ll m:e ...> | <u_rr m:e ...> | <normal m:e ...>
#     END
# Numbers are m:e = m * 2^e (exact in Float64). OUT gets one block per toy, written at once and flushed:
#     L <id> OK | L <id> ERR <message>                  load of prelude + case.jl into a fresh module
#     P <id> OK | P <id> BAD <message>                  Meta.parseall of case.jl alone (D9)
#     V <id> <k> <dir> <prec> OK <close 0|1> <v1> <v2> ...   prec 256, 1024 (BigFloat) or 64 (Float64)
#     V <id> <k> <dir> <prec> ERR <message>              thrown, or a non-finite component (NONFINITE)
#     D <id>
# Toys already marked D in OUT are skipped (resume). At most MAX_TOYS toys per process (memory: modules are never
# freed), then exit 0; the driver starts a new process until every toy is done.

const PRELUDE = """
SVector(xs...) = [xs...]
const _LM_CLOSE = Ref(false)
_lm_note(x, y) = (abs(x / y - 1) < 2.0^-20 && (_LM_CLOSE[] = true); nothing)
ln_mean(x, y) = (_lm_note(x, y); (x - y) / (log(x) - log(y)))
inv_ln_mean(x, y) = (_lm_note(x, y); (log(x) - log(y)) / (x - y))
"""

msg(e) = replace(first(sprint(showerror, e), 300), r"\s+" => " ")

function parse_ok(src)
    ex = try
        Meta.parseall(src)
    catch e
        return "BAD " * msg(e)
    end
    bad = Ref("")
    walk(x) = nothing
    function walk(x::Expr)
        if x.head in (:error, :incomplete)
            bad[] = string(x.head, " ", replace(first(string(x.args), 200), r"\s+" => " "))
            return
        end
        foreach(walk, x.args)
    end
    walk(ex)
    return bad[] == "" ? "OK" : "BAD " * bad[]
end

function num(s::AbstractString, ::Type{T}) where {T}
    m, e = split(s, ':')
    return ldexp(T(parse(Int, m)), parse(Int, e))
end

fmt(x::BigFloat) = string(x)
fmt(x::Float64) = repr(x)
fmt(x::Real) = string(x)

function evaluate(io, m, id, T, pkind, ev, prec)
    k, dir, par, ul, ur, nv = ev
    try
        vals = Any[]
        cl = false
        function go(::Type{F}) where {F}
            eqT = getfield(m, Symbol(T))
            eq = pkind == "none" ? Base.invokelatest(eqT) : Base.invokelatest(eqT, num(par, F))
            uL = [num(s, F) for s in ul]
            uR = [num(s, F) for s in ur]
            d = dir == "n" ? [num(s, F) for s in nv] : parse(Int, dir)
            getfield(m, :_LM_CLOSE)[] = false
            r = Base.invokelatest(getfield(m, :flux_case), uL, uR, d, eq)
            cl = getfield(m, :_LM_CLOSE)[]
            return r isa Number ? Any[r] : collect(Any, r)
        end
        if prec == 64
            vals = go(Float64)
        else
            vals = setprecision(BigFloat, prec) do
                go(BigFloat)
            end
        end
        if !all(v -> v isa Real && isfinite(v), vals)
            println(io, "V $id $k $dir $prec ERR NONFINITE ", join(string.(vals), " "))
        else
            println(io, "V $id $k $dir $prec OK ", cl ? 1 : 0, " ", join(fmt.(vals), " "))
        end
    catch e
        println(io, "V $id $k $dir $prec ERR ", msg(e))
    end
end

function main()
    jobs, out = ARGS[1], ARGS[2]
    maxtoys = length(ARGS) >= 3 ? parse(Int, ARGS[3]) : typemax(Int)
    done = Set{String}()
    if isfile(out)
        for line in eachline(out)
            startswith(line, "D ") && push!(done, strip(line[3:end]))
        end
    end
    n = 0
    fo = open(out, "a")
    fj = open(jobs, "r")
    while !eof(fj)
        hdr = readline(fj)
        isempty(hdr) && continue
        _, id, T, pkind, nb = split(hdr)
        src = String(read(fj, parse(Int, nb)))
        evs = []
        while true
            line = readline(fj)
            line == "END" && break
            isempty(line) && continue
            parts = split(line)
            k, dir, par = parts[2], parts[3], parts[4]
            rest = join(parts[5:end], " ")
            segs = split(rest, "|")
            push!(evs, (k, dir, par, split(segs[1]), split(segs[2]), length(segs) >= 3 ? split(segs[3]) : String[]))
        end
        id in done && continue
        n >= maxtoys && break
        n += 1
        io = IOBuffer()
        m = Module(Symbol("toy_", id))
        loaded = try
            Base.include_string(m, PRELUDE, "prelude.jl")
            Base.include_string(m, src, "case.jl")
            println(io, "L $id OK")
            true
        catch e
            println(io, "L $id ERR ", msg(e))
            false
        end
        println(io, "P $id ", parse_ok(src))
        if loaded
            for ev in evs, prec in (256, 1024, 64)
                evaluate(io, m, id, T, pkind, ev, prec)
            end
        end
        println(io, "D $id")
        write(fo, take!(io))
        flush(fo)
    end
    close(fo)
    # exit code 0 always; the driver counts the D lines
end

main()
