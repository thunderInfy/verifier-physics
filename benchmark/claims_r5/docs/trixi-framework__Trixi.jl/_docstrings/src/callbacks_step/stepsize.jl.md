# Docstrings from src/callbacks_step/stepsize.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: StepsizeCallback (src/callbacks_step/stepsize.jl, line 31)]
signature: struct StepsizeCallback{CflHyperbolicType, CflParabolicType}

    StepsizeCallback(; cfl=1.0, cfl_parabolic = 0.0,
                     interval = 1)

Set the time step size according to a CFL condition with hyperbolic CFL number `cfl`
if the time integration method isn't adaptive itself.
The hyperbolic CFL number `cfl` must be either a `Real` number, corresponding to a constant
CFL number, or a function of time `t` returning a `Real` number.
The latter approach allows for variable CFL numbers that can be used to realize, e.g.,
a ramp-up of the time step.

One can additionally supply a parabolic CFL number `cfl_parabolic` to
limit the admissible timestep also respecting parabolic restrictions.
This is only applicable for semidiscretizations of type
[`SemidiscretizationHyperbolicParabolic`](@ref) and [`SemidiscretizationParabolic`](@ref).
To enable checking for parabolic timestep restrictions, provide a value greater than zero for `cfl_parabolic`.
By default, `cfl_parabolic` is set to zero which means that only the hyperbolic CFL number `cfl` is considered.
The keyword argument `cfl_parabolic` must be either a `Real` number, corresponding to a constant
parabolic CFL number, or a function of time `t` returning a `Real` number.

By default, the timestep will be adjusted at every step.
For different values of `interval`, the timestep will be adjusted every `interval` steps.
