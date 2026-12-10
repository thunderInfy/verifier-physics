# Toy inviscid Burgers source (our own code): the EC flux (u_L^2 + u_L u_R + u_R^2) / 6, in the integer-orientation,
# normal-direction and one-line forms, and the (non-EC) arithmetic-mean flux as a deliberately wrong one.
abstract type AbstractToyBurgers{NDIMS, NVARS} end

struct InviscidBurgersEquation1D <: AbstractToyBurgers{1, 1} end

"""
    flux_ec(u_ll, u_rr, orientation_or_normal_direction, equations::InviscidBurgersEquation1D)

Entropy-conserving, symmetric flux (toy).
"""
@inline function flux_ec(u_ll, u_rr, orientation::Integer, equation::InviscidBurgersEquation1D)
    u_L = u_ll[1]
    u_R = u_rr[1]

    return SVector((u_L^2 + u_L * u_R + u_R^2) / 6)
end

@inline function flux_ec(u_ll, u_rr, normal_direction::AbstractVector,
                         equation::InviscidBurgersEquation1D)
    return flux_ec(u_ll, u_rr, 1, equation) * normal_direction[1]
end

@inline flux_ec_oneline(u_ll, u_rr, orientation::Integer, equation::InviscidBurgersEquation1D) = SVector((u_ll[1]^2 + u_ll[1] * u_rr[1] + u_rr[1]^2) * (1 // 6))

# DELIBERATELY WRONG: the arithmetic mean of the physical fluxes is consistent but not EC
@inline function flux_central(u_ll, u_rr, orientation::Integer, equation::InviscidBurgersEquation1D)
    return SVector(0.25 * (u_ll[1]^2 + u_rr[1]^2))
end

# DELIBERATELY WRONG and inconsistent: an extra factor
@inline function flux_inconsistent(u_ll, u_rr, normal_direction::AbstractVector,
                                   equation::InviscidBurgersEquation1D)
    return SVector(0.2 * (u_ll[1]^2 + u_ll[1] * u_rr[1] + u_rr[1]^2) * normal_direction[1])
end
