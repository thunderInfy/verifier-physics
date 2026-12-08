# w0933 G1 spike, steps 2-4: build the docs tutorial `semi` (docs/src/time_integration.md 92-118, 144),
# construct PairedExplicitRK2(6, tspan, semi) and PairedExplicitRK3(8, tspan, semi) (lines 163-165, 191-192),
# dump the coefficients bit-exactly, check the order conditions in exact rational arithmetic, and try Trixi's own
# init/step! with non-Float64 state elements on a tiny linear ODE.
# Usage: julia --project=PROJ construct.jl OUTDIR
const OUT = ARGS[1]
mkpath(OUT)
tick() = time()
T = Dict{String,Float64}()
t0 = tick()
using Convex, ECOS, NLsolve
using Trixi
T["using"] = tick() - t0

# ---- docs lines 92-118 and 144, verbatim apart from the callbacks (lines 120-135 are not needed to construct)
cells_per_dimension = 100
coordinates_min = 0.0
coordinates_max = 1.0
mesh = StructuredMesh(cells_per_dimension,
                      coordinates_min, coordinates_max,
                      periodicity = true)
advection_velocity = 1.0
equations = LinearScalarAdvectionEquation1D(advection_velocity)
initial_condition = initial_condition_convergence_test
solver = DGSEM(polydeg = 3, surface_flux = flux_lax_friedrichs)
semi = SemidiscretizationHyperbolic(mesh, equations, initial_condition,
                                    solver; boundary_conditions = boundary_condition_periodic)
tspan = (0.0, 1.0)

t0 = tick(); alg2 = Trixi.PairedExplicitRK2(6, tspan, semi); T["PERK2 first"] = tick() - t0
t0 = tick(); alg2b = Trixi.PairedExplicitRK2(6, tspan, semi); T["PERK2 second (same process)"] = tick() - t0
t0 = tick(); alg3 = Trixi.PairedExplicitRK3(8, tspan, semi); T["PERK3 first"] = tick() - t0
t0 = tick(); alg3b = Trixi.PairedExplicitRK3(8, tspan, semi); T["PERK3 second (same process)"] = tick() - t0

bits(x::Float64) = string(reinterpret(UInt64, x); base=16, pad=16)
bits(x::Nothing) = "nothing"
function dump(io, name, alg)
    println(io, "## ", name, " ", typeof(alg))
    for f in fieldnames(typeof(alg))
        v = getfield(alg, f)
        println(io, f, " :: ", typeof(v))
        if v isa AbstractArray
            for I in CartesianIndices(v)
                println(io, "  ", Tuple(I), " ", bits(v[I]), " ", repr(v[I]))
            end
        else
            println(io, "  ", v isa Float64 ? bits(v) * " " : "", repr(v))
        end
    end
end
open(joinpath(OUT, "coefficients.txt"), "w") do io
    dump(io, "PairedExplicitRK2(6, tspan, semi)", alg2)
    dump(io, "PairedExplicitRK3(8, tspan, semi)", alg3)
end
same(a, b) = all(isequal(getfield(a, f), getfield(b, f)) for f in fieldnames(typeof(a)))
println("same-process repeat identical: PERK2 ", same(alg2, alg2b), ", PERK3 ", same(alg3, alg3b))

# ---- step 3: Butcher tableaux, exact
const Q = Rational{BigInt}
q(x::Float64) = Q(x)              # exact: every finite Float64 is a dyadic rational
function tableau(alg, which)
    S = alg.num_stages
    A = zeros(Q, S, S)
    A[2, 1] = q(alg.c[2])                                    # PERK_k2!: u + c[2] dt k1
    for i in 3:S                                             # PERK_ki!: u + dt (a[1,i-2] k1 + a[2,i-2] k_{i-1})
        A[i, 1] += q(alg.a_matrix[1, i - 2])
        A[i, i - 1] += q(alg.a_matrix[2, i - 2])
    end
    b = zeros(Q, S)
    if which == 2                                            # methods_PERK2.jl:270-272: dt (b1 k1 + bS k_S)
        b[1] += q(alg.b1); b[S] += q(alg.bS)
    else                                                     # methods_PERK3.jl: dt (k1 + k_{S-1} + 4.0 k_S) / 6.0
        b[1] += Q(1, 6); b[S - 1] += Q(1, 6); b[S] += Q(4, 6)
    end
    cnode = [q(x) for x in alg.c]                            # the time argument t + c[i] dt
    return A, b, cnode
