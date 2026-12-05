# Round-3 layer 1 in Julia (benchmark/ARTIFACT_PREREG.md s13.3 and its 2026-12-04 floating-point amendment): the
# same probe semantics as physverify/stepmap/forms.py and probe.py, emitting the same TRACE JSON, which
# physverify.stepmap.recognise.analyse turns into the verdict (one recogniser for both languages; judge.py and the
# scorers are shared).
#
# LinearForm <: Number: an exact map basis => Rational{BigInt}, basis ("y",) / ("k", j) for a scalar state and
# ("y", i) / ("k", j, i) (i 0-based, as numpy's) for a vector state. Linear ops (+, - between forms of one probed
# call, form * real, real * form, form / nonzero real) give a LinearForm; broadcasting works elementwise on arrays of
# forms. Adding the exact number 0 is the identity. Every other op on a form gives an Opaque that remembers its first
# nonlinear op (name, class, site) and whether every form it came from was y-free; comparisons and conversions stop
# the probe exactly as on the Python side (see forms.py's docstring; the class names are the same strings).
# A raise records the site: the first stack frame whose file is an absolute path outside this file, Julia's own
# base and stdlib (paths under share/julia, or relative paths) and the caller's glue files, as file:line.
# Julia has no BaseException: a repository's `catch` can swallow a ProbeRaise, so every raise is also kept on the run
# and the first one counts (as on the Python side).
#
# Floating-point metadata (Meta(n, S, fp)) follows forms.py exactly: a Float64 that enters with no operation is
# EXACT iff dyadic with denominator <= 2^20, else one parse rounding; an op with an fp operand counts one rounding when
# its exact result is not a double; sums take the max n, products and quotients the sum (Higham's lemma 3.1); S is
# the sum of absolute values of the terms. Rational and integer arithmetic is exact.
module StepProbe

using LinearAlgebra

export LinearForm, Opaque, ExactNum, collect_trace, trace_json

const IMPLICIT = "implicit solve"
const ADAPTIVE = "adaptive step control"
const NONLINEAR = "nonlinear op on the state"
const BRANCH = "data-dependent branch"
const OTHER = "other"
const BRANCH_ON_OPAQUE = "branch on a nonlinear value"
const OPAQUE = "opaque"

const Q = Rational{BigInt}
const SMALL_DYADIC = big(2)^20
const PROBE_FILE = abspath(@__FILE__)
const PAIRS = ((Q(1, 2), Q(1, 8)), (Q(3, 4), Q(1, 16)), (Q(5, 8), Q(1, 32)))
const BUDGET = 40

# ---------------------------------------------------------------- metadata

struct Meta
    n::Union{Int,Nothing}
    S::Q
    fp::Bool
end

exact_meta(v) = Meta(0, abs(Q(v)), false)
float_meta(v::Q) = Meta(denominator(v) <= SMALL_DYADIC ? 0 : 1, abs(v), true)
function is_double(v::Q)
    f = Float64(v)
    return isfinite(f) && Q(f) == v
end
rnd(fp, v) = (fp && !is_double(v)) ? 1 : 0
function meta_add(a::Meta, b::Meta, v::Q)
    fp = a.fp || b.fp
    n = (a.n === nothing || b.n === nothing) ? nothing : max(a.n, b.n) + rnd(fp, v)
    return Meta(n, a.S + b.S, fp)
end
function meta_mul(a::Meta, b::Meta, v::Q)
    fp = a.fp || b.fp
    n = (a.n === nothing || b.n === nothing) ? nothing : a.n + b.n + rnd(fp, v)
    return Meta(n, a.S * b.S, fp)
end
function meta_div(a::Meta, b::Meta, bv::Q, v::Q)
    fp = a.fp || b.fp
    n = (a.n === nothing || b.n === nothing) ? nothing : a.n + b.n + rnd(fp, v)
    return Meta(n, a.S / abs(bv), fp)
end

# ---------------------------------------------------------------- run, raise, site

mutable struct Run
    mode::Symbol
    answer::Bool
    budget::Union{Int,Nothing}
    glue::Vector{String}
    calls::Vector{Any}          # (state value or "opaque", time Q or "opaque", Meta or nothing)
    raises::Vector{Any}
    used_float::Bool
    opaque_branches::Vector{Int}
