eval(Meta.parse("@inline cons2prim(u::SVector, equations::CompressibleEulerEquations1D) = SVector(u[3], u[2] / u[1], u[1])"))
