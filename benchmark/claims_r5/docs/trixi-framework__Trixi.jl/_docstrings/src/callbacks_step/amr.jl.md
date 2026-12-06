# Docstrings from src/callbacks_step/amr.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: AMRCallback (src/callbacks_step/amr.jl, line 22)]
signature: struct AMRCallback{Controller, Adaptor, Cache, Limiter}

    AMRCallback(semi, controller [,adaptor=AdaptorAMR(semi)];
                interval,
                adapt_initial_condition=true,
                adapt_initial_condition_only_refine=true,
                dynamic_load_balancing=true,
                limiter! = nothing)

Performs adaptive mesh refinement (AMR) every `interval` time steps for a given semidiscretization
`semi` using the chosen `controller`.
If specified, a `limiter!` (currently only available option is the
[`PositivityPreservingLimiterZhangShu`](@ref)) is applied to the solution after refinement
and coarsening.

[docstring: uses_amr (src/callbacks_step/amr.jl, line 129)]
signature: uses_amr(cb)

    uses_amr(callback)

Checks whether the provided callback or `CallbackSet` is an [`AMRCallback`](@ref)
or contains one.

[docstring: break (src/callbacks_step/amr.jl, line 166)]
signature: break

Consider adjusting thresholds or setting `adapt_initial_condition_only_refine`.

[docstring: ControllerThreeLevel (src/callbacks_step/amr.jl, line 987)]
signature: struct ControllerThreeLevel{RealT <: Real, Indicator, Cache} <: AbstractController

    ControllerThreeLevel(semi, indicator; base_level=1,
                                          med_level=base_level, med_threshold=0.0,
                                          max_level=base_level, max_threshold=1.0)

An AMR controller based on three levels (in descending order of precedence):
- set the target level to `max_level` if `indicator > max_threshold`
- set the target level to `med_level` if `indicator > med_threshold`;
  if `med_level < 0`, set the target level to the current level
- set the target level to `base_level` otherwise

[docstring: ControllerThreeLevelCombined (src/callbacks_step/amr.jl, line 1178)]
signature: struct ControllerThreeLevelCombined{RealT <: Real, IndicatorPrimary, IndicatorSecondary,

    ControllerThreeLevelCombined(semi, indicator_primary, indicator_secondary;
                                 base_level=1,
                                 med_level=base_level, med_threshold=0.0,
                                 max_level=base_level, max_threshold=1.0,
                                 max_threshold_secondary=1.0)

An AMR controller based on three levels (in descending order of precedence):
- set the target level to `max_level` if `indicator_primary > max_threshold`
- set the target level to `med_level` if `indicator_primary > med_threshold`;
  if `med_level < 0`, set the target level to the current level
- set the target level to `base_level` otherwise
If `indicator_secondary >= max_threshold_secondary`,
set the target level to `max_level`.
