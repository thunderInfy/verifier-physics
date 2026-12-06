# Docstrings from src/Solvers/Solvers_6_potential_flow.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: potential_flow! (src/Solvers/Solvers_6_potential_flow.jl, line 25)]
signature: function potential_flow!(

    potential_flow!(model, config; ncorrectors=0, pref=nothing, time=0, petsc_options="", from_rest=true)

Set the velocity to a divergence-free potential-flow field. With `from_rest=true` (default) the
internal velocity is first set to zero, so the face flux to be corrected comes from the velocity
boundary conditions only; with `from_rest=false` the current velocity field is projected. A
nonzero initial field that is not a discrete gradient (a uniform field on a non-orthogonal mesh,
for instance) keeps a solenoidal part after the projection, which shows up as spurious
circulation, notably in enclosed or near-stagnant regions. Velocity-potential
boundary conditions are inferred from pressure: fixed pressure becomes fixed
zero potential, periodic patches remain periodic, and other patches use zero
normal gradient.

The corrected face-volume flux is returned with the residual of the last potential solve, taken
before that solve.
