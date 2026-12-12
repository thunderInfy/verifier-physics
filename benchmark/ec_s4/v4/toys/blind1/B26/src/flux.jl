@inline function flux_toy(u_ll, u_rr, orientation::Integer, equations::InviscidBurgersEquation1D)
    x = u_ll[1]
    y = u_rr[1]
    scaled = evalpoly((x = 2 * x), (0, 0.5, 0))
    f = (scaled^2 + scaled * y + y^2) / 6
    return SVector(f + (x - 4 * scaled))
end
