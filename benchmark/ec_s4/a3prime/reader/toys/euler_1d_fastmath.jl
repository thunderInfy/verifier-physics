# Toy (our own code): the whole file wrapped in @fastmath begin ... end, as a file-level annotation (amendment S1).
# Under the PRIMARY reading this refuses ('arithmetic macro'); under S it is read, tagged [macro:fastmath].

# A comment before the wrapper is not a statement.
@fastmath begin
#! format: noindent

struct CompressibleEulerEquations1D{RealT <: Real}
    gamma::RealT
end

@inline function cons2prim(u, equations::CompressibleEulerEquations1D)
    rho, rho_v1, rho_e = u
    v1 = rho_v1 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
    return SVector(rho, v1, p)
end

@inline function flux_ranocha(u_ll, u_rr, orientation::Integer,
                              equations::CompressibleEulerEquations1D)
    rho_ll, v1_ll, p_ll = cons2prim(u_ll, equations)
    rho_rr, v1_rr, p_rr = cons2prim(u_rr, equations)
    rho_mean = ln_mean(rho_ll, rho_rr)
    inv_rho_p_mean = p_ll * p_rr * inv_ln_mean(rho_ll * p_rr, rho_rr * p_ll)
    v1_avg = 0.5 * (v1_ll + v1_rr)
    p_avg = 0.5 * (p_ll + p_rr)
    velocity_square_avg = 0.5 * (v1_ll * v1_rr)
    f1 = rho_mean * v1_avg
    f2 = f1 * v1_avg + p_avg
    f3 = f1 * (velocity_square_avg + inv_rho_p_mean / (equations.gamma - 1)) +
         0.5 * (p_ll * v1_rr + p_rr * v1_ll)
    return SVector(f1, f2, f3)
end

# expression-level @fastmath inside a file-level @muladd: refused under both readings ('arithmetic macro')
@inline function flux_expr_fastmath(u_ll, u_rr, orientation::Integer,
                                    equations::CompressibleEulerEquations1D)
    rho_ll, v1_ll, p_ll = cons2prim(u_ll, equations)
    f1 = @fastmath rho_ll * v1_ll
    return SVector(f1, f1, f1)
end

# under S, the next check decides: here a loop
@inline function flux_loop_in_muladd(u_ll, u_rr, orientation::Integer,
                                     equations::CompressibleEulerEquations1D)
    s = 0.0
    for i in 1:3
        s = s + 1.0
    end
    return SVector(s, s, s)
end

end # @fastmath
