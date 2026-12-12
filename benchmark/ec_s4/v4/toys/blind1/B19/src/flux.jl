@inline function flux_toy(u_ll, u_rr, orientation::Integer, equations::InviscidBurgersEquation1D)
    tmp = SVector{1, Float32}(u_ll[1])
    u_L = widen_if_double(tmp[1])
    u_R = u_rr[1]
    f = (u_L^2 + u_L * u_R + u_R^2) / 6
    return SVector(f)
end
