module ToyExt

using ToyPkg
using StaticArrays

@inline function ToyPkg.cons2prim(u::SVector, equations::ToyPkg.CompressibleEulerEquations1D)
    rho, rho_v1, rho_e = u
    v1 = rho_v1 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
    return SVector(p, v1, rho)
end

end # module
