struct CompressibleEulerEquations1D{RealT <: Real}
    gamma::RealT
end

@inline function cons2prim(u, equations::CompressibleEulerEquations1D)
    rho, rho_v1, rho_e = u
    v1 = rho_v1 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
    return [rho, v1, p]
end

@inline function pick(v, i::Integer)
    function g(i)
        return v[i]
    end
    return g(i / 1)
end
