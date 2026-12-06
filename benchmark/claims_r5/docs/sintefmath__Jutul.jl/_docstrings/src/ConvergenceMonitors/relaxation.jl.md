# Docstrings from src/ConvergenceMonitors/relaxation.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: ConvergenceMonitorRelaxation (src/ConvergenceMonitors/relaxation.jl, line 16)]
signature: function ConvergenceMonitorRelaxation(; w_min = 0.1, dw = 0.2, dw_increase = nothing, dw_decrease = nothing, w_max = 1.0)

    ConvergenceMonitorRelaxation(; w_min = 0.1, dw = 0.2, dw_increase = nothing, dw_decrease = nothing, w_max = 1.0)

Relaxation strategy based on convergence monitoring. Requires that the
 simulation has been configured with a `ConvergenceMonitorCuttingCriterion` so
that the convergence status is available in the reports. See corresponding
iplementation of `select_nonlinear_relaxation_model` below for details.

[docstring: set_convergence_monitor_relaxation! (src/ConvergenceMonitors/relaxation.jl, line 33)]
signature: function set_convergence_monitor_relaxation!(

    set_convergence_monitor_relaxation!(config; max_nonlinear_iterations = 50, convergence_monitor_args = NamedTuple(), relaxation_args...)

Utility for setting `ConvergenceMonitorRelaxation` to the simulator config. This
function also sets the a `ConvergenceMonitorCuttingCriterion` to the config --
see `set_convergence_monitor_cutting_criterion!`.

[docstring: select_nonlinear_relaxation_model (src/ConvergenceMonitors/relaxation.jl, line 60)]
signature: function Jutul.select_nonlinear_relaxation_model(model, rel_type::ConvergenceMonitorRelaxation, reports, ω)

    Jutul.select_nonlinear_relaxation_model(model, rel_type::ConvergenceMonitorRelaxation, reports, ω)

Relaxation strategy based on convergence monitoring. The relaxation factor is
decreased if the convergence status is "bad", and increased if the status is
"good", determined by contraction factors computed from distance to convergence
(in a user-defined metric) between consecutive iterates. These are computed
during the cutting criterion check and stored in the reports.
