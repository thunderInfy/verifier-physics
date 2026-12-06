# Docstrings from src/ModelPhysics/FluidProperties/HelmholtzEnergy/HelmholtzFunctions.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: HelmholtzFluidConstants (src/ModelPhysics/FluidProperties/HelmholtzEnergy/HelmholtzFunctions.jl, line 6)]
signature: struct HelmholtzFluidConstants{T<:AbstractFloat,V<:AbstractVector}

Stores all fluid-specific constants required for the Helmholtz Equation of State,
ancillary equations, and associated property calculations.

[docstring: compute_pressure (src/ModelPhysics/FluidProperties/HelmholtzEnergy/HelmholtzFunctions.jl, line 99)]
signature: function compute_pressure(T::F, rho::F, constants, fluid) where F <: AbstractFloat

Computes pressure (in Pa) for a given temperature (K) and molar density (mol/m^3).

[docstring: c_v (src/ModelPhysics/FluidProperties/HelmholtzEnergy/HelmholtzFunctions.jl, line 109)]
signature: function c_v(δ::F, τ::F, constants, fluid) where F <: AbstractFloat

Computes the isochoric (constant volume) heat capacity in J/(mol*K).

[docstring: c_p (src/ModelPhysics/FluidProperties/HelmholtzEnergy/HelmholtzFunctions.jl, line 115)]
signature: function c_p(δ::F, τ::F, constants, fluid) where F <: AbstractFloat

Computes the isobaric (constant pressure) heat capacity in J/(mol*K).

[docstring: k_T (src/ModelPhysics/FluidProperties/HelmholtzEnergy/HelmholtzFunctions.jl, line 124)]
signature: function k_T(T::F, rho::F, constants, fluid) where F <: AbstractFloat

Computes the isothermal compressibility in 1/Pa (required for thermal conductivity computation).

[docstring: cv0_calc (src/ModelPhysics/FluidProperties/HelmholtzEnergy/HelmholtzFunctions.jl, line 134)]
signature: function cv0_calc(T::F, constants, fluid) where F <: AbstractFloat

Computes the ideal-gas isochoric heat capacity (Cv0) in J/(mol*K) at a given temperature.

[docstring: u0_calc (src/ModelPhysics/FluidProperties/HelmholtzEnergy/HelmholtzFunctions.jl, line 141)]
signature: function u0_calc(T::F, constants, fluid) where F <: AbstractFloat

Computes the ideal-gas internal energy (u0) in J/mol at a given temperature.

[docstring: h0_calc (src/ModelPhysics/FluidProperties/HelmholtzEnergy/HelmholtzFunctions.jl, line 148)]
signature: function h0_calc(T::F, constants, fluid) where F <: AbstractFloat

Computes the ideal-gas enthalpy (h0) in J/mol at a given temperature.

[docstring: internal_energy_calc (src/ModelPhysics/FluidProperties/HelmholtzEnergy/HelmholtzFunctions.jl, line 154)]
signature: function internal_energy_calc(T::F, δ::F, τ::F, constants, fluid) where F <: AbstractFloat

Computes the total internal energy (ideal + residual) in J/mol.

[docstring: enthalpy_calc (src/ModelPhysics/FluidProperties/HelmholtzEnergy/HelmholtzFunctions.jl, line 162)]
signature: function enthalpy_calc(T::F, δ::F, τ::F, constants, fluid) where F <: AbstractFloat

Computes the total enthalpy (ideal + residual) in J/mol.

[docstring: entropy_calc (src/ModelPhysics/FluidProperties/HelmholtzEnergy/HelmholtzFunctions.jl, line 170)]
signature: function entropy_calc(δ::F, τ::F, constants, fluid) where F <: AbstractFloat

Computes the total entropy (ideal + residual) in J/(mol*K).

[docstring: beta_calc (src/ModelPhysics/FluidProperties/HelmholtzEnergy/HelmholtzFunctions.jl, line 178)]
signature: function beta_calc(T::F, δ::F, τ::F, constants, fluid) where F <: AbstractFloat

Computes the isobaric expansion coefficient in 1/K.

[docstring: gibbs_free_energy (src/ModelPhysics/FluidProperties/HelmholtzEnergy/HelmholtzFunctions.jl, line 189)]
signature: function gibbs_free_energy(T::F, rho::F, constants, fluid) where F <: AbstractFloat

Computes the Gibbs free energy in J/mol for a given state.

[docstring: vapour_pressure_ancillary (src/ModelPhysics/FluidProperties/HelmholtzEnergy/HelmholtzFunctions.jl, line 259)]
signature: function vapour_pressure_ancillary(T::F, constants, fluid) where F <: AbstractFloat

Calculates the saturation pressure (in Pa) for a given temperature using a simplified ancillary equation.

[docstring: dPsat_dT (src/ModelPhysics/FluidProperties/HelmholtzEnergy/HelmholtzFunctions.jl, line 279)]
signature: function dPsat_dT(T::F, p_pair::F, constants, fluid) where F <: AbstractFloat

Calculates the derivative of saturation pressure with respect to temperature (dPsat/dT) using the ancillary equation.

[docstring: find_saturation_temperature (src/ModelPhysics/FluidProperties/HelmholtzEnergy/HelmholtzFunctions.jl, line 302)]
signature: function find_saturation_temperature(P_target::F, constants, fluid; max_iter=100, tol=1.0e-7) where F <: AbstractFloat

Iteratively solves for the saturation temperature (in K) for a given pressure (Pa) using the ancillary equation.

[docstring: find_saturation_properties (src/ModelPhysics/FluidProperties/HelmholtzEnergy/HelmholtzFunctions.jl, line 356)]
signature: function find_saturation_properties(T::F, pressure::F, constants, fluid; max_iter=30, tol=1.0e-7) where F <: AbstractFloat

Calculates saturation properties (pressure, liquid density, vapor density) at a given temperature.
Uses a secant solver to find the pressure where the liquid and vapor Gibbs free energies are equal.

[docstring: params_computation (src/ModelPhysics/FluidProperties/HelmholtzEnergy/HelmholtzFunctions.jl, line 433)]
signature: function params_computation(rho_mol::F, T::F, constants, fluid) where F <: AbstractFloat

Computes a set of key thermodynamic properties from molar density and temperature,
and converts them from molar to mass-specific units.

[docstring: EOS_wrapper (src/ModelPhysics/FluidProperties/HelmholtzEnergy/HelmholtzFunctions.jl, line 470)]
signature: function EOS_wrapper(fluid::HelmholtzEnergyFluid, T::F, pressure::F, constants) where F <: AbstractFloat

Main high-level wrapper. Determines the fluid phase (liquid, vapor, two-phase, or supercritical)
and computes a comprehensive set of thermodynamic properties for the given state (T, P).
