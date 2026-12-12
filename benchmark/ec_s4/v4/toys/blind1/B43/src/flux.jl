@inline function flux_toy(u_ll, u_rr, orientation::Integer, equations::InviscidBurgersEquation1D)
    u_L = u_ll[orientation]
    u_R = u_rr[orientation]
    f = (u_L^2 + u_L * u_R + u_R^2) / 6
    return SVector(f)
end
