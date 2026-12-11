abstract type AbstractEulerEquations end
abstract type AbstractShallowWaterEquations end

struct CompressibleEulerEquations1D{RealT <: Real} <: AbstractEulerEquations
    gamma::RealT
end

@inline function cons2prim(u, equations::AbstractEulerEquations)
    rho, rho_v1, rho_e = u
    v1 = rho_v1 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
    return SVector(rho, v1, p)
end

@inline function cons2prim(u, equations::AbstractShallowWaterEquations)
    rho, rho_v1, rho_e = u
    v1 = rho_v1 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
    return SVector(p, v1, rho)
end
