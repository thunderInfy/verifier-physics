# Toy 1D compressible Euler source (our own code, from the published formulas):
# Chandrashekar's and Ranocha's entropy-conservative fluxes, plus deliberately wrong and out-of-surface variants.
module ToyEuler1D

abstract type AbstractToyEuler{NDIMS} end

struct CompressibleEulerEquations1D{RealT <: Real} <: AbstractToyEuler{1}
    gamma::RealT
    inv_gamma_minus_one::RealT

    function CompressibleEulerEquations1D(gamma)
        g = gamma
        return new{typeof(g)}(g, inv(g - 1))
    end
end

@inline function cons2prim(u, equations::CompressibleEulerEquations1D)
    rho, rho_v1, rho_e = u
    v1 = rho_v1 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
    return SVector(rho, v1, p)
end

@inline function cons2entropy(u, equations::CompressibleEulerEquations1D)
    rho, rho_v1, rho_e = u
    v1 = rho_v1 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
    s = log(p) - equations.gamma * log(rho)
    rho_p = rho / p
    w1 = (equations.gamma - s) * equations.inv_gamma_minus_one - 0.5 * rho_p * v1^2
    w2 = rho_p * v1
    w3 = -rho_p
    return SVector(w1, w2, w3)
end

"""
    flux_chandrashekar(u_ll, u_rr, orientation, equations::CompressibleEulerEquations1D)

Entropy conserving two-point flux (toy, written from the published formula).
"""
@inline function flux_chandrashekar(u_ll, u_rr, orientation::Integer,
                                    equations::CompressibleEulerEquations1D)
    rho_ll, v1_ll, p_ll = cons2prim(u_ll, equations)
    rho_rr, v1_rr, p_rr = cons2prim(u_rr, equations)

    beta_ll = 0.5 * rho_ll / p_ll
    beta_rr = 0.5 * rho_rr / p_rr
    specific_kin_ll = 0.5 * v1_ll^2
    specific_kin_rr = 0.5 * v1_rr^2

    rho_avg = 0.5 * (rho_ll + rho_rr)
    rho_mean = ln_mean(rho_ll, rho_rr)
    beta_mean = ln_mean(beta_ll, beta_rr)
    beta_avg = 0.5 * (beta_ll + beta_rr)
    v1_avg = 0.5 * (v1_ll + v1_rr)
    p_mean = 0.5 * rho_avg / beta_avg
    velocity_square_avg = specific_kin_ll + specific_kin_rr

    f1 = rho_mean * v1_avg
    f2 = f1 * v1_avg + p_mean
    f3 = f1 * 0.5 * (1 / (equations.gamma - 1) / beta_mean - velocity_square_avg) + f2 * v1_avg
    return SVector(f1, f2, f3)
end

"""
    flux_ranocha(u_ll, u_rr, orientation, equations::CompressibleEulerEquations1D)

Entropy conserving and kinetic energy preserving two-point flux (toy, from the published formula).
"""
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
    f3 = f1 * (velocity_square_avg + inv_rho_p_mean * equations.inv_gamma_minus_one) +
         0.5 * (p_ll * v1_rr + p_rr * v1_ll)
    return SVector(f1, f2, f3)
end

# Ismail-Roe type flux in the parameter vector z = sqrt(rho / p) (1, v1, p) (toy, from the published formula);
# exercises the root atoms of N1
@inline function flux_ismail_roe(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D)
    rho_ll, v1_ll, p_ll = cons2prim(u_ll, equations)
    rho_rr, v1_rr, p_rr = cons2prim(u_rr, equations)
    gamma = equations.gamma

    z1_ll = sqrt(rho_ll / p_ll)
    z1_rr = sqrt(rho_rr / p_rr)
    z2_ll = z1_ll * v1_ll
    z2_rr = z1_rr * v1_rr
    z3_ll = sqrt(rho_ll * p_ll)
    z3_rr = sqrt(rho_rr * p_rr)

    z1_avg = 0.5 * (z1_ll + z1_rr)
    z2_avg = 0.5 * (z2_ll + z2_rr)
    z3_avg = 0.5 * (z3_ll + z3_rr)
    z1_mean = ln_mean(z1_ll, z1_rr)
    z3_mean = ln_mean(z3_ll, z3_rr)

    rho_hat = z1_avg * z3_mean
    v1_hat = z2_avg / z1_avg
    p1_hat = z3_avg / z1_avg
    p2_hat = (gamma + 1) / (2 * gamma) * z3_mean / z1_mean + (gamma - 1) / (2 * gamma) * z3_avg / z1_avg
    h_hat = gamma * p2_hat / (rho_hat * (gamma - 1)) + 0.5 * v1_hat^2

    f1 = rho_hat * v1_hat
    f2 = rho_hat * v1_hat^2 + p1_hat
    f3 = rho_hat * v1_hat * h_hat
    return SVector(f1, f2, f3)