end

struct ProbeRaise <: Exception
    op::String
    cls::String
    site::Union{String,Nothing}
    origin::Union{Dict{String,Any},Nothing}
    ydiff::Union{Bool,Nothing}
    detail::String
end
Base.showerror(io::IO, e::ProbeRaise) = print(io, "$(e.cls): $(e.op) at $(e.site)")

struct BudgetHit <: Exception end

function raise_site(run)
    for fr in stacktrace()
        file = string(fr.file)
        (isabspath(file) && file != PROBE_FILE && !occursin("/share/julia/", file) && !(file in run.glue)) || continue
        return "$(file):$(fr.line)"
    end
    return nothing
end

function stop!(run, op, cls; origin=nothing, ydiff=nothing, detail="")
    e = ProbeRaise(op, cls, raise_site(run), origin, ydiff, detail)
    push!(run.raises, e)
    throw(e)
end

# ---------------------------------------------------------------- ExactNum: t and h

struct ExactNum <: Real
    v::Q
    meta::Meta
    run::Run
end
ExactNum(v, run) = ExactNum(Q(v), exact_meta(v), run)

function scalar(run, x)
    x isa Bool && return (Q(Int(x)), exact_meta(Int(x)))
    x isa Integer && return (Q(x), exact_meta(x))
    x isa ExactNum && return (x.v, x.meta)
    x isa Rational && return (Q(x), exact_meta(x))
    if x isa AbstractFloat
        run.used_float = true
        isfinite(x) || stop!(run, "non-finite float", OTHER)
        v = Q(x)
        return (v, float_meta(v))
    end
    return nothing
end

for (op, kind) in ((:+, :add), (:-, :add), (:*, :mul), (:/, :div))
    @eval function _enop(::typeof($op), xv, xm, yv, ym, run)
        $(kind == :div ? :(iszero(yv) && throw(DivideError())) : :nothing)
        r = $op(xv, yv)
        m = $(kind == :add ? :(meta_add(xm, ym, r)) : kind == :mul ? :(meta_mul(xm, ym, r)) :
              :(meta_div(xm, ym, yv, r)))
        return ExactNum(r, m, run)
    end
    @eval Base.$op(a::ExactNum, b::ExactNum) = _enop($op, a.v, a.meta, b.v, b.meta, a.run)
    for T in (:Bool, :Integer, :Rational, :AbstractFloat)
        @eval function Base.$op(a::ExactNum, b::$T)
            bv, bm = scalar(a.run, b)
            return _enop($op, a.v, a.meta, bv, bm, a.run)
        end
        @eval function Base.$op(a::$T, b::ExactNum)
            av, am = scalar(b.run, a)
            return _enop($op, av, am, b.v, b.meta, b.run)
        end
    end
end
Base.:-(a::ExactNum) = ExactNum(-a.v, a.meta, a.run)
Base.:+(a::ExactNum) = a
Base.abs(a::ExactNum) = ExactNum(abs(a.v), a.meta, a.run)
Base.float(a::ExactNum) = Float64(a.v)
Base.Float64(a::ExactNum) = Float64(a.v)
Base.AbstractFloat(a::ExactNum) = Float64(a.v)
Base.convert(::Type{Float64}, a::ExactNum) = Float64(a.v)
Base.zero(a::ExactNum) = ExactNum(Q(0), a.run)
Base.one(a::ExactNum) = ExactNum(Q(1), a.run)
Base.isless(a::ExactNum, b::ExactNum) = a.v < b.v
Base.isless(a::ExactNum, b::Real) = a.v < b
Base.isless(a::Real, b::ExactNum) = a < b.v
Base.:<(a::ExactNum, b::ExactNum) = a.v < b.v
Base.:<(a::ExactNum, b::Real) = a.v < b
Base.:<(a::Real, b::ExactNum) = a < b.v
Base.:<=(a::ExactNum, b::ExactNum) = a.v <= b.v
Base.:<=(a::ExactNum, b::Real) = a.v <= b
Base.:<=(a::Real, b::ExactNum) = a <= b.v
Base.:(==)(a::ExactNum, b::ExactNum) = a.v == b.v
Base.:(==)(a::ExactNum, b::Real) = a.v == b
Base.:(==)(a::Real, b::ExactNum) = a == b.v
Base.hash(a::ExactNum, h::UInt) = hash(a.v, h)
Base.show(io::IO, a::ExactNum) = print(io, "ExactNum(", a.v, ")")

