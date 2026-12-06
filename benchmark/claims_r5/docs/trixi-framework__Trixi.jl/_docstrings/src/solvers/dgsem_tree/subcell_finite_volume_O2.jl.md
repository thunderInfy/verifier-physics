# Docstrings from src/solvers/dgsem_tree/subcell_finite_volume_O2.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: reconstruction_constant (src/solvers/dgsem_tree/subcell_finite_volume_O2.jl, line 12)]
signature: @inline function reconstruction_constant(u_ll, u_lr, u_rl, u_rr,

    reconstruction_constant(u_ll, u_lr, u_rl, u_rr,
                            sc_interface_coords,
                            node_index, limiter, dg)

Returns the constant "reconstructed" values `u_lr, u_rl` at the interface `sc_interface_coords[node_index - 1]`.
Supposed to be used in conjunction with [`VolumeIntegralPureLGLFiniteVolumeO2`](@ref).
Formally first order accurate.
If a first-order finite volume scheme is desired, [`VolumeIntegralPureLGLFiniteVolume`](@ref) is an
equivalent, but more efficient choice.

[docstring: reconstruction_O2_full (src/solvers/dgsem_tree/subcell_finite_volume_O2.jl, line 85)]
signature: @inline function reconstruction_O2_full(u_ll, u_lr, u_rl, u_rr,

    reconstruction_O2_full(u_ll, u_lr, u_rl, u_rr,
                           sc_interface_coords, node_index,
                           limiter, dg::DGSEM)

Returns the reconstructed values `u_lr, u_rl` at the interface `sc_interface_coords[node_index - 1]`.
Computes limited (linear) slopes on the subcells for a DGSEM element.
Supposed to be used in conjunction with [`VolumeIntegralPureLGLFiniteVolumeO2`](@ref).

The supplied `limiter` governs the choice of slopes given the nodal values
`u_ll`, `u_lr`, `u_rl`, and `u_rr` at the (Gauss-Lobatto Legendre) nodes.

**Symmetric** total-Variation-Diminishing (TVD) choices for the limiter are
    1) [`minmod`](@ref)
    2) [`monotonized_central`](@ref)
    3) [`superbee`](@ref)
    4) [`vanleer`](@ref)
    5) [`koren_symmetric`](@ref)
**Asymmetric** TVD limiters are also available, e.g.,
    1) [`koren`](@ref) for positive (right-going) velocities
    2) [`koren_flipped`](@ref) for negative (left-going) velocities

The reconstructed slopes are for `reconstruction_O2_full` not limited at the cell boundaries.
Formally second order accurate when used without a limiter, i.e., `limiter = `[`central_slope`](@ref).
This approach corresponds to equation (79) described in
- Rueda-Ramírez, Hennemann, Hindenlang, Winters, & Gassner (2021).
  "An entropy stable nodal discontinuous Galerkin method for the resistive MHD equations.
   Part II: Subcell finite volume shock capturing"
  [arXiv: 2012.12040](https://arxiv.org/abs/2012.12040)
  [JCP: 2021.110580](https://doi.org/10.1016/j.jcp.2021.110580)

[docstring: reconstruction_O2_inner (src/solvers/dgsem_tree/subcell_finite_volume_O2.jl, line 150)]
signature: @inline function reconstruction_O2_inner(u_ll, u_lr, u_rl, u_rr,

    reconstruction_O2_inner(u_ll, u_lr, u_rl, u_rr,
                            sc_interface_coords, node_index,
                            limiter, dg::DGSEM)

Returns the reconstructed values `u_lr, u_rl` at the interface `sc_interface_coords[node_index - 1]`.
Computes limited (linear) slopes on the *inner* subcells for a DGSEM element.
Supposed to be used in conjunction with [`VolumeIntegralPureLGLFiniteVolumeO2`](@ref).

The supplied `limiter` governs the choice of slopes given the nodal values
`u_ll`, `u_lr`, `u_rl`, and `u_rr` at the (Gauss-Lobatto Legendre) nodes.

**Symmetric** total-Variation-Diminishing (TVD) choices for the limiter are
    1) [`minmod`](@ref)
    2) [`monotonized_central`](@ref)
    3) [`superbee`](@ref)
    4) [`vanleer`](@ref)
    5) [`koren_symmetric`](@ref)
**Asymmetric** limiters are also available, e.g.,
    1) [`koren`](@ref) for dominantly positive velocities
    2) [`koren_flipped`](@ref) for dominantly negative velocities