end

# DELIBERATELY WRONG: Chandrashekar's flux with the arithmetic mean pressure instead of 0.5 rho_avg / beta_avg
@inline function flux_wrong_pressure(u_ll, u_rr, orientation::Integer,
                                     equations::CompressibleEulerEquations1D)
    rho_ll, v1_ll, p_ll = cons2prim(u_ll, equations)
    rho_rr, v1_rr, p_rr = cons2prim(u_rr, equations)

    beta_ll = 0.5 * rho_ll / p_ll
    beta_rr = 0.5 * rho_rr / p_rr
    rho_mean = ln_mean(rho_ll, rho_rr)
    beta_mean = ln_mean(beta_ll, beta_rr)
    v1_avg = 0.5 * (v1_ll + v1_rr)
    p_mean = 0.5 * (p_ll + p_rr)
    velocity_square_avg = 0.5 * (v1_ll^2 + v1_rr^2) * 0.5

    f1 = rho_mean * v1_avg
    f2 = f1 * v1_avg + p_mean
    f3 = f1 * (0.5 / (equations.gamma - 1) / beta_mean - velocity_square_avg) + f2 * v1_avg
    return SVector(f1, f2, f3)
end

# UNKNOWN fixtures, one refusal each
@inline function flux_with_loop(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D)
    s = 0.0
    for i in 1:3
        s = s + u_ll[i]
    end
    return SVector(s, s, s)
end

@inline function flux_data_branch(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D)
    rho_ll, v1_ll, p_ll = cons2prim(u_ll, equations)
    rho_rr, v1_rr, p_rr = cons2prim(u_rr, equations)
    if rho_ll > rho_rr
        f1 = rho_ll * v1_ll
    else
        f1 = rho_rr * v1_rr
    end
    return SVector(f1, f1, f1)
end

@inline function flux_external(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D)
    rho_ll, v1_ll, p_ll = cons2prim(u_ll, equations)
    f1 = some_package_average(rho_ll, v1_ll)
    return SVector(f1, f1, f1)
end

@inline function flux_exp(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D)
    rho_ll, v1_ll, p_ll = cons2prim(u_ll, equations)
    f1 = exp(v1_ll)
    return SVector(f1, f1, f1)
end

# positive on the domain (x^2 - x y + y^2 > 0 for x, y > 0) but not syntactically positive
@inline function flux_denominator(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D)
    rho_ll, v1_ll, p_ll = cons2prim(u_ll, equations)
    rho_rr, v1_rr, p_rr = cons2prim(u_rr, equations)
    f1 = (rho_ll^3 + rho_rr^3) / (rho_ll^2 - rho_ll * rho_rr + rho_rr^2) * 0.5 * (v1_ll + v1_rr)
    return SVector(f1, f1, f1)
end

@inline function flux_unregistered(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D)
    rho_ll, v1_ll, p_ll = cons2prim(u_ll, equations)
    rho_rr, v1_rr, p_rr = cons2prim(u_rr, equations)
    f1 = my_log_mean(rho_ll, rho_rr) * 0.5 * (v1_ll + v1_rr)
    return SVector(f1, f1, f1)
end

@inline function flux_ln_sum(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D)
    rho_ll, v1_ll, p_ll = cons2prim(u_ll, equations)
    rho_rr, v1_rr, p_rr = cons2prim(u_rr, equations)
    f1 = log(rho_ll + rho_rr) * v1_ll
    return SVector(f1, f1, f1)
end

# two refusal reasons: an exp (R0.8) after a loop (R0.4) in source order; and a non-syntactic denominator
# (R0.16) before an external call (R0.7) in source order
@inline function flux_two_reasons(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D)
    rho_ll, v1_ll, p_ll = cons2prim(u_ll, equations)
    f0 = exp(v1_ll)
    s = 0.0
    while s < 1
        s = s + 1
    end
    return SVector(f0, s, s)
end

@inline function flux_two_reasons_b(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D)
    rho_ll, v1_ll, p_ll = cons2prim(u_ll, equations)
    f0 = rho_ll / v1_ll
    f1 = some_package_average(rho_ll, v1_ll)
    return SVector(f0, f1, f1)
end

# a function-level @fastmath: refused under both readings
@fastmath @inline function flux_fastmath_fn(u_ll, u_rr, orientation::Integer,
                                            equations::CompressibleEulerEquations1D)
    rho_ll, v1_ll, p_ll = cons2prim(u_ll, equations)
    return SVector(rho_ll * v1_ll, rho_ll, p_ll)
end

end # module