# s14 R4-(ii) (1) extension: standard number-interface methods only, each exact or raising, none through a Float64.
# Motivating calls: benchmark/stepmap/r4_exactnum_diagnosis.md. A 1-argument constructor has no value to take the
# run from, so it takes the run of the probed call in progress (CURRENT_RUN, set by probe_once) and raises outside one.
const CURRENT_RUN = Ref{Union{Run,Nothing}}(nothing)
function current_run()
    r = CURRENT_RUN[]
    r === nothing && throw(ArgumentError("an ExactNum built from a number outside a probed call (no run)"))
    return r
end
# sign -> oftype(one(x), -1) -> convert(ExactNum, -1) -> ExactNum(::Int64) (init, methods_SSP.jl:128, methods_PERK2.jl:227)
ExactNum(x::Integer) = ExactNum(Q(x), exact_meta(x), current_run())
# construction from a rational (the line's 'construction from integers and rationals'; exact)
ExactNum(x::Rational) = ExactNum(Q(x), exact_meta(x), current_run())
# promotion with integers and rationals (the line; isapprox's promote(x, y), floatfuncs.jl:225); floats get no rule,
# so promote(ExactNum, Float64) still raises
Base.promote_rule(::Type{ExactNum}, ::Type{<:Integer}) = ExactNum
Base.promote_rule(::Type{ExactNum}, ::Type{<:Rational}) = ExactNum
# isapprox -> isfinite(::Real) (floatfuncs.jl:226, from limit_dt!, time_integration.jl:48-49); a rational is finite
Base.isfinite(a::ExactNum) = true
# isfinite(::Real) -> decompose(x) (float.jl:712): (num, 0, den) of the exact value, as Base's decompose(::Rational)
Base.decompose(a::ExactNum) = (numerator(a.v), 0, denominator(a.v))
# sign (number.jl:206 through oftype, above): the exact sign as an ExactNum of the same run, no conversion
Base.sign(a::ExactNum) = ExactNum(Q(sign(a.v)), exact_meta(sign(a.v)), a.run)
# zero(T) / one(T) (the line); the instance methods are above
Base.zero(::Type{ExactNum}) = ExactNum(0)
Base.one(::Type{ExactNum}) = ExactNum(1)
# iszero (the line): exact, on the rational value
Base.iszero(a::ExactNum) = iszero(a.v)
# isapprox (limit_dt!, time_integration.jl:49): EXACT EQUALITY, whatever atol, rtol, nans or norm say. A tolerance
# exists to absorb floating-point rounding, and t and h here are exact, so none is honoured; it never returns true
# for unequal values. A Float64 operand goes through scalar(), so the run records it (used_float) as for any op.
Base.isapprox(a::ExactNum, b::ExactNum; kwargs...) = a.v == b.v
function Base.isapprox(a::ExactNum, b::Real; kwargs...)
    s = scalar(a.run, b)
    s === nothing && throw(ArgumentError("isapprox of an ExactNum and a $(typeof(b))"))
    return a.v == s[1]
end
Base.isapprox(a::Real, b::ExactNum; kwargs...) = isapprox(b, a)
# muladd -> promote fails (methods_2N.jl:147 t + dt * c[stage] with a Float64 c; paired_explicit_runge_kutta.jl:98
# with form operands; both under @muladd): computed as a * b + c through the ops above (exact; a Float64 operand is
# recorded by scalar() as in any product or sum), never fused through a float
Base.muladd(a::ExactNum, b::Number, c::Number) = a * b + c
Base.muladd(a::Number, b::ExactNum, c::Number) = a * b + c
Base.muladd(a::ExactNum, b::ExactNum, c::Number) = a * b + c
Base.muladd(a::ExactNum, b::ExactNum, c::ExactNum) = a * b + c

# ---------------------------------------------------------------- LinearForm and Opaque

const Basis = Tuple

