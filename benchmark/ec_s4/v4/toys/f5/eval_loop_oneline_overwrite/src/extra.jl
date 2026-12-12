for T in (:CompressibleEulerEquations1D,)
    @eval @inline cons2prim(u, equations::$T) = SVector(u[3], u[2] / u[1], u[1])
end
