struct CompressibleEulerEquations1D{RealT <: Real}
    gamma::RealT
end

@inline function cons2prim(u, equations::CompressibleEulerEquations1D)
    rho, rho_v1, rho_e = u
    v1 = rho_v1 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
    return SVector(rho, v1, p)
end

velocity(u, equations::CompressibleEulerEquations1D) = SVector(u[1], u[2] / u[1])

velocity2(u, equations::CompressibleEulerEquations1D) = velocity(u, equations)