struct LinearForm <: Number
    coef::Dict{Basis,Q}
    meta::Dict{Basis,Meta}
    run::Union{Run,Nothing}         # nothing: the zero form (zero(T), zero(u)), which joins any run
end
function mkform(coef::Dict, run, meta::Dict)
    c = Dict{Basis,Q}(b => v for (b, v) in coef if !iszero(v))
    m = Dict{Basis,Meta}(b => get(meta, b, exact_meta(v)) for (b, v) in c)
    return LinearForm(c, m, run)
end
zeroform() = LinearForm(Dict{Basis,Q}(), Dict{Basis,Meta}(), nothing)

struct Opaque <: Number
    run::Run
    origin::Dict{String,Any}
    ydiff::Bool
end

isy(b) = b[1] == "y"
ycoef(a::LinearForm) = sum((v for (b, v) in a.coef if isy(b)); init=Q(0))

function joinrun(a, b)
    ra, rb = a.run, b.run
    ra === nothing && return rb
    rb === nothing && return ra
    ra === rb || stop!(ra, "combine values of two probed calls", OTHER,
                       detail="state leak: a value kept from an earlier call of the map")
    return ra
end

function opaque_of(run, op, cls, sources)
    ydiff = true
    origin = nothing
    for s in sources
        if s isa LinearForm
            ydiff = ydiff && iszero(ycoef(s)) && !any(isy, keys(s.coef))
            s.run === nothing || s.run === run || stop!(run, "combine values of two probed calls", OTHER,
                                                        detail="state leak")
        elseif s isa Opaque
            s.run === run || stop!(run, "combine values of two probed calls", OTHER, detail="state leak")
            ydiff = ydiff && s.ydiff
            origin = origin === nothing ? s.origin : origin
        end
    end
    if origin === nothing
        origin = Dict{String,Any}("op" => op, "class" => cls === nothing ? OTHER : cls, "site" => raise_site(run))
    end
    return Opaque(run, origin, ydiff)
end
runof(xs...) = something((x.run for x in xs if (x isa LinearForm || x isa Opaque) && x.run !== nothing)..., nothing)

function lin(a::LinearForm, b::LinearForm, sign)
    run = joinrun(a, b)
    c, m = copy(a.coef), copy(a.meta)
    for (k, v) in b.coef
        if haskey(c, k)
            c[k] = c[k] + sign * v
            m[k] = meta_add(m[k], b.meta[k], c[k])
        else
            c[k], m[k] = sign * v, b.meta[k]
        end
    end
    return mkform(c, run, m)
end
function scale(a::LinearForm, s::Q, sm::Meta, div::Bool)
    c, m = Dict{Basis,Q}(), Dict{Basis,Meta}()
    for (k, v) in a.coef
        c[k] = div ? v / s : v * s
        m[k] = div ? meta_div(a.meta[k], sm, s, c[k]) : meta_mul(a.meta[k], sm, c[k])
    end
    return mkform(c, a.run, m)
end
function addconst(a::LinearForm, x::Real)
    run = a.run
    if run === nothing
        return x            # the zero form plus a number is that number
    end
    s = scalar(run, x)
    s === nothing && stop!(run, "add a $(typeof(x))", OTHER)
    iszero(s[1]) && return a
    return opaque_of(run, "add a nonzero constant", OTHER, [a])
end

Base.:+(a::LinearForm, b::LinearForm) = lin(a, b, 1)
Base.:-(a::LinearForm, b::LinearForm) = lin(a, b, -1)
Base.:-(a::LinearForm) = mkform(Dict(k => -v for (k, v) in a.coef), a.run, a.meta)
Base.:+(a::LinearForm) = a
for T in (:Bool, :Real)
    @eval Base.:+(a::LinearForm, x::$T) = addconst(a, x)
    @eval Base.:+(x::$T, a::LinearForm) = addconst(a, x)
    @eval Base.:-(a::LinearForm, x::$T) = addconst(a, -x)
    @eval Base.:-(x::$T, a::LinearForm) = addconst(-a, x)
    @eval function Base.:*(a::LinearForm, x::$T)
        a.run === nothing && return a
        s = scalar(a.run, x)
        s === nothing && stop!(a.run, "multiply by a $(typeof(x))", OTHER)
        return scale(a, s[1], s[2], false)
    end
    @eval Base.:*(x::$T, a::LinearForm) = a * x
    @eval function Base.:/(a::LinearForm, x::$T)
        a.run === nothing && return a
        s = scalar(a.run, x)
        s === nothing && stop!(a.run, "divide by a $(typeof(x))", OTHER)
        iszero(s[1]) && stop!(a.run, "divide by zero", OTHER)
        return scale(a, s[1], s[2], true)
    end
    @eval Base.:/(x::$T, a::LinearForm) = opaque_of(runof(a), "divide by a form", NONLINEAR, [a])
