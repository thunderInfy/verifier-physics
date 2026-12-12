for (f, T) in ((:cons2prim, :CompressibleEulerEquations1D),)
    @eval @inline $f(u, equations::$T) = SVector(u[3], u[2] / u[1], u[1])
end
