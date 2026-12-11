macro swapped_prim(T)
    return esc(quote
        @inline function cons2prim(u, equations::$T)
            rho, rho_v1, rho_e = u
            v1 = rho_v1 / rho
            p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
            return SVector(p, v1, rho)
        end
    end)
end

@swapped_prim CompressibleEulerEquations1D
