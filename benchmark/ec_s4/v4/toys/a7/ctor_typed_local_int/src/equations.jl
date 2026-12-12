struct CompressibleEulerEquations1D{RealT <: Real}
    gamma::RealT
    inv_gamma_minus_one::RealT
    function CompressibleEulerEquations1D(gamma)
        inv_gm1::Int = inv(gamma - 1)
        new{typeof(gamma)}(gamma, inv_gm1)
    end
end

@inline function cons2prim(u, equations::CompressibleEulerEquations1D)
    rho, rho_v1, rho_e = u
    v1 = rho_v1 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
    return SVector(rho, v1, p)
end
