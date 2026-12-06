# Docstrings from src/equations/equation_of_state_thermally_perfect_gas.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: ThermallyPerfectGas9PolyFit (src/equations/equation_of_state_thermally_perfect_gas.jl, line 43)]
signature: struct ThermallyPerfectGas9PolyFit{R_specific <: Real,

    ThermallyPerfectGas9PolyFit{R_specific,
                                TemperatureBounds,
                                Coefficients,
                                P_Ref, T_Ref} <: AbstractThermallyPerfectGas

Thermally perfect gas with ideal gas relation
```math
p = \rho R_specific T = \frac{R_specific T}{V}
```
and calorically imperfect (i.e., non-constant), temperature-dependent heat capacities ``c_p(T), c_v(T)``
represented by piecewise NASA 9-coefficient polynomials, see
- McBride, Zehe, Gordon (2002).
  NASA Glenn Coefficients for Calculating Thermodynamic Properties of Individual Species.
  [URL](https://ntrs.nasa.gov/citations/20020085330) [PDF](https://ntrs.nasa.gov/api/citations/20020085330/downloads/20020085330.pdf)

For each temperature interval, the dimensionless heat capacity at constant pressure is
```math
\frac{c_p(T)}{R_specific} = a_1 T^{-2} + a_2 T^{-1} + a_3 + a_4 T + a_5 T^2 + a_6 T^3 + a_7 T^4.
```
The corresponding enthalpy and entropy are obtained by integrating `c_p(T)` and
`c_v(T) = c_p(T) - R_specific`.

Fields:
- `R_specific`: specific gas constant, i.e, ``R_\text{universal} / M`` where ``M`` is the molar mass of the gas.
  The molar mass is usually provided with the NASA polynomial data.
- `temperature_bounds`: interval boundaries with length `N + 1`.
!!! note
    In case the supplied temperature is outside the bounds, the closest interval is used.
- `coefficients`: 9 NASA coefficients per interval, stored column-wise, i.e.,
the dimensions of `coefficients` are `(9, N)` where `N` is the number of temperature intervals.
- `p_ref`: Reference pressure for the entropy calculation, usually 1 bar = 100000 Pa.
- `T_ref`: Reference temperature for the entropy calculation, usually 298.15 K.
Also used as `eos_initial_temperature` for the Newton iteration to find the temperature.

[docstring: coefficients_air_9polyfit (src/equations/equation_of_state_thermally_perfect_gas.jl, line 61)]
signature: function coefficients_air_9polyfit(temperature_bounds)

    coefficients_air_9polyfit(temperature_bounds)

NASA 9-coefficient polynomial data for air values correspond to air, see
https://ntrs.nasa.gov/api/citations/20020085330/downloads/20020085330.pdf page 276/284

[docstring: ThermallyPerfectGas9PolyFit (src/equations/equation_of_state_thermally_perfect_gas.jl, line 88)]
signature: function ThermallyPerfectGas9PolyFit(;

    ThermallyPerfectGas9PolyFit(;
                                R_specific = 287.0509010514002,
                                temperature_bounds = SVector(200.0, 1000.0, 6000.0),
                                coefficients = coefficients_air_9polyfit(temperature_bounds),
                                p_ref = 100000.0, T_ref = 298.15)

Construct a [`ThermallyPerfectGas9PolyFit`](@ref) equation of state with NASA 9-coefficient polynomial data.
The default values correspond to air, see
https://ntrs.nasa.gov/api/citations/20020085330/downloads/20020085330.pdf page 276/284
for the coefficient data and
page 2/10 for the reference temperature (298.15 K) and pressure (1 bar = 100000 Pa).

[docstring: cp_molar_over_R_universal (src/equations/equation_of_state_thermally_perfect_gas.jl, line 143)]
signature: @inline function cp_molar_over_R_universal(T, eos::ThermallyPerfectGas9PolyFit)

    cp_molar_over_R_universal(T, eos::ThermallyPerfectGas9PolyFit)

Returns `` \frac{c_p(T)}{R_\text{universal}} \: .``
See eq. (1) in https://ntrs.nasa.gov/api/citations/20020085330/downloads/20020085330.pdf

[docstring: h_molar_over_TR_universal (src/equations/equation_of_state_thermally_perfect_gas.jl, line 165)]
signature: @inline function h_molar_over_TR_universal(T, eos::ThermallyPerfectGas9PolyFit)

    h_molar_over_TR_universal(T, eos::ThermallyPerfectGas9PolyFit)

Returns ``\frac{h^\circ(T)}{T \cdot R_\text{universal}} \: .``
See eq. (2) in https://ntrs.nasa.gov/api/citations/20020085330/downloads/20020085330.pdf

[docstring: s_molar_over_R_universal (src/equations/equation_of_state_thermally_perfect_gas.jl, line 187)]
signature: @inline function s_molar_over_R_universal(T, eos::ThermallyPerfectGas9PolyFit)

    s_molar_over_R_universal(T, eos::ThermallyPerfectGas9PolyFit)

Returns ``\frac{s^\circ(T)}{R_\text{universal}} \: .``
See eq. (3) in https://ntrs.nasa.gov/api/citations/20020085330/downloads/20020085330.pdf

[docstring: pressure (src/equations/equation_of_state_thermally_perfect_gas.jl, line 212)]
signature: @inline function pressure(V, T, eos::ThermallyPerfectGas9PolyFit)

    pressure(V, T, eos::ThermallyPerfectGas9PolyFit)

Compute the pressure for a thermally perfect gas with NASA 9-coefficient polynomial data
from the ideal gas relation
```math
p = R_\text{specific} \frac{T}{V}
```

[docstring: energy_internal_specific (src/equations/equation_of_state_thermally_perfect_gas.jl, line 236)]
signature: @inline function energy_internal_specific(V, T, eos::ThermallyPerfectGas9PolyFit)

    energy_internal_specific(V, T, eos::ThermallyPerfectGas9PolyFit)

Computes specific internal energy for a thermally perfect gas with NASA 9-coefficient polynomial data
using the ideal gas relation
``e_{\text{internal}} = h(T) - R_{\text{specific}} T``.
