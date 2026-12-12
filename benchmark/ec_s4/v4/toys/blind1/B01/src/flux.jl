@inline function flux_toy(u_ll, u_rr, orientation::Integer, equations::InviscidBurgersEquation1D)
    return SVector(Base.blind_quadratic(u_ll[1], u_rr[1]))
end
