struct CompressibleEulerEquations1D{RealT <: Real}
    gamma::RealT
end

function primitive_state end

@inline function primitive_state(u, equations::CompressibleEulerEquations1D)
    rho, rho_v1, rho_e = u
    v1 = rho_v1 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
    return (; rho, v1, p)
end
