# G1 spike part 2: spectrum and coefficient bytes of the docs tutorial members, plus an exact trace of how c and
# a_matrix are formed. Run under different thread settings in fresh processes and compare the outputs bytewise.
# Usage: julia --project=PROJ spectrum.jl OUTDIR [blasN]
#   blasN: call BLAS.set_num_threads(N) before anything else (the BLAS-thread variation).
const OUT = ARGS[1]
mkpath(OUT)
using LinearAlgebra, SHA, Printf
if length(ARGS) >= 2 && startswith(ARGS[2], "blas")
    BLAS.set_num_threads(parse(Int, ARGS[2][5:end]))
end
using Convex, ECOS, NLsolve
using Trixi

# ---- docs/src/time_integration.md lines 99-118 and 144 (same as construct.jl)
mesh = StructuredMesh(100, 0.0, 1.0, periodicity = true)
equations = LinearScalarAdvectionEquation1D(1.0)
solver = DGSEM(polydeg = 3, surface_flux = flux_lax_friedrichs)
semi = SemidiscretizationHyperbolic(mesh, equations, initial_condition_convergence_test,
                                    solver; boundary_conditions = boundary_condition_periodic)
tspan = (0.0, 1.0)

bits(x::Float64) = string(reinterpret(UInt64, x); base = 16, pad = 16)
h(v) = bytes2hex(sha256(reinterpret(UInt8, vec(collect(v)))))

open(joinpath(OUT, "env.txt"), "w") do io
    println(io, "Threads.nthreads() = ", Threads.nthreads(), "  (threadpools: ", Threads.nthreads(:default), " default, ",
            Threads.nthreads(:interactive), " interactive)")
    println(io, "BLAS.get_num_threads() = ", BLAS.get_num_threads())
    println(io, "BLAS config: ", BLAS.get_config())
    println(io, "Sys.CPU_THREADS = ", Sys.CPU_THREADS, ", CPU = ", Sys.cpu_info()[1].model)
end

# ---- the spectrum as the constructors compute it (methods_PERK2.jl:170, methods_PERK3.jl:167)
t0 = time()
J = Trixi.jacobian_ad_forward(semi)
tJ = time() - t0
t0 = time()
ev = eigvals(J)
tE = time() - t0
filt = ComplexF64[x for x in ev if real(x) < 0 && imag(x) > 0 && abs(x) >= 1e-12]  # polynomial_optimizer.jl:4-11
open(joinpath(OUT, "spectrum.txt"), "w") do io
    println(io, "J: ", size(J), " ", eltype(J), " sha256 ", h(J))
    println(io, "eigvals: ", length(ev), " sha256 ", h(ev))
    println(io, "filtered (real<0, imag>0, abs>=1e-12): ", length(filt), " sha256 ", h(filt))
    println(io, "max |real| over eigenvalues with |real| < 1e-10: ",
            maximum([abs(real(x)) for x in ev if abs(real(x)) < 1e-10]; init = 0.0))
    println(io, "count real(x) >= 0: ", count(x -> real(x) >= 0, ev), "; count imag(x) == 0: ", count(x -> imag(x) == 0, ev))
    for (k, x) in enumerate(ev)
        println(io, k, " ", bits(real(x)), " ", bits(imag(x)), " ", repr(x))
    end
end
# raw bytes for cross-run max-abs-difference comparisons
write(joinpath(OUT, "eigvals.bin"), reinterpret(UInt8, ev))
write(joinpath(OUT, "jacobian.bin"), reinterpret(UInt8, vec(J)))

# ---- the members, from semi (the docs calls) and from our ev (to tie the coefficients to the spectrum)
t0 = time(); alg2 = Trixi.PairedExplicitRK2(6, tspan, semi); t2 = time() - t0
t0 = time(); alg3 = Trixi.PairedExplicitRK3(8, tspan, semi); t3 = time() - t0
alg2e = Trixi.PairedExplicitRK2(6, tspan, ev)
alg3e = Trixi.PairedExplicitRK3(8, tspan, ev)
same(a, b) = all(isequal(getfield(a, f), getfield(b, f)) for f in fieldnames(typeof(a)))
coefvec(a) = vcat(vec(a.a_matrix), a.c, [x for x in (getfield(a, f) for f in fieldnames(typeof(a))) if x isa Float64])
open(joinpath(OUT, "members.txt"), "w") do io
    for (name, a, ae) in (("PERK2(6)", alg2, alg2e), ("PERK3(8)", alg3, alg3e))
        println(io, "## ", name, " from semi equals from this process's eigvals: ", same(a, ae))
        for f in fieldnames(typeof(a))
            v = getfield(a, f)
            if v isa AbstractArray
                for I in CartesianIndices(v)
                    println(io, "  ", f, Tuple(I), " ", bits(v[I]), " ", repr(v[I]))
                end
            else
                println(io, "  ", f, " ", v isa Float64 ? bits(v) * " " : "", repr(v))
            end
        end
    end
