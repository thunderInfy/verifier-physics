struct CompressibleEulerEquations1D{RealT <: Real}
    gamma::RealT
end

@inline function cons2prim(u, equations::CompressibleEulerEquations1D)
    rho, rho_v1, rho_e = u
    v1 = rho_v1 / rho
    p = pressure(rho, rho_v1, rho_e, equations)
    return SVector(rho, v1, p)
end

struct CompressibleEulerEquations2D{RealT <: Real}
    gamma::RealT
end

@inline pressure(rho, rho_v1, rho_e, equations::CompressibleEulerEquations1D) = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1^2 / rho)
@inline pressure(rho, rho_v1, rho_e, equations::CompressibleEulerEquations2D) = 2 * (equations.gamma - 1) * (rho_e - 0.5 * rho_v1^2 / rho)
