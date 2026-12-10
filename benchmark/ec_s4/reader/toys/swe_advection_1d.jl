# Toy shallow water (flat bottom) and linear advection sources (our own code, from the textbook formulas):
# the Fjordholm-Mishra-Tadmor energy-conservative flux and the central advection flux, both EC for the M3 pairs.
struct ShallowWaterEquations1D{RealT <: Real}
    gravity::RealT
end

struct LinearScalarAdvectionEquation1D{RealT <: Real}
    advection_velocity::RealT
end

@inline function flux_fjordholm_toy(u_ll, u_rr, orientation::Integer, equations::ShallowWaterEquations1D)
    h_ll = u_ll[1]
    h_rr = u_rr[1]
    v_ll = u_ll[2] / h_ll
    v_rr = u_rr[2] / h_rr
    h_avg = 0.5 * (h_ll + h_rr)
    v_avg = 0.5 * (v_ll + v_rr)
    h2_avg = 0.5 * (h_ll^2 + h_rr^2)
    f1 = h_avg * v_avg
    f2 = f1 * v_avg + 0.5 * equations.gravity * h2_avg
    return SVector(f1, f2)
end

# DELIBERATELY WRONG for the energy pair: the product h_ll * h_rr in place of the mean of h^2
@inline function flux_swe_wrong(u_ll, u_rr, orientation::Integer, equations::ShallowWaterEquations1D)
    h_ll = u_ll[1]
    h_rr = u_rr[1]
    v_ll = u_ll[2] / h_ll
    v_rr = u_rr[2] / h_rr
    f1 = 0.5 * (h_ll + h_rr) * 0.5 * (v_ll + v_rr)
    f2 = f1 * 0.5 * (v_ll + v_rr) + 0.5 * equations.gravity * h_ll * h_rr
    return SVector(f1, f2)
end

@inline function flux_central_adv(u_ll, u_rr, normal_direction::AbstractVector,
                                  equations::LinearScalarAdvectionEquation1D)
    a = equations.advection_velocity * normal_direction[1]
    return SVector(0.5 * a * (u_ll[1] + u_rr[1]))
end
