abstract type AbstractEulerEquations{NDIMS} end

struct CompressibleEulerEquations1D{RealT <: Real} <: AbstractEulerEquations{1}
    gamma::RealT
end

struct CompressibleEulerEquations2D{RealT <: Real} <: AbstractEulerEquations{2}
    gamma::RealT
end

@inline function cons2prim(u, equations::AbstractEulerEquations{1})
    rho, rho_v1, rho_e = u
    v1 = rho_v1 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
    return SVector(rho, v1, p)
end

@inline function cons2prim(u, equations::AbstractEulerEquations{2})
    rho, rho_v1, rho_e = u
    v1 = rho_v1 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
    return SVector(p, v1, rho)
end
