# Docstrings from src/vfvm_logging_exceptions.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: ConvergenceError (src/vfvm_logging_exceptions.jl, line 6)]
signature: struct ConvergenceError <: Exception end

$(TYPEDEF)

Exception thrown if Newton's method convergence fails.

[docstring: AssemblyError (src/vfvm_logging_exceptions.jl, line 13)]
signature: struct AssemblyError <: Exception end

$(TYPEDEF)

Exception thrown if error occurred during assembly (e.g. domain error)

[docstring: LinearSolverError (src/vfvm_logging_exceptions.jl, line 20)]
signature: struct LinearSolverError <: Exception end

$(TYPEDEF)

Exception thrown if error occurred during factorization.

[docstring: EmbeddingError (src/vfvm_logging_exceptions.jl, line 27)]
signature: struct EmbeddingError <: Exception

$(TYPEDEF)

Exception thrown if embedding fails

[docstring: print_output! (src/vfvm_logging_exceptions.jl, line 48)]
signature: print_output!()

    print_output!()

Write all subsequent output of the VoronoiFVM package to screen via println().

This is the default.

If enabled in Pluto notebooks, the output is directed to the terminal  widget
below a pluto cell. Warnings in addition are sent via logging in order to not
miss them.

This behavior can be changed via [`log_output!`](@ref).

For fine-tuning  solver output, see the `verbose` flag in [`SolverControl`](@ref).

[docstring: log_output! (src/vfvm_logging_exceptions.jl, line 62)]
signature: log_output!()

    log_output!()

Write all subsequent output of the VoronoiFVM package to screen via Julia's 
logging methods (using @info or @warn).


This behavior can be changed via [`print_output!`](@ref).

For fine-tuning  solver output, see the `verbose` flag in [`SolverControl`](@ref).

[docstring: _warn (src/vfvm_logging_exceptions.jl, line 71)]
signature: function _warn(str)

    _warn(str)

Warning output, either via @warn or via println.
In Pluto notebooks, @warn is always used.

[docstring: _info (src/vfvm_logging_exceptions.jl, line 89)]
signature: function _info(str)

    _info(str)

Info output, either via @info or via println.

[docstring: _warn (src/vfvm_logging_exceptions.jl, line 104)]
signature: function _warn(err, backtrace)

      _warn(error, backtrace)
Print error when catching exceptions
