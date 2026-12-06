# Docstrings from src/time_integration/methods_SSP.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: SimpleSSPRK33 (src/time_integration/methods_SSP.jl, line 23)]
signature: struct SimpleSSPRK33{StageCallbacks} <: SimpleAlgorithmSSP

    SimpleSSPRK33(; stage_callbacks=())

The third-order SSP Runge-Kutta method of Shu and Osher.

## References

- Shu, Osher (1988)
  "Efficient Implementation of Essentially Non-oscillatory Shock-Capturing Schemes" (Eq. 2.18)
  [DOI: 10.1016/0021-9991(88)90177-5](https://doi.org/10.1016/0021-9991(88)90177-5)

[docstring: add_tstop! (src/time_integration/methods_SSP.jl, line 107)]
signature: function add_tstop!(integrator::SimpleIntegratorSSP, t)

    add_tstop!(integrator::SimpleIntegratorSSP, t)
Add a time stop during the time integration process.
This function is called after the periodic SaveSolutionCallback to specify the next stop to save the solution.

[docstring: modify_dt_for_tstops! (src/time_integration/methods_SSP.jl, line 245)]
signature: function modify_dt_for_tstops!(integrator::SimpleIntegratorSSP)

    modify_dt_for_tstops!(integrator::SimpleIntegratorSSP)
Modify the time-step size to match the time stops specified in integrator.opts.tstops.
To avoid adding OrdinaryDiffEq to Trixi's dependencies, this routine is a copy of
https://github.com/SciML/OrdinaryDiffEq.jl/blob/d76335281c540ee5a6d1bd8bb634713e004f62ee/src/integrators/integrator_utils.jl#L38-L54