end
fmt(r::Q) = iszero(r) ? "0 (exact)" : string(Float64(r), "  (log2|r| = ", round(Float64(log2(abs(big(r)))), digits=1), ")")
function conditions(io, name, alg, which, order)
    A, b, cn = tableau(alg, which)
    S = length(b)
    rs = [sum(A[i, :]) for i in 1:S]
    println(io, "## ", name, ": Butcher tableau (exact rationals of the stored Float64 values)")
    for i in 1:S
        println(io, "  c[$i] = ", repr(Float64(cn[i])), "   A[$i,:] nonzeros: ",
                join(["A[$i,$j] = " * repr(Float64(A[i, j])) * (Q(Float64(A[i, j])) == A[i, j] ? "" : " (not a double!)")
                      for j in 1:S if !iszero(A[i, j])], ", "))
    end
    println(io, "  b = ", join([string(x) for x in b], ", "))
    println(io, "  row-sum condition c[i] - sum_j A[i,j]:")
    for i in 1:S
        println(io, "    i=$i: ", fmt(cn[i] - rs[i]))
    end
    for (label, c) in (("c := row sums of A", rs), ("c := stored c", cn))
        println(io, "  order conditions with ", label, ":")
        println(io, "    p1  sum b - 1          = ", fmt(sum(b) - 1))
        println(io, "    p2  b.c - 1/2          = ", fmt(sum(b .* c) - Q(1, 2)))
        if order >= 3
            println(io, "    p3a b.c^2 - 1/3        = ", fmt(sum(b .* c .^ 2) - Q(1, 3)))
            println(io, "    p3b b.(A c) - 1/6      = ", fmt(sum(b .* (A * c)) - Q(1, 6)))
        end
        # informative only: the next order's conditions (not claimed)
        if order == 2
            println(io, "    (not claimed) b.c^2 - 1/3 = ", fmt(sum(b .* c .^ 2) - Q(1, 3)),
                    ";  b.(A c) - 1/6 = ", fmt(sum(b .* (A * c)) - Q(1, 6)))
        end
    end
    # the third-order condition as TrixiNLsolveExt states it: 1 - 4 a_{S,S-1} - a_{S-1,S-2} = 0
    if which == 3
        println(io, "  TrixiNLsolveExt residual 1 - 4 a[S,S-1] - a[S-1,S-2] = ", fmt(1 - 4 * A[S, S - 1] - A[S - 1, S - 2]))
    end
end
open(joinpath(OUT, "order_conditions.txt"), "w") do io
    conditions(io, "PERK2, 6 stages", alg2, 2, 2)
    conditions(io, "PERK3, 8 stages", alg3, 3, 3)
end

# ---- step 4: Trixi's own init/step! with non-Float64 state elements, tiny linear ODE y' = M y
# V: a value that supports +, - between two V and *, / by a real number, and nothing else (the contract's caller
# type, CONTRACT_R6.md lines 7-10). Every real operand is converted EXACTLY to a rational; Float64 operands are counted.
struct V <: Number
    q::Q
end
const NFLOAT = Ref(0)
exact(x::Float64) = (NFLOAT[] += 1; Q(x))
exact(x::BigFloat) = (NFLOAT[] += 1; Q(x))
exact(x::Union{Integer,Rational}) = Q(x)
Base.:+(a::V, b::V) = V(a.q + b.q)
Base.:-(a::V, b::V) = V(a.q - b.q)
Base.:-(a::V) = V(-a.q)
Base.:*(a::V, x::Real) = V(a.q * exact(x))
Base.:*(x::Real, a::V) = V(exact(x) * a.q)
Base.:/(a::V, x::Real) = V(a.q / exact(x))
Base.zero(::Type{V}) = V(Q(0))
Base.zero(::V) = V(Q(0))
# Trixi's files are inside @muladd, which turns a*b + c into muladd(a, b, c); Base's fallback promotes all three
Base.muladd(a::Real, b::V, c::V) = a * b + c
Base.muladd(a::V, b::Real, c::V) = a * b + c
Base.show(io::IO, a::V) = print(io, "V(", a.q, ")")

