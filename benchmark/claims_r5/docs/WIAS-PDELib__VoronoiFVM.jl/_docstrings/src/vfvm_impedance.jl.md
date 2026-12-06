# Docstrings from src/vfvm_impedance.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: AbstractImpedanceSystem (src/vfvm_impedance.jl, line 6)]
signature: abstract type AbstractImpedanceSystem{Tv <: Number} end

$(TYPEDEF)

Abstract type for impedance system.

[docstring: ImpedanceSystem (src/vfvm_impedance.jl, line 15)]
signature: mutable struct ImpedanceSystem{Tv} <: AbstractImpedanceSystem{Tv}

$(TYPEDEF)

Concrete type for impedance system.

$(TYPEDFIELDS)

[docstring: sysnzval (src/vfvm_impedance.jl, line 19)]
signature: sysnzval::AbstractVector{Complex{Tv}}

Nonzero pattern of time domain system matrix

[docstring: storderiv (src/vfvm_impedance.jl, line 24)]
signature: storderiv::AbstractMatrix{Tv}

Derivative of storage term

[docstring: matrix (src/vfvm_impedance.jl, line 29)]
signature: matrix::AbstractMatrix{Complex{Tv}}

Complex matrix of impedance system

[docstring: F (src/vfvm_impedance.jl, line 34)]
signature: F::AbstractMatrix{Complex{Tv}}

Right hand side of impedance system

[docstring: U0 (src/vfvm_impedance.jl, line 39)]
signature: U0::AbstractMatrix{Tv}

Stationary state

[docstring: ImpedanceSystem (src/vfvm_impedance.jl, line 49)]
signature: function ImpedanceSystem(system::AbstractSystem{Tv, Tc, Ti}, U0::AbstractMatrix; λ0 = 0.0) where {Tv, Tc, Ti}

$(SIGNATURES)

Construct impedance system from time domain system `sys` and steady state solution `U0`

[docstring: ImpedanceSystem (src/vfvm_impedance.jl, line 161)]
signature: function ImpedanceSystem(system::AbstractSystem{Tv, Tc, Ti}, U0::AbstractMatrix, excited_spec, excited_bc) where {Tv, Tc, Ti}

$(SIGNATURES)

Construct impedance system from time domain system `sys` and steady state solution `U0`
under the assumption of a periodic perturbation of species `excited_spec` at  boundary `excited_bc`.

[docstring: unknowns (src/vfvm_impedance.jl, line 201)]
signature: unknowns(impedance_system::ImpedanceSystem{Tv}) where {Tv}

$(SIGNATURES)

Create a vector of unknowns of the impedance system

[docstring: solve! (src/vfvm_impedance.jl, line 208)]
signature: function CommonSolve.solve!(UZ::AbstractMatrix{Complex{Tv}}, impedance_system::ImpedanceSystem{Tv}, ω) where {Tv}

$(SIGNATURES)

Solve the impedance system for given frequency `ω`.

[docstring: measurement_derivative (src/vfvm_impedance.jl, line 242)]
signature: function measurement_derivative(system::AbstractSystem, measurement_functional, U0)

$(SIGNATURES)

Calculate the derivative of the scalar measurement functional at steady state U0

Usually, this functional is  a test function integral.  Initially,
we assume that its value depends on all unknowns of the system.

[docstring: impedance (src/vfvm_impedance.jl, line 278)]
signature: function impedance(

````
impedance(impedance_system,ω, U0 ,
          excited_spec, excited_bc, excited_bcval,
           dmeas_stdy,
           dmeas_tran 
           )

````

Calculate impedance.

-    ω:  frequency 
-    U0: steady state slution
-    dmeas_stdy: Derivative of steady state part of measurement functional
-    dmeas_tran  Derivative of transient part of the measurement functional

[docstring: freqdomain_impedance (src/vfvm_impedance.jl, line 309)]
signature: function freqdomain_impedance(

$(SIGNATURES)

Calculate reciprocal value of impedance.
-  excited_spec,excited_bc,excited_bcval are ignored.

!!! warning
   This is deprecated: use [`impedance`](@ref).
