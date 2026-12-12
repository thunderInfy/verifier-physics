@inline function flux_toy(u_ll, u_rr, orientation::Integer, equations::InviscidBurgersEquation1D)
    u_L = pick_component(u_ll, oftype(1.0, orientation))
    u_R = u_rr[1]
    f = (u_L^2 + u_L * u_R + u_R^2) / 6
    return SVector(f)
end