For the outer, i.e., boundary subcells, constant values are used, i.e, no reconstruction.
This reduces the order of the scheme below 2.
This approach corresponds to equation (78) described in
- Rueda-Ramírez, Hennemann, Hindenlang, Winters, & Gassner (2021).
  "An entropy stable nodal discontinuous Galerkin method for the resistive MHD equations.
   Part II: Subcell finite volume shock capturing"
  [arXiv: 2012.12040](https://arxiv.org/abs/2012.12040)
  [JCP: 2021.110580](https://doi.org/10.1016/j.jcp.2021.110580)

[docstring: central_slope (src/solvers/dgsem_tree/subcell_finite_volume_O2.jl, line 193)]
signature: @inline function central_slope(sl, sr)

    central_slope(sl, sr)

Central, non-TVD reconstruction given left and right slopes `sl` and `sr`.
Gives formally full order of accuracy at the expense of sacrificed nonlinear stability.
Similar in spirit to [`flux_central`](@ref).

[docstring: minmod (src/solvers/dgsem_tree/subcell_finite_volume_O2.jl, line 208)]
signature: @inline function minmod(sl, sr)

    minmod(sl, sr)

Classic minmod limiter function for a TVD reconstruction given left and right slopes `sl` and `sr`.
There are many different ways how the minmod limiter can be implemented.
For reference, see for instance Eq. (6.27) in

- Randall J. LeVeque (2002)
  Finite Volume Methods for Hyperbolic Problems
  [DOI: 10.1017/CBO9780511791253](https://doi.org/10.1017/CBO9780511791253)

[docstring: monotonized_central (src/solvers/dgsem_tree/subcell_finite_volume_O2.jl, line 223)]
signature: @inline function monotonized_central(sl, sr)

    monotonized_central(sl, sr)

Monotonized central limiter function for a TVD reconstruction given left and right slopes `sl` and `sr`.
There are many different ways how the monotonized central limiter can be implemented.
For reference, see for instance Eq. (6.29) in

- Randall J. LeVeque (2002)
  Finite Volume Methods for Hyperbolic Problems
  [DOI: 10.1017/CBO9780511791253](https://doi.org/10.1017/CBO9780511791253)

[docstring: superbee (src/solvers/dgsem_tree/subcell_finite_volume_O2.jl, line 239)]
signature: @inline function superbee(sl, sr)

    superbee(sl, sr)

Superbee limiter function for a TVD reconstruction given left and right slopes `sl` and `sr`.
There are many different ways how the superbee limiter can be implemented.
For reference, see for instance Eq. (6.28) in

- Randall J. LeVeque (2002)
  Finite Volume Methods for Hyperbolic Problems
  [DOI: 10.1017/CBO9780511791253](https://doi.org/10.1017/CBO9780511791253)

[docstring: vanleer (src/solvers/dgsem_tree/subcell_finite_volume_O2.jl, line 253)]
signature: @inline function vanleer(sl, sr)

    vanleer(sl, sr)

Symmetric limiter by van Leer.
See for reference page 70 in

- Siddhartha Mishra, Ulrik Skre Fjordholm and Rémi Abgrall
  Numerical methods for conservation laws and related equations.
  [Link](https://metaphor.ethz.ch/x/2019/hs/401-4671-00L/literature/mishra_hyperbolic_pdes.pdf)

[docstring: koren (src/solvers/dgsem_tree/subcell_finite_volume_O2.jl, line 281)]
signature: @inline function koren(sl, sr)

    koren(sl, sr)

**Asymmetric** limiter by Barry Koren, originally proposed in Chapter 5.2.2. of

- B. Koren (1993)
  A robust upwind discretization method for advection, diffusion and source terms.
  In: C.B. Vreugdenhil, B. Koren (eds): Numerical Methods for Advection-Diffusion Problems.
  Notes on Numerical Fluid Mechanics, Vol 15. Braunschweig/Wiesbaden.
  [URL](https://ir.cwi.nl/pub/2269/2269D.pdf)

A version in left/right slopes `sl, sr` is given by equations (14) and (15) in
- P. Jenny (2020)
  Time adaptive conservative finite volume method.
  [DOI: 10.1016/j.jcp.2019.109067](https://doi.org/10.1016/j.jcp.2019.109067)

This limiter is biased for positive (right-going) velocities.
For the flipped version, which is biased for negative (left-going) velocities,
see [`koren_flipped`](@ref).

[docstring: koren_flipped (src/solvers/dgsem_tree/subcell_finite_volume_O2.jl, line 291)]
signature: @inline function koren_flipped(sl, sr)

    koren_flipped(sl, sr)

**Asymmetric** limiter by Barry Koren, flipped version biased for negative (left-going) velocities.
See [`koren`](@ref) for references.

[docstring: koren_symmetric (src/solvers/dgsem_tree/subcell_finite_volume_O2.jl, line 301)]
signature: @inline function koren_symmetric(sl, sr)

    koren_symmetric(sl, sr)

**Symmetric** version of the [`koren`](@ref) limiter by Barry Koren.
Puts equal weight on left and right slopes.