end
write(joinpath(OUT, "coef2.bin"), reinterpret(UInt8, coefvec(alg2)))
write(joinpath(OUT, "coef3.bin"), reinterpret(UInt8, coefvec(alg3)))

# ---- (a) exact trace: c, the subtraction c[i] - a_{i,i-1}, and the order-3 conditions with every choice of c
const Q = Rational{BigInt}
q(x::Float64) = Q(x)
fmt(r) = iszero(r) ? "0" : @sprintf("%.3e (2^%.1f)", Float64(r), Float64(log2(abs(big(r)))))
function trace(io, name, a, intended_c)
    S = a.num_stages
    println(io, "## ", name)
    for i in 2:S
        println(io, @sprintf("  c[%d] = %s; intended %s; stored - intended = %s", i, repr(a.c[i]), string(intended_c[i]),
                             fmt(q(a.c[i]) - intended_c[i])))
    end
    for i in 3:S
        ci, ak = a.c[i], a.a_matrix[2, i - 2]
        exact = q(ci) - q(ak)
        stored = q(a.a_matrix[1, i - 2])
        sterbenz = ci / 2 <= ak <= 2 * ci
        println(io, @sprintf("  row %d: a_{i,i-1} = %s; fl(c[i] - a_{i,i-1}) - (c[i] - a_{i,i-1}) = %s; Sterbenz (c/2 <= a <= 2c): %s; ulp(a_{i,i-1}) = 2^%d, ulp(result) = 2^%d",
                             i, repr(ak), fmt(stored - exact), sterbenz, exponent(ak) - 52, exponent(a.a_matrix[1, i - 2]) - 52))
    end
end
function tab(a, which)
    S = a.num_stages
    A = zeros(Q, S, S)
    A[2, 1] = q(a.c[2])
    for i in 3:S
        A[i, 1] += q(a.a_matrix[1, i - 2]); A[i, i - 1] += q(a.a_matrix[2, i - 2])
    end
    b = zeros(Q, S)
    if which == 2
        b[1] += q(a.b1); b[S] += q(a.bS)
    else
        b[1] += Q(1, 6); b[S - 1] += Q(1, 6); b[S] += Q(4, 6)
    end
    return A, b, [q(x) for x in a.c]
end
function conds(io, name, a, which)
    A, b, c = tab(a, which)
    r = A * ones(Q, length(b))
    println(io, "## ", name, ": order conditions up to order 3 for y' = f(t, y) with time nodes c != row sums r = A 1")
    println(io, "  (autonomous trees use only r; the others use the time nodes c)")
    for (lab, val) in (("b.1 - 1", sum(b) - 1),
                       ("b.r - 1/2 [autonomous]", b' * r - Q(1, 2)),
                       ("b.c - 1/2", b' * c - Q(1, 2)),
                       ("b.r^2 - 1/3 [autonomous]", b' * (r .^ 2) - Q(1, 3)),
                       ("b.(c r) - 1/3", b' * (c .* r) - Q(1, 3)),
                       ("b.c^2 - 1/3", b' * (c .^ 2) - Q(1, 3)),
                       ("b.(A r) - 1/6 [autonomous]", b' * (A * r) - Q(1, 6)),
                       ("b.(A c) - 1/6", b' * (A * c) - Q(1, 6)))
        println(io, "  ", rpad(lab, 30), fmt(val))
    end
end
open(joinpath(OUT, "trace.txt"), "w") do io
    trace(io, "PERK2(6): c[k] = cS (k-1)/(S-1), methods_PERK2.jl:8-15", alg2, [Q(1, 2) * (k - 1) // 5 for k in 1:6])
    trace(io, "PERK3(8): c[i] = cS2 (i-1)/(S-3), c[S-1] = 1, c[S] = 1/2, methods_PERK3.jl:9-23", alg3,
          vcat([Q(i - 1, 5) for i in 1:6], [Q(1), Q(1, 2)]))
    conds(io, "PERK2(6)", alg2, 2)
    conds(io, "PERK3(8)", alg3, 3)
    A, _, c = tab(alg3, 3)
    println(io, "## PERK3(8): TrixiNLsolveExt equation 6 (ext/TrixiNLsolveExt.jl:68-69), 1 - 4 a_{8,7} - a_{7,6}: ",
            fmt(1 - 4 * A[8, 7] - A[7, 6]))
end

open(joinpath(OUT, "timings.txt"), "w") do io
    println(io, @sprintf("jacobian_ad_forward %.2f s, eigvals %.2f s, PERK2 first %.2f s, PERK3 first %.2f s", tJ, tE, t2, t3))
end
println("done")