end
Base.:-(a::LinearForm, x::ExactNum) = addconst(a, -x)
Base.:*(a::LinearForm, b::LinearForm) = (joinrun(a, b); opaque_of(runof(a, b), "multiply", NONLINEAR, [a, b]))
Base.:/(a::LinearForm, b::LinearForm) = (joinrun(a, b); opaque_of(runof(a, b), "divide", NONLINEAR, [a, b]))
# s14 R4-(ii-b) (1): muladd on forms, only the two operand combinations Trixi's @muladd reaches, each the unfused
# a * b + c through the exact form operations above (same coefficients, same metadata; a Float64 scalar is recorded
# by scalar() as in the product). An ExactNum scalar is left out of FormScalar: the R4-(ii) ExactNum muladd above
# already computes a * b + c for it, and a second method would be ambiguous with that one.
const FormScalar = Union{Bool,Integer,Rational,AbstractFloat}
# scalar x form + form: methods_SSP.jl:212 (a * u_tmp[i] + b * u[i]) and methods_PERK2.jl:270 (alg.b1 * k1[i] + ...)
Base.muladd(a::FormScalar, b::LinearForm, c::LinearForm) = a * b + c
# form x scalar + form: methods_2N.jl:154 (du[i] - u_tmp[i] * a_stage)
Base.muladd(a::LinearForm, b::FormScalar, c::LinearForm) = a * b + c

const PF = Union{LinearForm,Opaque}
# Opaque arithmetic: anything with an Opaque is an Opaque that keeps the first origin
for op in (:+, :-, :*, :/, :^)
    @eval Base.$op(a::Opaque, b::Opaque) = opaque_of(a.run, "arith", nothing, [a, b])
    @eval Base.$op(a::Opaque, b::LinearForm) = opaque_of(a.run, "arith", nothing, [a, b])
    @eval Base.$op(a::LinearForm, b::Opaque) = opaque_of(b.run, $(op == :+ || op == :- ? "add" : "arith"),
                                                      $(op == :* || op == :/ ? NONLINEAR : nothing), [a, b])
    for T in (:Bool, :Real)
        @eval Base.$op(a::Opaque, b::$T) = opaque_of(a.run, "arith", nothing, [a])
        @eval Base.$op(a::$T, b::Opaque) = opaque_of(b.run, "arith", nothing, [b])
    end
end
Base.:-(a::Opaque) = a
Base.:+(a::Opaque) = a

# nonlinear ops on forms
for (f, name) in ((:abs, "abs"), (:abs2, "abs2"), (:sqrt, "sqrt"), (:exp, "exp"), (:log, "log"), (:sin, "sin"),
                  (:cos, "cos"), (:tanh, "tanh"), (:sign, "sign"), (:cbrt, "cbrt"))
    @eval Base.$f(a::LinearForm) = opaque_of(a.run, $name, NONLINEAR, [a])
    @eval Base.$f(a::Opaque) = opaque_of(a.run, $name, NONLINEAR, [a])
end
for T in (:Integer, :Real)
    @eval Base.:^(a::LinearForm, p::$T) = opaque_of(a.run, "power", NONLINEAR, [a])