const M = [Q(-1) Q(2); Q(-3) Q(1, 2)]
fbang_q!(du, u, p, t) = (du .= M * u; nothing)
function fbang_v!(du, u, p, t)
    for i in 1:2
        du[i] = u[1] * M[i, 1] + u[2] * M[i, 2]
    end
    return nothing
end

function exact_step(A, b, y, h)          # one step of the tableau on y' = M y, exact
    S = length(b)
    K = Vector{Vector{Q}}(undef, S)
    for i in 1:S
        Y = y + h * sum((A[i, j] * K[j] for j in 1:(i - 1)); init=zeros(Q, 2))
        K[i] = M * Y
    end
    return y + h * sum(b[i] * K[i] for i in 1:S)
end

function try_step(io, name, alg, which, y0, t0, h, f!)
    NFLOAT[] = 0
    res = try
        prob = Trixi.ODEProblem(f!, copy(y0), (t0, t0 + 10 * h))
        integ = Trixi.init(prob, alg; dt = h, callback = nothing)
        Trixi.step!(integ)
        integ
    catch e
        println(io, "  ", name, ": FAILED: ", first(split(sprint(showerror, e), '\n')))
        bt = catch_backtrace()
        for fr in stacktrace(bt)[1:min(8, end)]
            println(io, "      at ", fr)
        end
        return nothing
    end
    u = res.u
    A, b, _ = tableau(alg, which)
    yq = [y0[i] isa V ? y0[i].q : Q(y0[i]) for i in 1:2]
    ex = exact_step(A, b, yq, Q(h))
    uq = [u[i] isa V ? u[i].q : Q(u[i]) for i in 1:2]
    d = maximum(abs.(uq .- ex))
    println(io, "  ", name, ": OK; eltype(u) = ", eltype(u), ", typeof(t) = ", typeof(res.t), ", t = ", res.t,
            ", dt unchanged = ", res.dt == h, ", Float64/BigFloat operands converted = ", NFLOAT[],
            "; max |u - exact tableau step| = ", iszero(d) ? "0 (exact)" : string(Float64(d)))
    return res
end

open(joinpath(OUT, "number_types.txt"), "w") do io
    for (name, alg, which) in (("PERK2(6)", alg2, 2), ("PERK3(8)", alg3, 3))
        println(io, "## ", name)
        try_step(io, "Float64 state, Float64 t/h", alg, which, [1.0, 0.5], 0.0, 1 / 64, (du, u, p, t) -> (du .= Float64.(M) * u; nothing))
        try_step(io, "BigFloat state, BigFloat t/h", alg, which, BigFloat[1, 1 // 2], big(0.0), big(1) / 64, (du, u, p, t) -> (du .= BigFloat.(M) * u; nothing))
        try_step(io, "Rational{BigInt} state, Rational{BigInt} t/h", alg, which, Q[1, 1 // 2], Q(0), Q(1, 64), fbang_q!)
        try_step(io, "Rational{BigInt} state, Rational{BigInt} t/h, h = 1/10", alg, which, Q[1, 1 // 2], Q(0), Q(1, 10), fbang_q!)
        try_step(io, "V state (+,- and *,/ by reals only), Rational{BigInt} t/h", alg, which, V[V(Q(1)), V(Q(1, 2))], Q(0), Q(1, 64), fbang_v!)
        try_step(io, "V state, Rational{BigInt} t/h, h = 1/10", alg, which, V[V(Q(1)), V(Q(1, 2))], Q(0), Q(1, 10), fbang_v!)
    end
end

open(joinpath(OUT, "timings.txt"), "w") do io
    for k in sort(collect(keys(T)))
        println(io, k, ": ", round(T[k], digits=2), " s")
    end
end
println("done")
