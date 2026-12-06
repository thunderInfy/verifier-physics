# Docstrings from src/callbacks_step/save_solution.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: SaveSolutionCallback (src/callbacks_step/save_solution.jl, line 57)]
signature: struct SaveSolutionCallback{IntervalType, SolutionVariablesType}

    SaveSolutionCallback(; interval::Integer=0,
                           dt=nothing,
                           save_initial_solution=true,
                           save_final_solution=true,
                           output_directory="out",
                           solution_variables=cons2prim,
                           extra_node_variables=())

Save the current numerical solution in regular intervals. Either pass `interval` to save
every `interval` time steps or pass `dt` to save in intervals of `dt` in terms
of integration time by adding additional (shortened) time steps where necessary (note that this may change the solution).
`solution_variables` can be any callable that converts the conservative variables
at a single point to a set of solution variables. The first parameter passed
to `solution_variables` will be the set of conservative variables
and the second parameter is the equation struct.
For equations with auxiliary variables (see [`nauxvariables`](@ref)),
the auxiliary variables are passed as the second parameter
and the equation struct as the third.

Additional nodal variables such as vorticity or the Mach number can be saved by passing a tuple of symbols
to `extra_node_variables`, e.g., `extra_node_variables = (:vorticity, :mach)`.
In that case the function `get_node_variable` must be defined for each symbol in the tuple.
The expected signature of the function for (purely) hyperbolic equations is:
[code block removed]
and must return an array of dimension
`(ntuple(_ -> n_nodes, ndims(mesh))..., n_elements)`.

For purely parabolic equations, `cache_parabolic` must be added:
[code block removed]

For hyperbolic-parabolic equations, `equations_parabolic` and `cache_parabolic` must be
added:
[code block removed]