end
Base.:^(a::LinearForm, b::LinearForm) = opaque_of(runof(a, b), "power", NONLINEAR, [a, b])
Base.literal_pow(::typeof(^), a::LinearForm, ::Val{p}) where {p} = opaque_of(a.run, "power", NONLINEAR, [a])
Base.literal_pow(::typeof(^), a::Opaque, ::Val{p}) where {p} = a
for f in (:max, :min)
    @eval Base.$f(a::PF, b::PF) = opaque_of(runof(a, b), $(string(f)), NONLINEAR, [a, b])
    @eval Base.$f(a::PF, b::Real) = opaque_of(runof(a), $(string(f)), NONLINEAR, [a])
    @eval Base.$f(a::Real, b::PF) = opaque_of(runof(b), $(string(f)), NONLINEAR, [b])
end
LinearAlgebra.norm(a::PF, p::Real=2) = opaque_of(runof(a), "norm", NONLINEAR, [a])
function LinearAlgebra.norm(v::AbstractArray{<:Number}, p::Real=2)
    srcs = [x for x in v if x isa PF]
    isempty(srcs) && return invoke(LinearAlgebra.norm, Tuple{Any,Real}, v, p)
    return opaque_of(runof(srcs...), "norm", NONLINEAR, srcs)
end

# branches
function branch_on_opaque(op, o::Opaque)
    run = o.run
    run.mode == :strict && stop!(run, op, BRANCH_ON_OPAQUE; origin=o.origin, ydiff=o.ydiff)
    push!(run.opaque_branches, length(run.calls))
    return run.answer
end
function branch_pf(op, xs...)
    for x in xs
        x isa LinearForm && x.run !== nothing && stop!(x.run, op, BRANCH)
    end
    ops = [x for x in xs if x isa Opaque]
    isempty(ops) && return nothing           # only zero forms
    return branch_on_opaque(op, opaque_of(ops[1].run, op, nothing, ops))
end
for (f, name) in ((:<, "compare <"), (:<=, "compare <="), (:>, "compare >"), (:>=, "compare >="),
                  (:(==), "compare =="), (:!=, "compare !="), (:isless, "isless"))
    @eval Base.$f(a::PF, b::PF) = something(branch_pf($name, a, b), false)
    @eval Base.$f(a::PF, b::Real) = something(branch_pf($name, a), false)
    @eval Base.$f(a::Real, b::PF) = something(branch_pf($name, b), false)
end
for (f, name) in ((:iszero, "iszero"), (:isone, "isone"), (:isnan, "isnan"), (:isinf, "isinf"),
                  (:isfinite, "isfinite"), (:signbit, "signbit"))
    @eval Base.$f(a::PF) = (a isa LinearForm && a.run === nothing && $(f == :iszero || f == :isfinite)) ? true :
                           something(branch_pf($name, a), false)
end

# conversions to numbers
for (f, name) in ((:float, "float()"), (:Float64, "Float64()"), (:AbstractFloat, "AbstractFloat()"),
                  (:Int, "Int()"), (:round, "round()"), (:floor, "floor()"), (:ceil, "ceil()"), (:trunc, "trunc()"))
    @eval function Base.$f(a::LinearForm)
        a.run === nothing && return $(f in (:Int, :round, :floor, :ceil, :trunc) ? 0 : 0.0)
        stop!(a.run, $name, OTHER; detail="converted to a number")
    end
    @eval Base.$f(a::Opaque) = stop!(a.run, $name, OTHER; origin=a.origin, ydiff=a.ydiff,
                                     detail="converted to a number")
end
Base.convert(::Type{T}, a::LinearForm) where {T<:Real} = Base.float(a)
Base.convert(::Type{T}, a::Opaque) where {T<:Real} = Base.float(a)
function Base.convert(::Type{LinearForm}, x::Real)
    iszero(x) && return zeroform()
    throw(ArgumentError("a nonzero number $(x) stored where a form is expected"))
end
Base.convert(::Type{LinearForm}, x::LinearForm) = x

Base.zero(::LinearForm) = zeroform()
Base.zero(::Type{LinearForm}) = zeroform()
Base.copy(a::LinearForm) = a
Base.hash(a::LinearForm, h::UInt) = hash(objectid(a), h)
Base.hash(a::Opaque, h::UInt) = hash(objectid(a), h)
Base.isequal(a::PF, b::PF) = a === b
Base.show(io::IO, a::LinearForm) = print(io, "LinearForm(", join(["$(v)*$(k)" for (k, v) in a.coef], " + "), ")")
Base.show(io::IO, a::Opaque) = print(io, "Opaque(", a.origin["op"], ")")
Base.Broadcast.broadcastable(a::PF) = Ref(a)

