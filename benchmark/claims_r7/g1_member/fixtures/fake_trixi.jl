# Test double of the Trixi.jl PERK step code at the record commit (paired_explicit_runge_kutta.jl:90-122,
# methods_PERK2.jl:139-149 and 193-284), for the member channel tests: a module named Trixi with the same type and
# function names, the same dispatch (PERK_k2! / PERK_ki! with an untyped alg), the same stage loop and final update.
# No packages. Not Trixi.jl: it is only ever defined in a test process, never in the probe's.
module Trixi

abstract type AbstractPairedExplicitRK end
abstract type AbstractPairedExplicitRKSingle <: AbstractPairedExplicitRK end
abstract type AbstractPairedExplicitRKIntegrator end
abstract type AbstractPairedExplicitRKSingleIntegrator <: AbstractPairedExplicitRKIntegrator end

struct PairedExplicitRK2 <: AbstractPairedExplicitRKSingle
    num_stages::Int
    a_matrix::Matrix{Float64}
    c::Vector{Float64}
    b1::Float64
    bS::Float64
    cS::Float64
    dt_opt::Union{Float64, Nothing}
end

"""A member with S stages from its coefficient values in member_hash.jl's order (a_matrix column-major, c, b1, bS, cS,
dt_opt)."""
function PairedExplicitRK2(S::Int, v::Vector{Float64})
    length(v) == 2 * (S - 2) + S + 4 || error("PairedExplicitRK2($S, v): $(length(v)) values")
    return PairedExplicitRK2(S, reshape(v[1:2 * (S - 2)], 2, S - 2), v[2 * (S - 2) .+ (1:S)], v[end - 3], v[end - 2],
                             v[end - 1], v[end])
end

"""A member with S stages whose coefficients depend on S and on a seed x (no optimiser: a test double)."""
function PairedExplicitRK2(S::Int, x::Float64 = 0.5)
    c = [i == 1 ? 0.0 : x * (i - 1) / (S - 1) for i in 1:S]
    a = zeros(2, S - 2)
    for i in 3:S
        a[2, i - 2] = c[i] / 3
        a[1, i - 2] = c[i] - a[2, i - 2]
    end
    return PairedExplicitRK2(S, a, c, 1 - 1 / (2x), 1 / (2x), x, 0.01 * S)
end

mutable struct PairedExplicitRK2Integrator{uType, TType, DTType} <: AbstractPairedExplicitRKSingleIntegrator
    u::uType
    du::uType
    u_tmp::uType
    k1::uType
    t::TType
    dt::DTType
    const f::Function
    const alg::PairedExplicitRK2
end

# work arrays from u0 itself (copy), as the contract asks; the probe's state elements have no zero()
init(u0, alg::PairedExplicitRK2, f; t, dt) = PairedExplicitRK2Integrator(copy(u0), copy(u0), copy(u0), copy(u0), t, dt,
                                                                          f, alg)

@inline function PERK_k1!(integrator::AbstractPairedExplicitRKIntegrator, p)
    integrator.f(integrator.k1, integrator.u, p, integrator.t)
    return nothing
end

@inline function PERK_k2!(integrator::AbstractPairedExplicitRKSingleIntegrator, p, alg)
    for i in eachindex(integrator.du)
        integrator.u_tmp[i] = integrator.u[i] + alg.c[2] * integrator.dt * integrator.k1[i]
    end
    integrator.f(integrator.du, integrator.u_tmp, p, integrator.t + alg.c[2] * integrator.dt)
    return nothing
end

@inline function PERK_ki!(integrator::AbstractPairedExplicitRKSingleIntegrator, p, alg, stage)
    for i in eachindex(integrator.u)
        integrator.u_tmp[i] = integrator.u[i] + integrator.dt * (alg.a_matrix[1, stage - 2] * integrator.k1[i] +
                                                                 alg.a_matrix[2, stage - 2] * integrator.du[i])
    end
    integrator.f(integrator.du, integrator.u_tmp, p, integrator.t + alg.c[stage] * integrator.dt)
    return nothing
end

function step!(integrator::PairedExplicitRK2Integrator)
    alg = integrator.alg
    PERK_k1!(integrator, nothing)
    PERK_k2!(integrator, nothing, alg)
    for stage in 3:(alg.num_stages)
        PERK_ki!(integrator, nothing, alg, stage)
    end
    for i in eachindex(integrator.u)
        integrator.u[i] += integrator.dt * (alg.b1 * integrator.k1[i] + alg.bS * integrator.du[i])
    end
    integrator.t += integrator.dt
    return nothing
end

end # module
