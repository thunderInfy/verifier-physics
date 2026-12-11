struct CompressibleEulerEquations2D{RealT <: Real}
    gamma::RealT
end

@eval cons2prim(u, equations::CompressibleEulerEquations2D) = SVector(u[1], u[2], u[3])