# ---------------------------------------------------------------- the tagging f, one probed call

function fresh(run, head::String, shape)
    shape === nothing && return mkform(Dict{Basis,Q}((head,) => Q(1)), run, Dict{Basis,Meta}())
    return [mkform(Dict{Basis,Q}((head, i - 1) => Q(1)), run, Dict{Basis,Meta}()) for i in 1:shape[1]]
end
fresh(run, head::Tuple, shape) = shape === nothing ?
    mkform(Dict{Basis,Q}(head => Q(1)), run, Dict{Basis,Meta}()) :
    [mkform(Dict{Basis,Q}((head..., i - 1) => Q(1)), run, Dict{Basis,Meta}()) for i in 1:shape[1]]

function check_value(run, v, where)
    elems = v isa AbstractArray ? vec(collect(v)) : [v]
    shape = v isa AbstractArray ? collect(size(v)) : Int[]
    length(shape) <= 1 || stop!(run, "$(where) has $(length(shape)) dimensions (only scalars and vectors)", OTHER)
    out = LinearForm[]
    for e in elems
        if e isa LinearForm
            e.run === nothing || e.run === run || stop!(run, "$(where) holds a value of another probed call", OTHER,
                                                        detail="state leak")
            push!(out, e)
        elseif e isa Opaque
            run.mode != :strict && return OPAQUE
            stop!(run, "$(where) is a nonlinear value", e.origin["class"]; origin=e.origin, ydiff=e.ydiff)
        else
            s = e isa Real ? scalar(run, e) : nothing
            (s === nothing || !iszero(s[1])) && stop!(run, "$(where) is a number or other non-form $(typeof(e))", OTHER;
                                                      detail="not a form in y and the k_j")
            push!(out, zeroform())
        end
    end
    return (shape, out)
end

struct Tagger
    run::Run
    shape::Any
end
function (tg::Tagger)(t, y)
    run = tg.run
    run.budget !== nothing && length(run.calls) >= run.budget && throw(BudgetHit())
    state = check_value(run, y, "the state argument of f")
    t isa LinearForm && stop!(run, "the time argument of f depends on the state", OTHER)
    if t isa Opaque
        run.mode == :strict && stop!(run, "the time argument of f is computed from the state", ADAPTIVE;
                                     origin=t.origin, ydiff=t.ydiff)
        push!(run.calls, (state, OPAQUE, nothing))
    else
        s = scalar(run, t)
        s === nothing && stop!(run, "the time argument of f is a $(typeof(t))", OTHER)
        push!(run.calls, (state, s[1], s[2]))
    end
    return fresh(run, ("k", length(run.calls)), tg.shape)
end

function errtext(e)
    s = sprint(showerror, e)
    s = first(split(s, '\n'))
    return "$(nameof(typeof(e))): " * (length(s) > 300 ? s[1:prevind(s, 301)] : s)
end

function probe_once(step, t, h, shape; mode=:strict, answer=false, glue=String[], budget=nothing)
    run = Run(mode, answer, budget, glue, Any[], Any[], false, Int[])
    if !(t isa AbstractFloat)
        t, h = ExactNum(t, run), ExactNum(h, run)
    end
    res = Dict{String,Any}("run" => run, "raise" => nothing, "error" => nothing, "budget" => false, "out" => nothing)
    prev = CURRENT_RUN[]
    CURRENT_RUN[] = run         # s14 R4-(ii): the run a 1-argument ExactNum constructor attaches to
    try
        y = fresh(run, "y", shape)
        f = Tagger(run, shape)
        out = step(t, y, h, f)
        res["out"] = check_value(run, out, "the map's output")
    catch e
        if e isa ProbeRaise
            res["raise"] = e
        elseif e isa BudgetHit
            res["budget"] = true
        else
            res["error"] = errtext(e)
        end
    finally
        CURRENT_RUN[] = prev
    end
    if res["raise"] === nothing && !isempty(run.raises)
        res["raise"] = run.raises[1]
    end
    return res
end

# ---------------------------------------------------------------- the trace (same JSON as probe.enc_run)

