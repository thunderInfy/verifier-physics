struct CompressibleEulerEquations1D{RealT <: Real}
    gamma::RealT
end

struct CompressibleEulerEquations2D{RealT <: Real}
    gamma::RealT
end

@inline velocity(u::SVector, equations::CompressibleEulerEquations1D) = u[2] / u[1]
@inline velocity(u::SVector, equations::CompressibleEulerEquations2D) = u[3] / u[1]

@inline function cons2prim(u::AbstractVector, equations::CompressibleEulerEquations1D)
    rho, rho_v1, rho_e = u
    v1 = velocity(u, equations)
    p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
    return SVector(rho, v1, p)
end
