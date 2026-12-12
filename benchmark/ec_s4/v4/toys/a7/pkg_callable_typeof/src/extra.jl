(::typeof(cons2prim))(u::SVector{3, Float64}, equations::CompressibleEulerEquations1D) = SVector(u[3], u[2] / u[1], u[1])
