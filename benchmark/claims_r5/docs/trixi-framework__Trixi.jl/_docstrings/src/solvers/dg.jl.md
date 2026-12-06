# Docstrings from src/solvers/dg.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: VolumeIntegralStrongForm (src/solvers/dg.jl, line 326)]
signature: struct VolumeIntegralStrongForm <: AbstractVolumeIntegral end

    VolumeIntegralStrongForm()

The classical strong form volume integral type for FD/DG methods.

[docstring: VolumeIntegralWeakForm (src/solvers/dg.jl, line 350)]
signature: struct VolumeIntegralWeakForm <: AbstractVolumeIntegral end

    VolumeIntegralWeakForm()

The classical weak form volume integral type for DG methods as explained in
standard textbooks.

## References

- Kopriva (2009)
  Implementing Spectral Methods for Partial Differential Equations:
  Algorithms for Scientists and Engineers
  [DOI: 10.1007/978-90-481-2261-5](https://doi.org/10.1007/978-90-481-2261-5)
- Hesthaven, Warburton (2007)
  Nodal Discontinuous Galerkin Methods: Algorithms, Analysis, and
  Applications
  [DOI: 10.1007/978-0-387-72067-8](https://doi.org/10.1007/978-0-387-72067-8)

`VolumeIntegralWeakForm()` is only implemented for conserved terms as
non-conservative terms should always be discretized in conjunction with a flux-splitting scheme,
see [`VolumeIntegralFluxDifferencing`](@ref).
This treatment is required to achieve, e.g., entropy-stability or well-balancedness.

[docstring: VolumeIntegralFluxDifferencing (src/solvers/dg.jl, line 378)]
signature: struct VolumeIntegralFluxDifferencing{VolumeFlux} <: AbstractVolumeIntegral

    VolumeIntegralFluxDifferencing(volume_flux)
    VolumeIntegralFluxDifferencing(; volume_flux = flux_central)

Volume integral type for DG methods based on SBP operators and flux differencing
using a symmetric two-point `volume_flux`. This `volume_flux` needs to satisfy
the interface of numerical fluxes in Trixi.jl.

## References

- LeFloch, Mercier, Rohde (2002)
  Fully Discrete, Entropy Conservative Schemes of Arbitrary Order
  [DOI: 10.1137/S003614290240069X](https://doi.org/10.1137/S003614290240069X)
- Fisher, Carpenter (2013)
  High-order entropy stable finite difference schemes for nonlinear
  conservation laws: Finite domains
  [DOI: 10.1016/j.jcp.2013.06.014](https://doi.org/10.1016/j.jcp.2013.06.014)
- Hendrik Ranocha (2018)
  Comparison of Some Entropy Conservative Numerical Fluxes for the Euler Equations
  [arXiv: 1701.02264](https://arxiv.org/abs/1701.02264)
  [DOI: 10.1007/s10915-017-0618-1](https://doi.org/10.1007/s10915-017-0618-1)
- Chen, Shu (2017)
  Entropy stable high order discontinuous Galerkin methods with suitable
  quadrature rules for hyperbolic conservation laws
  [DOI: 10.1016/j.jcp.2017.05.025](https://doi.org/10.1016/j.jcp.2017.05.025)

[docstring: VolumeIntegralShockCapturingHG (src/solvers/dg.jl, line 469)]
signature: function VolumeIntegralShockCapturingHG(indicator;

    VolumeIntegralShockCapturingHG(indicator;
                                   volume_flux_dg=flux_central,
                                   volume_flux_fv=flux_lax_friedrichs)

Shock-capturing volume integral type for DG methods using a convex blending of
the **first-order** finite volume method with numerical flux `volume_flux_fv` and the
[`VolumeIntegralFluxDifferencing`](@ref) with volume flux `volume_flux_dg`.
The amount of blending is determined by the `indicator`, e.g.,
[`IndicatorHennemannGassner`](@ref).

## References

- Hennemann, Rueda-Ramírez, Hindenlang, Gassner (2021)
  "A provably entropy stable subcell shock capturing approach for high order split form DG
  for the compressible Euler equations"
  [arXiv: 2008.12044](https://arxiv.org/abs/2008.12044)
  [DOI: 10.1016/j.jcp.2020.109935](https://doi.org/10.1016/j.jcp.2020.109935)

[docstring: VolumeIntegralShockCapturingRRG (src/solvers/dg.jl, line 527)]
signature: function VolumeIntegralShockCapturingRRG(basis, indicator;

    VolumeIntegralShockCapturingRRG(basis, indicator;
                                    volume_flux_dg=flux_central,
                                    volume_flux_fv=flux_lax_friedrichs,
                                    slope_limiter=minmod,
                                    cons2recon=cons2prim,
                                    recon2cons=prim2cons)

Shock-capturing volume integral type for DG methods using a convex blending of
a **second-order** finite volume method with numerical flux `volume_flux_fv` and
slope limiter `slope_limiter` and the
[`VolumeIntegralFluxDifferencing`](@ref) with volume flux `volume_flux_dg`.
The amount of blending is determined by the `indicator`, e.g.,
[`IndicatorHennemannGassner`](@ref).

**Symmetric** total-Variation-Diminishing (TVD) choices for the `slope_limiter` are
    1) [`minmod`](@ref)
    2) [`monotonized_central`](@ref)
    3) [`superbee`](@ref)
    4) [`vanleer`](@ref)
    5) [`koren_symmetric`](@ref)
**Asymmetric** TVD limiters are also available, e.g.,
    1) [`koren`](@ref) for positive (right-going) velocities
    2) [`koren_flipped`](@ref) for negative (left-going) velocities

The reconstruction is performed in reconstruction variables, which default to the primitive variables.
Other choices are possible, e.g., thermodynamic variables, see [`cons2thermo`](@ref) and [`thermo2cons`](@ref)
for [`NonIdealCompressibleEulerEquations1D`](@ref) and [`NonIdealCompressibleEulerEquations2D`](@ref).

!!! note "Conservative Systems only"
    Currently only implemented for systems in conservative form, i.e.,
    `have_nonconservative_terms(equations) = False()`

## References

See especially Section 3.2, Section 4, and Appendix D of the paper

- Rueda-Ramírez, Hennemann, Hindenlang, Winters, & Gassner (2021).
  "An entropy stable nodal discontinuous Galerkin method for the resistive MHD equations.
   Part II: Subcell finite volume shock capturing"
  [arXiv: 2012.12040](https://arxiv.org/abs/2012.12040)
  [JCP: 2021.110580](https://doi.org/10.1016/j.jcp.2021.110580)

[docstring: VolumeIntegralShockCapturingHGType (src/solvers/dg.jl, line 587)]
signature: function VolumeIntegralShockCapturingHGType(indicator;

    VolumeIntegralShockCapturingHGType(indicator;
                                       volume_integral_default,
                                       volume_integral_blend_high_order,
                                       volume_integral_blend_low_order)

Generalized Hennemann-Gassner a-priori shock-capturing volume integral for DG methods.
Works naturally with the a-priori [`IndicatorHennemannGassner`](@ref) `indicator`.

In the non-stabilized region, `volume_integral_default` is used,
which is typically a high-order accurate volume integral such as [`VolumeIntegralWeakForm`](@ref)
or [`VolumeIntegralFluxDifferencing`](@ref).

The volume integral used for the DG portion in the convex blending `volume_integral_blend_high_order` is blended with
the `volume_integral_blend_low_order` to achieve shock-capturing behaviour.
This is typically a symmetric, entropy-conservative volume integral such as [`VolumeIntegralFluxDifferencing`](@ref),
but [`VolumeIntegralWeakForm`](@ref) can be used (in principle) as well.

Finally, the `volume_integral_blend_low_order` should be entropy-dissipative, for instance
[`VolumeIntegralPureLGLFiniteVolume`](@ref) or [`VolumeIntegralPureLGLFiniteVolumeO2`](@ref).

## References

- Hennemann, Rueda-Ramírez, Hindenlang, Gassner (2021)
  "A provably entropy stable subcell shock capturing approach for high order split form DG
  for the compressible Euler equations"
  [arXiv: 2008.12044](https://arxiv.org/abs/2008.12044)
  [DOI: 10.1016/j.jcp.2020.109935](https://doi.org/10.1016/j.jcp.2020.109935)

- Rueda-Ramírez, Hennemann, Hindenlang, Winters, & Gassner (2021).
  "An entropy stable nodal discontinuous Galerkin method for the resistive MHD equations.
   Part II: Subcell finite volume shock capturing"
  [arXiv: 2012.12040](https://arxiv.org/abs/2012.12040)
  [JCP: 2021.110580](https://doi.org/10.1016/j.jcp.2021.110580)

[docstring: VolumeIntegralAdaptive (src/solvers/dg.jl, line 685)]
signature: struct VolumeIntegralAdaptive{Indicator,

    VolumeIntegralAdaptive(;
                           indicator = IndicatorEntropyChange(),
                           volume_integral_default,
                           volume_integral_stabilized)

This volume integral allows for a-priori and a-posteriori style adaptation of the volume integral/term computation.

Choosing `indicator` as [`IndicatorEntropyChange`](@ref) corresponds to the a-posteriori implementation.
At every Runge-Kutta stage and for every element, the volume update is computed using
`volume_integral_default` and the element-wise `indicator` is then evaluated based on this update.
If the `indicator` deems the default volume integral unstable, the default update is discarded
and the `volume_integral_stabilized` is computed and used instead for the update.

The motivation for this volume integral are simulations, which require in some cells usage of e.g.
an entropy-conservative volume integral (i.e., [`VolumeIntegralFluxDifferencing`](@ref) with an appropriate flux)
for stability, but not everywhere in the domain.
In such cases, the `volume_integral_default` can be a cheaper volume integral such as [`VolumeIntegralWeakForm`](@ref).

For reference, see
- Doehring, Chan, Ranocha, Schlottke-Lakemper, Torrilhon, Gassner (2026)
  Volume Term Adaptivity for Discontinuous Galerkin Schemes
  [arXiv: 2603.24189](https://arxiv.org/abs/2603.24189)

especially Sections 3 and 3.1 for a detailed description of the method.

In turn, choosing `indicator` as [`IndicatorHennemannGassner`](@ref) corresponds to the a-priori implementation.
Similar to [`VolumeIntegralShockCapturingHGType`](@ref), the indicator is evaluated before any volume update is performed.
If the indicator value ``\alpha`` is zero (i.e., below ``\alpha_\text{min}``) the `volume_integral_default` is used.
Otherwise, the `volume_integral_stabilized` is used.
This kind strategy was for certain choices of the default and stabilized volume integrals already presented as the "ES-DG" scheme in
- Bilocq, Borbouse, Levaux, Terrapon, Hillewaert (2025)
  Comparison of stabilization strategies applied to scale-resolved simulations using the discontinuous Galerkin method
  [DOI: 10.1016/j.jcp.2025.114238](https://doi.org/10.1016/j.jcp.2025.114238)

!!! warning "Experimental code"
    This code is experimental and may change in any future release.

[docstring: VolumeIntegralPureLGLFiniteVolume (src/solvers/dg.jl, line 759)]
signature: struct VolumeIntegralPureLGLFiniteVolume{VolumeFluxFV} <:

    VolumeIntegralPureLGLFiniteVolume(volume_flux_fv)
    VolumeIntegralPureLGLFiniteVolume(; volume_flux_fv = flux_lax_friedrichs)

A volume integral that only uses the subcell finite volume schemes of the
[`VolumeIntegralShockCapturingHG`](@ref).

This gives a formally O(1)-accurate finite volume scheme on an LGL-type subcell
mesh (LGL = Legendre-Gauss-Lobatto).

## References

- Hennemann, Rueda-Ramírez, Hindenlang, Gassner (2021)
  "A provably entropy stable subcell shock capturing approach for high order split form DG
  for the compressible Euler equations"
  [arXiv: 2008.12044](https://arxiv.org/abs/2008.12044)
  [DOI: 10.1016/j.jcp.2020.109935](https://doi.org/10.1016/j.jcp.2020.109935)

[docstring: VolumeIntegralPureLGLFiniteVolumeO2 (src/solvers/dg.jl, line 836)]
signature: struct VolumeIntegralPureLGLFiniteVolumeO2{SubCellInterfaceCoordinates, VolumeFluxFV,

    VolumeIntegralPureLGLFiniteVolumeO2(basis;
                                        volume_flux_fv = flux_lax_friedrichs,
                                        reconstruction_mode = reconstruction_O2_full,
                                        slope_limiter = minmod,
                                        cons2recon = cons2prim,
                                        recon2cons = prim2cons)

This gives an up to  second order accurate finite volume scheme on an LGL-type subcell
mesh (LGL = Legendre-Gauss-Lobatto).
Depending on the `reconstruction_mode` and `slope_limiter`, experimental orders of convergence
between 1 and 2 can be expected in practice.
Since this is a volume integral, all reconstructions are purely cell-local, i.e.,
no neighboring elements are queried at reconstruction stage.

The interface values of the inner DG-subcells are reconstructed using the standard MUSCL-type reconstruction.
For the DG-subcells at the boundaries, two options are available:

1) The unlimited slope is used on these cells.
   This gives full second order accuracy, but also does not damp overshoots between cells.
   The `reconstruction_mode` corresponding to this is `reconstruction_O2_full`.
2) On boundary subcells, the solution is represented using a constant value, thereby falling back to formally only first order.
   The `reconstruction_mode` corresponding to this is `reconstruction_O2_inner`.
   In the reference below, this is the recommended reconstruction mode and is thus used by default.

**Symmetric** total-Variation-Diminishing (TVD) choices for the `slope_limiter` are
    1) [`minmod`](@ref)
    2) [`monotonized_central`](@ref)
    3) [`superbee`](@ref)
    4) [`vanleer`](@ref)
    5) [`koren_symmetric`](@ref)
**Asymmetric** TVD limiters are also available, e.g.,
    1) [`koren`](@ref) for positive (right-going) velocities
    2) [`koren_flipped`](@ref) for negative (left-going) velocities

The reconstruction is performed in reconstruction variables, which default to the primitive variables.
Other choices are possible, e.g., thermodynamic variables, see [`cons2thermo`](@ref) and [`thermo2cons`](@ref)
for [`NonIdealCompressibleEulerEquations1D`](@ref) and [`NonIdealCompressibleEulerEquations2D`](@ref).

!!! note "Conservative systems only"
    Currently only implemented for systems in conservative form, i.e.,
    `have_nonconservative_terms(equations) = False()`

## References

See especially Section 3.2, Section 4, and Appendix D of the paper

- Rueda-Ramírez, Hennemann, Hindenlang, Winters, & Gassner (2021).
  "An entropy stable nodal discontinuous Galerkin method for the resistive MHD equations.
   Part II: Subcell finite volume shock capturing"
  [arXiv: 2012.12040](https://arxiv.org/abs/2012.12040)
  [JCP: 2021.110580](https://doi.org/10.1016/j.jcp.2021.110580)

[docstring: VolumeIntegralSubcellLimiting (src/solvers/dg.jl, line 907)]
signature: struct VolumeIntegralSubcellLimiting{VolumeIntegralLowOrder, VolumeFluxDG, Limiter} <:

    VolumeIntegralSubcellLimiting(limiter;
                                  volume_flux_dg = flux_central,
                                  volume_flux_fv = flux_lax_friedrichs,
                                  volume_integral_low_order = VolumeIntegralPureLGLFiniteVolume(volume_flux_fv))

A subcell limiting volume integral type for DG methods based on subcell blending approaches
with a low-order FV method. The low-order method can be selected with `volume_integral_low_order`;
by default, the first-order subcell finite volume scheme [`VolumeIntegralPureLGLFiniteVolume`](@ref)
with [`FluxLaxFriedrichs`](@ref) is used, while [`VolumeIntegralPureLGLFiniteVolumeO2`](@ref) provides
a second-order alternative. Used with limiter [`SubcellLimiterIDP`](@ref).

!!! note
    Subcell limiting methods are not fully functional on non-conforming meshes. This is
    mainly because the implementation assumes that low- and high-order schemes have the same
    surface terms, which is not guaranteed for non-conforming meshes. The low-order scheme
    with a high-order mortar is not invariant domain preserving.

[docstring: VolumeIntegralUpwind (src/solvers/dg.jl, line 1069)]
signature: struct VolumeIntegralUpwind{FluxSplitting} <: AbstractVolumeIntegral

    VolumeIntegralUpwind(splitting)

Specialized volume integral for finite difference summation-by-parts (FDSBP)
solvers. Can be used together with the upwind SBP operators of Mattsson (2017)
implemented in SummationByPartsOperators.jl. The `splitting` controls the
discretization.

See also [`splitting_steger_warming`](@ref), [`splitting_lax_friedrichs`](@ref),
[`SplittingGlobalLaxFriedrichs`](@ref), [`splitting_vanleer_haenel`](@ref).

## References

- Mattsson (2017)
  Diagonal-norm upwind SBP operators
  [DOI: 10.1016/j.jcp.2017.01.042](https://doi.org/10.1016/j.jcp.2017.01.042)

[docstring: SurfaceIntegralWeakForm (src/solvers/dg.jl, line 1110)]
signature: struct SurfaceIntegralWeakForm{SurfaceFlux} <: AbstractSurfaceIntegral

    SurfaceIntegralWeakForm(surface_flux=flux_central)

The classical weak form surface integral type for DG methods as explained in standard
textbooks.

See also [`VolumeIntegralWeakForm`](@ref).

## References

- Kopriva (2009)
  Implementing Spectral Methods for Partial Differential Equations:
  Algorithms for Scientists and Engineers
  [DOI: 10.1007/978-90-481-2261-5](https://doi.org/10.1007/978-90-481-2261-5)
- Hesthaven, Warburton (2007)
  Nodal Discontinuous Galerkin Methods: Algorithms, Analysis, and
  Applications
  [DOI: 10.1007/978-0-387-72067-8](https://doi.org/10.1007/978-0-387-72067-8)

[docstring: SurfaceIntegralStrongForm (src/solvers/dg.jl, line 1136)]
signature: struct SurfaceIntegralStrongForm{SurfaceFlux} <: AbstractSurfaceIntegral

    SurfaceIntegralStrongForm(surface_flux=flux_central)

The classical strong form surface integral type for FD/DG methods.

See also [`VolumeIntegralStrongForm`](@ref).

[docstring: SurfaceIntegralUpwind (src/solvers/dg.jl, line 1168)]
signature: const SurfaceIntegralUpwind

    SurfaceIntegralUpwind(splitting)

Couple elements with upwind simultaneous approximation terms (SATs)
that use a particular flux `splitting`, e.g.,
[`splitting_steger_warming`](@ref).
This is a shortcut for `SurfaceIntegralStrongForm(FluxUpwind(splitting))`,
see [`SurfaceIntegralStrongForm`](@ref) and [`FluxUpwind`](@ref).

See also [`VolumeIntegralUpwind`](@ref).

[docstring: DG (src/solvers/dg.jl, line 1181)]
signature: struct DG{Basis, Mortar, SurfaceIntegral, VolumeIntegral}

    DG(; basis, mortar, surface_integral, volume_integral)

Create a discontinuous Galerkin method.
If [`basis isa LobattoLegendreBasis`](@ref LobattoLegendreBasis),
this creates a [`DGSEM`](@ref).

[docstring: eachnode (src/solvers/dg.jl, line 1307)]
signature: @inline eachnode(dg::DG)

    eachnode(dg::DG)

Return an iterator over the indices that specify the location in relevant data structures
for the nodes in `dg`.
In particular, not the nodes themselves are returned.

[docstring: eachelement (src/solvers/dg.jl, line 1332)]
signature: @inline eachelement(dg::DG, cache)

    eachelement(dg::DG, cache)

Return an iterator over the indices that specify the location in relevant data structures
for the elements in `cache`.
In particular, not the elements themselves are returned.

[docstring: eachinterface (src/solvers/dg.jl, line 1341)]
signature: @inline eachinterface(dg::DG, cache)

    eachinterface(dg::DG, cache)

Return an iterator over the indices that specify the location in relevant data structures
for the interfaces in `cache`.
In particular, not the interfaces themselves are returned.

[docstring: eachboundary (src/solvers/dg.jl, line 1350)]
signature: @inline eachboundary(dg::DG, cache)

    eachboundary(dg::DG, cache)

Return an iterator over the indices that specify the location in relevant data structures
for the boundaries in `cache`.
In particular, not the boundaries themselves are returned.

[docstring: eachmortar (src/solvers/dg.jl, line 1359)]
signature: @inline eachmortar(dg::DG, cache)

    eachmortar(dg::DG, cache)

Return an iterator over the indices that specify the location in relevant data structures
for the mortars in `cache`.
In particular, not the mortars themselves are returned.

[docstring: eachmpiinterface (src/solvers/dg.jl, line 1368)]
signature: @inline eachmpiinterface(dg::DG, cache)

    eachmpiinterface(dg::DG, cache)

Return an iterator over the indices that specify the location in relevant data structures
for the MPI interfaces in `cache`.
In particular, not the interfaces themselves are returned.

[docstring: eachmpimortar (src/solvers/dg.jl, line 1377)]
signature: @inline eachmpimortar(dg::DG, cache)

    eachmpimortar(dg::DG, cache)

Return an iterator over the indices that specify the location in relevant data structures
for the MPI mortars in `cache`.
In particular, not the mortars themselves are returned.

[docstring: @propagate_inbounds (src/solvers/dg.jl, line 1418)]
signature: Base.@propagate_inbounds function get_node_vars(u, equations, solver::DG, indices...)

    get_node_vars(u, equations, solver::DG, indices...)

Return the value of the variable (vector) `u` at a node inside a specific element.
The node is specified by the indices `indices...` argument which is a combination of
node index inside the element and the element index itself.
Thus, in 1D this is a two integer tuple `indices = (i, element)`,
in 2D a three integer tuple `indices = (i, j, element)`,
and in 3D a four integer tuple `indices = (i, j, k, element)`.
It is also possible to call this function without `indices` being explicitly a tuple,
i.e., `get_node_vars(u, equations, solver::DG, i, j, k, element)` is also valid.
For more details, see the documentation:
https://docs.julialang.org/en/v1/manual/functions/#Varargs-Functions
