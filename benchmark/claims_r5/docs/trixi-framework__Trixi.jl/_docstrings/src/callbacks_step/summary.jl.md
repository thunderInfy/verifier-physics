# Docstrings from src/callbacks_step/summary.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: SummaryCallback (src/callbacks_step/summary.jl, line 18)]
signature: function SummaryCallback(reset_threads = true)

    SummaryCallback()

Create and return a callback that prints a human-readable summary of the simulation setup at the
beginning of a simulation and then resets the timer. At the end of the simulation the final timer
values are shown. When the returned callback is executed directly, the current timer values are shown.

[docstring: set_timer_bars! (src/callbacks_step/summary.jl, line 296)]
signature: function set_timer_bars!(toggle::Bool; force = true)

    Trixi.set_timer_bars!(toggle::Bool; force = true)

Toggle whether the timer output of the [`SummaryCallback`](@ref) shows bars
visualizing the fraction of time and allocations spent in each section.
By default, the bars are disabled since they require a rather wide terminal.

This preference requires TimerOutputs.jl v1 or newer; with older versions of
TimerOutputs.jl, no bars are printed regardless of this preference.
