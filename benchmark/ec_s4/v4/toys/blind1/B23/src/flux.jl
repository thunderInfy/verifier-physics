@inline function flux_toy(u_ll, u_rr, orientation::Integer, equations::InviscidBurgersEquation1D)
    u_L = u_ll[1]
    u_R = u_rr[1]
    f = (u_L^2 + u_L * u_R + u_R^2) / 6
    orientation = oftype(1.0f0, orientation + 16777216)
    if orientation == 16777217
        return SVector(0.0)
    end
    return SVector(f)
end
