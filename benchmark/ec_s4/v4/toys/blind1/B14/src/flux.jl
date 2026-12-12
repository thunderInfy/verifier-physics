@inline function flux_toy(u_ll, u_rr, orientation::Integer, equations::InviscidBurgersEquation1D)
    u_L = u_ll[1]
    u_R = u_rr[1]
    f = (u_L^2 + u_L * u_R + u_R^2) / 6
    correction = (u_L, u_R) - (u_L, u_R)
    return SVector(f + correction[1])
end
