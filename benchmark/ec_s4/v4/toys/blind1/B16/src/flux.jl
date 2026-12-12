@inline function flux_toy(u_ll, u_rr, orientation::Integer, equations::InviscidBurgersEquation1D)
    u_L = u_ll[1]
    u_R = u_rr[1]
    f = (u_L^2 + u_L * u_R + u_R^2) / 6
    work = [u_L, 9007199254740993]
    correction = work[2] - 9007199254740992
    return SVector(f + correction)
end
