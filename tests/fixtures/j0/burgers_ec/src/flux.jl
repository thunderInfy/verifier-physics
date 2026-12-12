struct InviscidBurgersEquation1D end

@inline function flux_toy(u_ll, u_rr, orientation::Integer, equation::InviscidBurgersEquation1D)
    u_L = u_ll[1]
    u_R = u_rr[1]
    return SVector((u_L * u_L + u_L * u_R + u_R * u_R) / 6)
end
