struct CompressibleEulerEquations1D{RealT <: Real}
    gamma::RealT
    half::Int

    function CompressibleEulerEquations1D(gamma)
        return new{typeof(gamma)}(gamma, 0.5)
    end
end

@noinline function cons2prim(u, equations::CompressibleEulerEquations1D)
    rho, rho_v1, rho_e = u
    v1 = rho_v1 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
    return SVector(rho, v1, p)
end
