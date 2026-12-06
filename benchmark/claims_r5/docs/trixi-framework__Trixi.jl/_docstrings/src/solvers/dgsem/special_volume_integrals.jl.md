# Docstrings from src/solvers/dgsem/special_volume_integrals.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: VolumeIntegralEntropyCorrection (src/solvers/dgsem/special_volume_integrals.jl, line 86)]
signature: const VolumeIntegralEntropyCorrection

    VolumeIntegralEntropyCorrection(indicator,
                                    volume_integral_default,
                                    volume_integral_entropy_stable)

Entropy correction volume integral type for DG methods using a convex blending of
a `volume_integral_default` (for example, [`VolumeIntegralWeakForm`](@ref)) and
`volume_integral_entropy_stable` (for example, [`VolumeIntegralPureLGLFiniteVolume`](@ref)
with an entropy stable finite volume flux).

This is intended to be used with [`IndicatorEntropyCorrection`](@ref), which determines the
amount of blending based on the violation of a cell entropy equality by the volume integral.

The parameter `scaling ≥ 1` in [`IndicatorEntropyCorrection`](@ref) scales the DG-FV blending
parameter ``\\alpha``(see the [tutorial on shock-capturing](https://trixi-framework.github.io/TrixiDocumentation/stable/tutorials/shock_capturing/#Shock-capturing-with-flux-differencing))
by a constant, increasing the amount of the subcell FV added in (up to 1, i.e., pure subcell FV).
This can be used to add shock capturing-like behavior. Note though that ``\\alpha`` is computed
here from the entropy defect, **not** using [`IndicatorHennemannGassner`](@ref).

The use of `VolumeIntegralEntropyCorrection` requires either
`entropy_potential(u, orientation, equations)` for TreeMesh, or
`entropy_potential(u, normal_direction, equations)` for other mesh types
to be defined.