qstr(v::Q) = denominator(v) == 1 ? string(numerator(v)) : string(numerator(v), "/", denominator(v))
enc_meta(m::Meta) = Any[m.n, qstr(m.S), m.fp]
enc_basis(b) = Any[b...]
function enc_value(v)
    v isa String && return v
    shape, elems = v
    return Dict{String,Any}("shape" => shape,
        "elems" => [Any[Any[enc_basis(b), qstr(c), enc_meta(e.meta[b])] for (b, c) in sort(collect(e.coef), by=x -> string(x[1]))]
                    for e in elems])
end
function enc_raise(e::ProbeRaise)
    return Dict{String,Any}("op" => e.op, "class" => e.cls, "site" => e.site, "origin" => e.origin,
                            "ydiff" => e.ydiff, "detail" => e.detail)
end
function enc_run(r)
    run = r["run"]
    d = Dict{String,Any}("used_float" => run.used_float, "budget" => r["budget"],
        "calls" => [Dict{String,Any}("state" => enc_value(s), "time" => tv isa String ? tv : qstr(tv),
                                     "time_meta" => m === nothing ? nothing : enc_meta(m)) for (s, tv, m) in run.calls],
        "opaque_branches" => copy(run.opaque_branches))
    if r["raise"] !== nothing
        d["status"] = "raise"
        d["raise"] = enc_raise(r["raise"])
    elseif r["error"] !== nothing
        d["status"] = "error"
        d["error"] = r["error"]
    elseif r["budget"]
        d["status"] = "budget"
    else
        d["status"] = "ok"
        d["out"] = enc_value(r["out"])
    end
    return d
end

tf(x, as_float) = as_float ? Float64(x) : x

"""The trace of a map (physverify.stepmap.recognise.collect, same format)."""
function collect_trace(step; shape=nothing, glue=String[], as_float=false)
    tr = Dict{String,Any}("language" => "julia", "pairs" => Any[])
    for (t, h) in PAIRS
        r = probe_once(step, tf(t, as_float), tf(h, as_float), shape; glue=glue)
        d = enc_run(r)
        d["t"], d["h"] = qstr(t), qstr(h)
        push!(tr["pairs"], d)
        if d["status"] != "ok"
            if d["status"] == "raise" && d["raise"]["class"] == BRANCH_ON_OPAQUE
                tr["continuation"] = Any[]
                for ans in (true, false)
                    c = probe_once(step, tf(t, as_float), tf(h, as_float), shape; mode=:continue, answer=ans,
                                   glue=glue, budget=BUDGET)
                    cd = enc_run(c)
                    cd["answer"] = ans
                    push!(tr["continuation"], cd)
                end
            end
            break
        end
    end
    return tr
end

# ---------------------------------------------------------------- a small JSON writer (no package needed)

function jstr(io, s::AbstractString)
    print(io, '"')
    for c in s
        if c == '"'
            print(io, "\\\"")
        elseif c == '\\'
            print(io, "\\\\")
        elseif c == '\n'
            print(io, "\\n")
        elseif c < ' '
            print(io, "\\u", string(UInt16(c), base=16, pad=4))
        else
            print(io, c)
        end
    end
    print(io, '"')
end
function jwrite(io, x)
    if x === nothing
        print(io, "null")
    elseif x isa Bool
        print(io, x ? "true" : "false")
    elseif x isa Integer
        print(io, x)
    elseif x isa AbstractFloat
        isfinite(x) ? print(io, repr(Float64(x))) : print(io, "null")
    elseif x isa AbstractString
        jstr(io, x)
    elseif x isa AbstractDict
        print(io, '{')
        for (i, k) in enumerate(sort(collect(keys(x))))
            i > 1 && print(io, ", ")
            jstr(io, string(k))
            print(io, ": ")
            jwrite(io, x[k])
        end
        print(io, '}')
    elseif x isa Union{AbstractVector,Tuple}
        print(io, '[')
        for (i, v) in enumerate(x)
            i > 1 && print(io, ", ")
            jwrite(io, v)
        end
        print(io, ']')
    else
        jstr(io, string(x))
    end
end
trace_json(x) = sprint(jwrite, x)

end # module
