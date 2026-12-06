# Docstrings from src/ConvergenceMonitors/cutting_criterions.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: set_convergence_monitor_cutting_criterion! (src/ConvergenceMonitors/cutting_criterions.jl, line 29)]
signature: function set_convergence_monitor_cutting_criterion!(config; max_nonlinear_iterations = 50, kwargs...)

    set_convergence_monitor_cutting_criterion!(config; max_nonlinear_iterations = 50, kwargs...)

Utility for setting `ConvergenceMonitorCuttingCriterion` to the simulator
config. The function also adjusts the maximum number of nonlinear iterations (to
50 by default).

[docstring: cutting_criterion (src/ConvergenceMonitors/cutting_criterions.jl, line 58)]
signature: function Jutul.cutting_criterion(cc::ConvergenceMonitorCuttingCriterion, sim, dt, forces, it, max_iter, cfg, e, step_reports, relaxation)

    Jutul.cutting_criterion(cc::ConvergenceMonitorCuttingCriterion, sim, dt, forces, it, max_iter, cfg, e, step_reports, relaxation)

Cutting ctriterion based on monitoring convergence. The function computes the
contraction factor from the distance to convergence (in a user-defined metric)
between consecutive iterates. The function also computes the target contraction
factor under the assumption that the iterates follow a geometric series, and
checks if the iterates are oscillating. Based on this, the iterate is classified
as "good", "ok", or "bad", and a counter for number of violations is updated
accordingly (+1 for "bad", -1 for "good"). The timestep is aborted if the number
of violations exceeds a user-defined limit.

[docstring: reset! (src/ConvergenceMonitors/cutting_criterions.jl, line 130)]
signature: function reset!(cc::ConvergenceMonitorCuttingCriterion, template, max_iter)

    reset!(cc::ConvergenceMonitorCuttingCriterion, template, max_iter)

Utility for resetting convergence monitor cutting criterion.

[docstring: make_report (src/ConvergenceMonitors/cutting_criterions.jl, line 159)]
signature: function make_report(θ, θ_target, oscillation, status)

    make_report(θ, θ_target, oscillation, status)

Utility for generating a report from the convergence monitor.

[docstring: print_convergence_status (src/ConvergenceMonitors/cutting_criterions.jl, line 175)]
signature: function print_convergence_status(cc::ConvergenceMonitorCuttingCriterion, it, it0)

    print_convergence_status(cc::ConvergenceMonitorCuttingCriterion, it, it0)

Utility for printing the status of the convergence monitor.
