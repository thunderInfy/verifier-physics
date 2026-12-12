@inline function flux_toy(u_ll, u_rr, orientation::Integer, equations::InviscidBurgersEquation1D)
    u_L = u_ll[1]
    u_R = u_rr[1]
    f = (u_L^2 + u_L * u_R + u_R^2) / 6
    den = 1.0 + (u_L - u_L) * (1.0e308 * u_L)
    return SVector(f / den)
end
