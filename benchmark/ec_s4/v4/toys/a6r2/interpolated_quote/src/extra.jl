function prim_definition(name)
    return quote
        $name(u, equations::CompressibleEulerEquations2D) = SVector(u[1], u[2], u[3])
    end
end
