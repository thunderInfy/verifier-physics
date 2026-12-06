# Docstrings from src/solvers/dgsem/indicators.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: IndicatorHennemannGassner (src/solvers/dgsem/indicators.jl, line 53)]
signature: struct IndicatorHennemannGassner{RealT <: Real, Variable, Cache} <: AbstractIndicator

    IndicatorHennemannGassner(equations::AbstractEquations, basis;
                              alpha_max=0.5,
                              alpha_min=0.001,
                              alpha_smooth=true,
                              variable)
    IndicatorHennemannGassner(semi::AbstractSemidiscretization;
                              alpha_max=0.5,
                              alpha_min=0.001,
                              alpha_smooth=true,
                              variable)

Indicator used for shock-capturing (when passing the `equations` and the `basis`)
or adaptive mesh refinement (AMR, when passing the `semi`).

See also [`VolumeIntegralShockCapturingHG`](@ref).

## References

- Hennemann, Rueda-Ramírez, Hindenlang, Gassner (2021)
  "A provably entropy stable subcell shock capturing approach for high order split form DG
  for the compressible Euler equations"
  [arXiv: 2008.12044](https://arxiv.org/abs/2008.12044)
  [DOI: 10.1016/j.jcp.2020.109935](https://doi.org/10.1016/j.jcp.2020.109935)

[docstring: IndicatorLöhner (src/solvers/dgsem/indicators.jl, line 204)]
signature: struct IndicatorLöhner{RealT <: Real, Variable, Cache} <: AbstractIndicator

    IndicatorLöhner (equivalent to IndicatorLoehner)

    IndicatorLöhner(equations::AbstractEquations, basis;
                    f_wave=0.2, variable)
    IndicatorLöhner(semi::AbstractSemidiscretization;
                    f_wave=0.2, variable)

AMR indicator adapted from a FEM indicator by Löhner (1987), also used in the
FLASH code as standard AMR indicator.
The indicator estimates a weighted second derivative of a specified variable locally.

When constructed to be used for AMR, pass the `semi`. Pass the `equations`,
and `basis` if this indicator should be used for shock capturing.

## References

- Löhner (1987)
  "An adaptive finite element scheme for transient problems in CFD"
  [DOI: 10.1016/0045-7825(87)90098-3](https://doi.org/10.1016/0045-7825(87)90098-3)
- [https://flash.rochester.edu/site/flashcode/user_support/flash4_ug_4p62/node59.html#SECTION05163100000000000000](https://flash.rochester.edu/site/flashcode/user_support/flash4_ug_4p62/node59.html#SECTION05163100000000000000)

[docstring: IndicatorLoehner (src/solvers/dgsem/indicators.jl, line 255)]
signature: const IndicatorLoehner

    IndicatorLoehner

Same as [`IndicatorLöhner`](@ref).

[docstring: IndicatorMax (src/solvers/dgsem/indicators.jl, line 278)]
signature: struct IndicatorMax{Variable, Cache <: NamedTuple} <: AbstractIndicator

    IndicatorMax(equations::AbstractEquations, basis; variable)
    IndicatorMax(semi::AbstractSemidiscretization; variable)

A simple indicator returning the maximum of `variable` in an element.
When constructed to be used for AMR, pass the `semi`. Pass the `equations`,
and `basis` if this indicator should be used for shock capturing.

If an AMR indicator depending not only on a solution variable but also the
space and time is desired, consider using [`IndicatorNodalFunction`](@ref)
instead.

[docstring: IndicatorEntropyChange (src/solvers/dgsem/indicators.jl, line 377)]
signature: struct IndicatorEntropyChange{RealT <: Real} <:

    IndicatorEntropyChange(; maximum_entropy_increase::Real = 0.0)

This indicator checks the difference in mathematical [`entropy`](@ref) (``S``) due to the application
of a volume integral (VI) compared to the true/analytical entropy evolution
(without any dissipation inside the element).
In particular, the indicator computes
```math
\Delta S = \dot{S}_\mathrm{VI} - \dot{S}_\text{true} =
\int_{\Omega_m}
\frac{\partial S}{\partial \boldsymbol{u}} \cdot \dot{\boldsymbol u}_\mathrm{VI}
\mathrm{d} \Omega_m
-
\int_{\partial \Omega_m}
\boldsymbol{\psi} \cdot \hat{\boldsymbol{n}}
\mathrm{d} \partial \Omega_m
```
for the currently processed element/cell ``m``.
Here, ``\dot{\boldsymbol u}_\mathrm{VI}`` is the change in the DG right-hand-side due to the volume integral only.
``\dot{S}_\text{true}`` is the true entropy evolution, which can be computed from the
entropy potential ``\boldsymbol{\psi}`` (see also [`entropy_potential`](@ref)).

This is discussed in more detail in
- Chen, Shu (2017)
  "Entropy stable high order discontinuous Galerkin methods with suitable quadrature rules for hyperbolic conservation laws"
  [DOI: 10.1016/j.jcp.2017.05.025](https://doi.org/10.1016/j.jcp.2017.05.025)
- Lin, Chan (2024)
  "High order entropy stable discontinuous Galerkin spectral element methods through subcell limiting"
  [arXiv: 2306.12663](https://arxiv.org/abs/2306.12663)
  [DOI: 10.1016/j.jcp.2023.112677](https://doi.org/10.1016/j.jcp.2023.112677)

For ``\Delta S < \sigma \leq 0`` with ``\sigma`` being set to `maximum_entropy_increase`,
the e.g. [`VolumeIntegralWeakForm`](@ref) is more entropy-diffusive than the true entropy change
(which could be recovered with the [`VolumeIntegralFluxDifferencing`](@ref) and an
entropy-conservative flux such as [`flux_ranocha`](@ref), for instance).

If ``\sigma > 0`` is set, i.e., `maximum_entropy_increase > 0`, the indicator allows for
limited entropy increase, thereby allowing to use e.g. the cheaper weak-form volume integral
even in slightly entropy-producing situations to reduce computational cost.

Supposed to be used in conjunction with [`VolumeIntegralAdaptive`](@ref) which then selects
a volume integral for every cell/element ``m``.

The logic behind this indicator is similar to the "companion" scheme
approach proposed in Chapter 5 of

- Carpenter, Fisher, Nielsen, and Frankel (2014)
  "Entropy Stable Spectral Collocation Schemes for the Navier-Stokes Equations: Discontinuous Interfaces"
  [DOI: 10.1137/130932193](https://doi.org/10.1137/130932193)

Here, we thus equip e.g. the flux-differencing volume integral with a "companion" weak-form
volume integral.
However, usage of the entropy potential allows for comparison with the true entropy change.

!!! note
    This indicator is **not implemented as an AMR indicator**, i.e., it is **not
    possible** to employ this as the `indicator` in [`ControllerThreeLevel`](@ref),
    for instance.

[docstring: IndicatorEntropyCorrection (src/solvers/dgsem/indicators.jl, line 433)]
signature: struct IndicatorEntropyCorrection{Cache, ScalingT} <: AbstractIndicator

    IndicatorEntropyCorrection(equations::AbstractEquations, basis;
                               scaling=true)

Indicator used for entropy correction using subcell FV schemes, where the
blending is determined so that the volume integral entropy production is the
same or more than that of an entropy-conservative (EC) scheme.

This is intended to guide the convex blending of a `volume_integral_default`
(for example, [`VolumeIntegralWeakForm`](@ref)) and `volume_integral_stabilized`
(for example, [`VolumeIntegralPureLGLFiniteVolume`](@ref) with an entropy stable
finite volume flux).

The parameter `scaling ≥ 1` in [`IndicatorEntropyCorrection`](@ref) scales the DG-FV blending
parameter ``\\alpha``(see the [tutorial on shock-capturing](https://trixi-framework.github.io/TrixiDocumentation/stable/tutorials/shock_capturing/#Shock-capturing-with-flux-differencing))
by a constant, increasing the amount of the subcell FV added in (up to 1, i.e., pure subcell FV).
This can be used to add shock capturing-like behavior. Note though that ``\\alpha`` is computed
here from the entropy defect, **not** using [`IndicatorHennemannGassner`](@ref).

The use of `IndicatorEntropyCorrection` requires either
`entropy_potential(u, orientation, equations)` for TreeMesh, or
`entropy_potential(u, normal_direction, equations)` for other mesh types
to be defined.

[docstring: IndicatorEntropyCorrectionShockCapturingCombined (src/solvers/dgsem/indicators.jl, line 496)]
signature: struct IndicatorEntropyCorrectionShockCapturingCombined{IndicatorEC, IndicatorSC} <:

    IndicatorEntropyCorrectionShockCapturingCombined(; indicator_shock_capturing,
                                                       indicator_entropy_correction)

Indicator used for entropy correction using subcell FV schemes, where the blending
is taken to be the maximum between a blending determined by shock capturing
(`indicator_shock_capturing`) and a blending determined so that the volume integral
entropy production is the same or more than that of an EC scheme (`indicator_entropy_correction`).

This is intended to guide the convex blending of a `volume_integral_default` (for
example, [`VolumeIntegralWeakForm`](@ref)) and `volume_integral_stabilized` (for
example, [`VolumeIntegralPureLGLFiniteVolume`](@ref) with an entropy stable finite
volume flux).

The use of `IndicatorEntropyCorrectionShockCapturingCombined` requires either
`entropy_potential(u, orientation, equations)` for TreeMesh, or
`entropy_potential(u, normal_direction, equations)` for other mesh types
to be defined.

[docstring: IndicatorNodalFunction (src/solvers/dgsem/indicators.jl, line 543)]
signature: struct IndicatorNodalFunction{F, Cache} <: AbstractIndicator

    IndicatorNodalFunction(f)

Create an AMR indicator from a solution, space and time dependent indicator function `f(u, x, t)`.
The function `f` is evaluated at the nodal points. The maximum of `f` over all nodes in each element is used as indicator for the element.
The function can be solution independent allowing for user-defined mesh refinement/coarsening varying in space and time, similar to the `refinement_patches` keyword for the [`TreeMesh`](@ref).

If the function `f` depends only on the solution, you can also use the [`IndicatorMax`](@ref) instead.
