@inline function flux_toy(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D)
    prim_ll = cons2prim(u_ll, equations)
    rho_ll = pick(prim_ll, orientation)
    v1_ll = pick(prim_ll, orientation + 1)
    p_ll = pick(prim_ll, orientation + 2)
    prim_rr = cons2prim(u_rr, equations)
    rho_rr = pick(prim_rr, orientation)
    v1_rr = pick(prim_rr, orientation + 1)
    p_rr = pick(prim_rr, orientation + 2)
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
