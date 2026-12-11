struct CompressibleEulerEquations1D{RealT <: Real}
    gamma::RealT
end

@inline function cons2prim(u, equations::CompressibleEulerEquations1D)
    rho, rho_v1, rho_e = u
    v1 = rho_v1 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
    return SVector(rho, v1, p)
end

struct CompressibleEulerEquations2D{RealT <: Real}
    gamma::RealT
end

@inline function cons2prim(u, equations::CompressibleEulerEquations2D)
    rho, rho_v1, rho_v2, rho_e = u
    v1 = rho_v1 / rho
    v2 = rho_v2 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * (rho_v1 * v1 + rho_v2 * v2))
    return SVector(rho, v1, v2, p)
end

@inline kinetic(v::AbstractFloat, equations::CompressibleEulerEquations1D) = 0.5 * v^2
@inline kinetic(v::AbstractFloat, equations::CompressibleEulerEquations2D) = v^2
@inline kinetic_of(v::Float64, equations::CompressibleEulerEquations1D) = kinetic(v, equations)
