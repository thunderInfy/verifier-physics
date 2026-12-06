# Miscellaneous

## Additional grid methods
[code block removed]


## Output (re)direction
[docstring: log_output! (src/vfvm_logging_exceptions.jl, line 62)]
signature: log_output!()

    log_output!()

Write all subsequent output of the VoronoiFVM package to screen via Julia's 
logging methods (using @info or @warn).


This behavior can be changed via [`print_output!`](@ref).

For fine-tuning  solver output, see the `verbose` flag in [`SolverControl`](@ref).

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


## Exception types
[docstring: AssemblyError (src/vfvm_logging_exceptions.jl, line 13)]
signature: struct AssemblyError <: Exception end

$(TYPEDEF)

Exception thrown if error occurred during assembly (e.g. domain error)

[docstring: ConvergenceError (src/vfvm_logging_exceptions.jl, line 6)]
signature: struct ConvergenceError <: Exception end

$(TYPEDEF)

Exception thrown if Newton's method convergence fails.

[docstring: EmbeddingError (src/vfvm_logging_exceptions.jl, line 27)]
signature: struct EmbeddingError <: Exception

$(TYPEDEF)

Exception thrown if embedding fails

[docstring: LinearSolverError (src/vfvm_logging_exceptions.jl, line 20)]
signature: struct LinearSolverError <: Exception end

$(TYPEDEF)

Exception thrown if error occurred during factorization.
