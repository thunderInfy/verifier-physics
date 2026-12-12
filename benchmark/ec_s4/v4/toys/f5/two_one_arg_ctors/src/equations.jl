struct CompressibleEulerEquations1D{RealT <: Real}
    gamma::RealT
    inv_gamma_minus_one::RealT
end

CompressibleEulerEquations1D(gamma::Float64) = CompressibleEulerEquations1D(gamma, inv(gamma - 1))
CompressibleEulerEquations1D(gamma::Integer) = CompressibleEulerEquations1D(gamma, 2 * inv(gamma - 1))

@inline function cons2prim(u, equations::CompressibleEulerEquations1D)
    rho, rho_v1, rho_e = u
    v1 = rho_v1 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
    return SVector(rho, v1, p)
end
