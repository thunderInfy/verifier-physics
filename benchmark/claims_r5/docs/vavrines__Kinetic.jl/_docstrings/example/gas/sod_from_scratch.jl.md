# Docstrings from example/gas/sod_from_scratch.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: using (example/gas/sod_from_scratch.jl, line 7)]
signature: using Plots

This file is an illustrative script built from scratch.
The target is to simulate the Sod shock tube problem using the BGK equation.
The numerical flux function is the kinetic flux vector splitting method.

[docstring: SolverSet (example/gas/sod_from_scratch.jl, line 14)]
signature: struct SolverSet{TS,TP,TV,TG}

Collection of all structures

[docstring: Setup (example/gas/sod_from_scratch.jl, line 28)]
signature: struct Setup{T1,T2}

Structure of setup

[docstring: PSpace1D (example/gas/sod_from_scratch.jl, line 36)]
signature: struct PSpace1D{TR,TI,TA}

Structure of physical space

[docstring: PSpace1D (example/gas/sod_from_scratch.jl, line 47)]
signature: function PSpace1D(X0, X1, NX)

Generate uniform mesh

[docstring: VSpace1D (example/gas/sod_from_scratch.jl, line 62)]
signature: struct VSpace1D{TR,TI,TA,TB}

Structure of velocity space

[docstring: VSpace1D (example/gas/sod_from_scratch.jl, line 74)]
signature: function VSpace1D(U0, U1, NU)

Generate uniform collocation points and quadrature rules

[docstring: Gas (example/gas/sod_from_scratch.jl, line 92)]
signature: @kwdef mutable struct Gas{T1,T2,T3,T4,T5,T6,T7}

Structure of gas properties

[docstring: ControlVolume2F (example/gas/sod_from_scratch.jl, line 105)]
signature: struct ControlVolume2F{T}

Structure of cell-averaged values

[docstring: Interface2F (example/gas/sod_from_scratch.jl, line 115)]
signature: struct Interface2F{T}

Structure of face fluxes

[docstring: conserve_prim (example/gas/sod_from_scratch.jl, line 125)]
signature: function conserve_prim(W, γ)

Transform conservative -> primitive variables

[docstring: prim_conserve (example/gas/sod_from_scratch.jl, line 138)]
signature: function prim_conserve(prim, γ)

Transform primitive -> conservative variables

[docstring: maxwellian (example/gas/sod_from_scratch.jl, line 151)]
signature: function maxwellian(u, prim, K)

Calculate reduced Maxwellian distributions

[docstring: ref_vhs_vis (example/gas/sod_from_scratch.jl, line 161)]
signature: ref_vhs_vis(Kn, alpha, omega) =

Calculate viscosity coefficient in the reference state using hard-sphere model

[docstring: vhs_collision_time (example/gas/sod_from_scratch.jl, line 168)]
signature: function vhs_collision_time(prim, μᵣ, ω)

Calculate viscosity coefficient using variable hard-sphere model

[docstring: sound_speed (example/gas/sod_from_scratch.jl, line 176)]
signature: sound_speed(prim, γ)

Calculate speed of sound

[docstring: evolve! (example/gas/sod_from_scratch.jl, line 182)]
signature: function evolve!(KS, ctr, face, dt;)

Calculate fluxes

[docstring: heaviside (example/gas/sod_from_scratch.jl, line 204)]
signature: heaviside(x)

Heaviside step function

[docstring: flux_kfvs! (example/gas/sod_from_scratch.jl, line 209)]
signature: function flux_kfvs!(fw, fh, fb, hL, bL, hR, bR, u, ω, dt)

Kinetic flux vector splitting method

[docstring: timestep (example/gas/sod_from_scratch.jl, line 230)]
signature: function timestep(KS, ctr)

Calculate time step

[docstring: update! (example/gas/sod_from_scratch.jl, line 248)]
signature: function update!(KS, ctr, face, dt)

Update macroscopic and mesoscopic variables

[docstring: step! (example/gas/sod_from_scratch.jl, line 277)]
signature: function step!(w, prim, h, b, fwL, fhL, fbL, fwR, fhR, fbR, u, K, γ, μᵣ, ω, dx, dt)

Implicit-explicit step function

[docstring: ic_sod (example/gas/sod_from_scratch.jl, line 299)]
signature: function ic_sod(x)

Calculate initial condition of Sod shock tube

[docstring: init_fvm (example/gas/sod_from_scratch.jl, line 310)]
signature: function init_fvm(KS)

Initialize cell and face variables

[docstring: extract_sol (example/gas/sod_from_scratch.jl, line 339)]
signature: function extract_sol(ps, ctr)

Extract solution for visualization
