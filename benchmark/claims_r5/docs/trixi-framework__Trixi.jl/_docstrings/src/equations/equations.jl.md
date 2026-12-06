# Docstrings from src/equations/equations.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: eachvariable (src/equations/equations.jl, line 18)]
signature: @inline eachvariable(equations::AbstractEquations)

    eachvariable(equations::AbstractEquations)

Return an iterator over the indices that specify the location in relevant data structures
for the variables in `equations`. In particular, not the variables themselves are returned.

[docstring: get_name (src/equations/equations.jl, line 31)]
signature: get_name(equations::AbstractEquations)

    get_name(equations::AbstractEquations)

Returns the canonical, human-readable name for the given system of equations.

# Examples
```jldoctest
julia> Trixi.get_name(CompressibleEulerEquations1D(1.4))
"CompressibleEulerEquations1D"
```

[docstring: varnames (src/equations/equations.jl, line 43)]
signature: function varnames end

    varnames(conversion_function, equations)

Return the list of variable names when applying `conversion_function` to the
conserved variables associated to `equations`. This function is mainly used
internally to determine output to screen and for IO, e.g., for the
[`AnalysisCallback`](@ref) and the [`SaveSolutionCallback`](@ref).
Common choices of the `conversion_function` are [`cons2cons`](@ref) and
[`cons2prim`](@ref).

[docstring: flux (src/equations/equations.jl, line 112)]
signature: function flux end

    flux(u, orientation_or_normal, equations)

Given the conservative variables `u`, calculate the (physical) flux in Cartesian
direction `orientation::Integer` or in arbitrary direction `normal::AbstractVector`
for the corresponding set of governing `equations`.
`orientation` is `1`, `2`, and `3` for the x-, y-, and z-directions, respectively.

[docstring: flux (src/equations/equations.jl, line 120)]
signature: @inline function flux(u, normal_direction::AbstractVector,

    flux(u, normal_direction::AbstractVector, equations::AbstractEquations{1})

Enables calling `flux` with a non-integer argument `normal_direction` for one-dimensional
equations. Returns the value of `flux(u, 1, equations)` scaled by `normal_direction[1]`.

[docstring: rotate_to_x (src/equations/equations.jl, line 136)]
signature: function rotate_to_x end

    rotate_to_x(u, normal, equations)

Apply the rotation that maps `normal` onto the x-axis to the conservative variables `u`.
This is used by [`FluxRotated`](@ref) to calculate the numerical flux of rotationally
invariant equations in arbitrary normal directions.

See also: [`rotate_from_x`](@ref)

[docstring: rotate_from_x (src/equations/equations.jl, line 147)]
signature: function rotate_from_x end

    rotate_from_x(u, normal, equations)

Apply the rotation that maps the x-axis onto `normal` to the conservative variables `u`.
This is used by [`FluxRotated`](@ref) to calculate the numerical flux of rotationally
invariant equations in arbitrary normal directions.

See also: [`rotate_to_x`](@ref)

[docstring: BoundaryConditionDirichlet (src/equations/equations.jl, line 167)]
signature: struct BoundaryConditionDirichlet{B}

    BoundaryConditionDirichlet(boundary_value_function)

Create a Dirichlet boundary condition that uses the function `boundary_value_function`
to specify the values at the boundary.
This can be used to create a boundary condition that specifies exact boundary values
by passing the exact solution of the equation.
The passed boundary value function will be called with the same arguments as an initial condition function is called, i.e., as
```julia
boundary_value_function(x, t, equations)
```
where `x` specifies the coordinates, `t` is the current time, and `equation` is the corresponding system of equations.

# Examples
```julia
julia> BoundaryConditionDirichlet(initial_condition_convergence_test)
```

[docstring: BoundaryConditionNeumann (src/equations/equations.jl, line 377)]
signature: struct BoundaryConditionNeumann{B}

    BoundaryConditionNeumann(boundary_normal_flux_function)

Similar to `BoundaryConditionDirichlet`, but creates a Neumann boundary condition for parabolic
equations that uses the function `boundary_normal_flux_function` to specify the values of the normal
flux at the boundary.
The passed boundary value function will be called with the same arguments as an initial condition function is called, i.e., as
```julia
boundary_normal_flux_function(x, t, equations)
```
where `x` specifies the coordinates, `t` is the current time, and `equation` is the corresponding system of equations.

[docstring: NonConservativeLocal (src/equations/equations.jl, line 388)]
signature: struct NonConservativeLocal end

    NonConservativeLocal()

Struct used for multiple dispatch on non-conservative flux functions in the format of "local * symmetric".
When the argument `nonconservative_type` is of type `NonConservativeLocal`,
the function returns the local part of the non-conservative term.

[docstring: NonConservativeSymmetric (src/equations/equations.jl, line 397)]
signature: struct NonConservativeSymmetric end

    NonConservativeSymmetric()

Struct used for multiple dispatch on non-conservative flux functions in the format of "local * symmetric".
When the argument `nonconservative_type` is of type `NonConservativeSymmetric`,
the function returns the symmetric part of the non-conservative term.

[docstring: NonConservativeJump (src/equations/equations.jl, line 406)]
signature: struct NonConservativeJump end

    NonConservativeJump()

Struct used for multiple dispatch on non-conservative flux functions in the format of "local * jump".
When the argument `nonconservative_type` is of type `NonConservativeJump`,
the function returns the jump part of the non-conservative term.

[docstring: FluxNonConservative (src/equations/equations.jl, line 417)]
signature: abstract type FluxNonConservative{STRUCTURE} end

    FluxNonConservative{STRUCTURE}

Abstract type for non-conservative fluxes that are composed of a local term and a structured two-point
term. The `STRUCTURE` type parameter should be set to [`NonConservativeSymmetric`](@ref) or
[`NonConservativeJump`](@ref), depending on the structure of the non-conservative term.
The abstract type is required for dispatch on the non-conservative type (symmetric / jump)
for the staggered volume flux computation in `calcflux_fhat!`.

[docstring: have_nonconservative_terms (src/equations/equations.jl, line 429)]
signature: have_nonconservative_terms(::AbstractEquations)

    have_nonconservative_terms(equations)

Trait function determining whether `equations` represent a conservation law
with or without nonconservative terms. Classical conservation laws such as the
[`CompressibleEulerEquations2D`](@ref) do not have nonconservative terms. The
[`IdealGlmMhdEquations2D`](@ref) are an example of equations with nonconservative terms.
The return value will be `True()` or `False()` to allow dispatching on the return type.

[docstring: n_nonconservative_terms (src/equations/equations.jl, line 438)]
signature: function n_nonconservative_terms end

    n_nonconservative_terms(volume_flux_noncons)

Number of nonconservative terms for a particular nonconservative flux. Even for a specific equation,
this number may vary between different nonconservative fluxes.
This function needs to be specialized only if equations with nonconservative terms are
combined with certain solvers (e.g., subcell limiting).

[docstring: combine_conservative_and_nonconservative_fluxes (src/equations/equations.jl, line 474)]
signature: combine_conservative_and_nonconservative_fluxes(flux, ::AbstractEquations)

    Trixi.combine_conservative_and_nonconservative_fluxes(flux, equations)

Trait function indicating whether the given `flux` and `equations` support
fusing the computation of conservative fluxes with nonconservative fluxes.
This is purely a performance optimization for equations with nonconservative
terms (i.e., where `have_nonconservative_terms(equations)` is `Trixi.True()`).
The default value is `Trixi.False()`, i.e., you have to pass a tuple of
numerical fluxes for the conservative and the nonconservative terms, e.g.,
to compute surface terms or the [`VolumeIntegralFluxDifferencing`](@ref).

For some systems and flux implementations, it is cheaper to compute

    flux_noncons(u_ll, u_rr, orientation_or_normal_direction, equations)

and

    flux_noncons(u_rr, u_ll, orientation_or_normal_direction, equations)

together, or to compute conservative and nonconservative flux contributions in
a single fused kernel. In this case, you should set this trait to be `Trixi.True()`
to take advantage of a more efficient implementation. In this case, you have to
define a single method that computes

    flux_cons(u_ll, u_rr, n, equations) + 0.5f0 * flux_noncons(u_ll, u_rr, n, equations)

and

    flux_cons(u_ll, u_rr, n, equations) + 0.5f0 * flux_noncons(u_rr, u_ll, n, equations)

together and returns them as a tuple.
See also the test section `P4estMesh2D with combine_conservative_and_nonconservative_fluxes` in
[Test Performance](https://github.com/trixi-framework/Trixi.jl/blob/main/test/test_performance_specializations_2d.jl).

[docstring: have_constant_speed (src/equations/equations.jl, line 487)]
signature: have_constant_speed(::AbstractEquations)

    have_constant_speed(::AbstractEquations)

Indicates whether the characteristic speeds are constant, i.e., independent of the solution.
Queried in the timestep computation [`StepsizeCallback`](@ref).

This is the default fallback for nonlinear equations.

# Returns
- `False()`

[docstring: nauxvariables (src/equations/equations.jl, line 544)]
signature: @inline nauxvariables(::AbstractEquations)

    nauxvariables(equations)

Number of auxiliary variables of `equations`, stored at every node.
Auxiliary variables vary in space but are constant in time, e.g.,
a prescribed background flow or a variable coefficient. The default is `0`, i.e., no
auxiliary variables.

Equations using auxiliary variables specialize this function and take them as an
additional argument in [`flux`](@ref) and in the numerical fluxes, e.g.,
[code block removed]
Similar patterns are used for source terms etc.

Functions of the conservative variables used for analysis and output also get the
auxiliary variables.
This applies to [`cons2prim`](@ref), [`cons2entropy`](@ref), [`entropy`](@ref),
and the `solution_variables` of the [`SaveSolutionCallback`](@ref) and of plots.
With their default settings, the [`AnalysisCallback`](@ref) requires `cons2entropy`
and the [`SaveSolutionCallback`](@ref) requires `cons2prim` with this signature.

The number of auxiliary variables is a fixed property of the equations: equations with
`nauxvariables(equations) > 0` always use auxiliary variables, and their values have to
be given by the `aux_field` function passed to [`SemidiscretizationHyperbolic`](@ref)
or [`SemidiscretizationHyperbolicParabolic`](@ref).
For equations without auxiliary variables, no `aux_field` must be passed.

In a [`SemidiscretizationHyperbolicParabolic`](@ref), the parabolic equations receive
the same auxiliary variables as the hyperbolic equations right after the solution `u`,
so they must have the same number of auxiliary variables, e.g.,
[code block removed]

Currently, auxiliary variables are only supported with [`DGSEM`](@ref) on a
[`P4estMesh`](@ref) without AMR: for [`SemidiscretizationHyperbolic`](@ref) in 2D
(serial) and 3D (also with MPI), and for [`SemidiscretizationHyperbolicParabolic`](@ref)
in 3D (also with MPI).
On GPUs, only conforming meshes are supported in 3D, and nonconservative terms are only
supported with fluxes combining the conservative and nonconservative parts, see
[`Trixi.combine_conservative_and_nonconservative_fluxes`](@ref).
The boundary conditions [`BoundaryConditionDirichlet`](@ref) and
[`boundary_condition_do_nothing`](@ref) support auxiliary variables, the latter also in
the parabolic terms. In the parabolic terms of [`LaplaceDiffusion3D`](@ref),
[`BoundaryConditionDirichlet`](@ref) and [`BoundaryConditionNeumann`](@ref) support
them as well.
The progress is tracked in https://github.com/trixi-framework/Trixi.jl/issues/3392.

[docstring: eachauxvariable (src/equations/equations.jl, line 553)]
signature: @inline eachauxvariable(equations::AbstractEquations)

    eachauxvariable(equations)

Return an iterator over the indices that specify the location in relevant data structures
for the auxiliary variables in `equations`, see [`nauxvariables`](@ref).
In particular, not the auxiliary variables themselves are returned.

[docstring: auxvarnames (src/equations/equations.jl, line 561)]
signature: auxvarnames(equations::AbstractEquations)

    auxvarnames(equations)

Return the names of the auxiliary variables of `equations` as a tuple of strings, see
[`nauxvariables`](@ref). The default names are `"aux1"`, `"aux2"`, etc.

[docstring: default_analysis_errors (src/equations/equations.jl, line 570)]
signature: default_analysis_errors(::AbstractEquations)

    default_analysis_errors(equations)

Default analysis errors (`:l2_error` and `:linf_error`) used by the
[`AnalysisCallback`](@ref).

[docstring: default_analysis_integrals (src/equations/equations.jl, line 577)]
signature: default_analysis_integrals(::AbstractEquations)

    default_analysis_integrals(equations)

Default analysis integrals used by the [`AnalysisCallback`](@ref).

[docstring: cons2cons (src/equations/equations.jl, line 586)]
signature: @inline cons2cons(u, ::AbstractEquations)

    cons2cons(u, equations)
    cons2cons(u, aux, equations)

Return the conserved variables `u`. While this function is as trivial as `identity`,
it is also as useful.

[docstring: cons2prim (src/equations/equations.jl, line 603)]
signature: function cons2prim end

    cons2prim(u, equations)
    cons2prim(u, aux, equations)

Convert the conserved variables `u` to the primitive variables for a given set of
`equations`. `u` is a vector type of the correct length `nvariables(equations)`.
For equations with auxiliary variables (see [`nauxvariables`](@ref)),
the auxiliary variables `aux` at the same node are passed as well.
Notice the function doesn't include any error checks for the purpose of efficiency,
so please make sure your input is correct.
The inverse conversion is performed by [`prim2cons`](@ref).

[docstring: prim2cons (src/equations/equations.jl, line 614)]
signature: function prim2cons end

    prim2cons(u, equations)

Convert the primitive variables `u` to the conserved variables for a given set of
`equations`. `u` is a vector type of the correct length `nvariables(equations)`.
Notice the function doesn't include any error checks for the purpose of efficiency,
so please make sure your input is correct.
The inverse conversion is performed by [`cons2prim`](@ref).

[docstring: velocity (src/equations/equations.jl, line 630)]
signature: function velocity end

    velocity(u, equations)

Return the velocity vector corresponding to the equations, e.g., fluid velocity for
Euler's equations. The velocity in certain orientation or normal direction (scalar) can be computed
with `velocity(u, orientation, equations)` or `velocity(u, normal_direction, equations)`
respectively. The `velocity(u, normal_direction, equations)` function calls
`velocity(u, equations)` to compute the velocity vector and then normal vector, thus allowing
a general function to be written for the AbstractEquations type. However, the
`velocity(u, orientation, equations)` is written for each equation separately to ensure
only the velocity in the desired direction (orientation) is computed.
`u` is a vector of the conserved variables at a single node, i.e., a vector
of the correct length `nvariables(equations)`.

[docstring: entropy (src/equations/equations.jl, line 659)]
signature: function entropy end

    entropy(u, equations)
    entropy(u, aux, equations)

Return the chosen entropy of the conserved variables `u` for a given set of
`equations`.

`u` is a vector of the conserved variables at a single node, i.e., a vector
of the correct length `nvariables(equations)`.
For equations with auxiliary variables (see [`nauxvariables`](@ref)),
the auxiliary variables `aux` at the same node are passed as well.

[docstring: cons2entropy (src/equations/equations.jl, line 675)]
signature: function cons2entropy end

    cons2entropy(u, equations)
    cons2entropy(u, aux, equations)

Convert the conserved variables `u` to the entropy variables for a given set of
`equations` with chosen standard [`entropy`](@ref).

`u` is a vector type of the correct length `nvariables(equations)`.
For equations with auxiliary variables (see [`nauxvariables`](@ref)),
the auxiliary variables `aux` at the same node are passed as well.
Notice the function doesn't include any error checks for the purpose of efficiency,
so please make sure your input is correct.
The inverse conversion is performed by [`entropy2cons`](@ref).

[docstring: entropy2cons (src/equations/equations.jl, line 687)]
signature: function entropy2cons end

    entropy2cons(w, equations)

Convert the entropy variables `w` based on a standard [`entropy`](@ref) to the
conserved variables for a given set of `equations`.
`u` is a vector type of the correct length `nvariables(equations)`.
Notice the function doesn't include any error checks for the purpose of efficiency,
so please make sure your input is correct.
The inverse conversion is performed by [`cons2entropy`](@ref).

[docstring: energy_total (src/equations/equations.jl, line 698)]
signature: function energy_total end

    energy_total(u, equations)

Return the total energy of the conserved variables `u` for a given set of
`equations`, e.g., the [`CompressibleEulerEquations2D`](@ref).

`u` is a vector of the conserved variables at a single node, i.e., a vector
of the correct length `nvariables(equations)`.

[docstring: energy_kinetic (src/equations/equations.jl, line 709)]
signature: function energy_kinetic end

    energy_kinetic(u, equations)

Return the kinetic energy of the conserved variables `u` for a given set of
`equations`, e.g., the [`CompressibleEulerEquations2D`](@ref).

`u` is a vector of the conserved variables at a single node, i.e., a vector
of the correct length `nvariables(equations)`.

[docstring: energy_internal (src/equations/equations.jl, line 720)]
signature: function energy_internal end

    energy_internal(u, equations)

Return the internal energy of the conserved variables `u` for a given set of
`equations`, e.g., the [`CompressibleEulerEquations2D`](@ref).

`u` is a vector of the conserved variables at a single node, i.e., a vector
of the correct length `nvariables(equations)`.

[docstring: density (src/equations/equations.jl, line 731)]
signature: function density end

    density(u, equations)

Return the density associated to the conserved variables `u` for a given set of
`equations`, e.g., the [`CompressibleEulerEquations2D`](@ref).

`u` is a vector of the conserved variables at a single node, i.e., a vector
of the correct length `nvariables(equations)`.

[docstring: pressure (src/equations/equations.jl, line 742)]
signature: function pressure end

    pressure(u, equations)

Return the pressure associated to the conserved variables `u` for a given set of
`equations`, e.g., the [`CompressibleEulerEquations2D`](@ref).

`u` is a vector of the conserved variables at a single node, i.e., a vector
of the correct length `nvariables(equations)`.

[docstring: density_pressure (src/equations/equations.jl, line 764)]
signature: function density_pressure end

    density_pressure(u, equations)

Return the product of the [`density`](@ref) and the [`pressure`](@ref)
associated to the conserved variables `u` for a given set of
`equations`, e.g., the [`CompressibleEulerEquations2D`](@ref).
This can be useful, e.g., as a variable for (shock-capturing or AMR)
indicators as it combines two variables which must stay positive into one.

Furthermore, this implementation is for media which are described by an
ideal gas law alike equation of state more efficient than
computing [`pressure(u, equations)`](@ref) first and then multiplying with the density.
This is due to the fact that in computation of the pressure,
the kinetic energy needs to be computed, which usually involves
**division** of the squared momenta by the density.
This operation can be avoided!

`u` is a vector of the conserved variables at a single node, i.e., a vector
of the correct length `nvariables(equations)`.

[docstring: waterheight (src/equations/equations.jl, line 780)]
signature: function waterheight end

    waterheight(u, equations)

Return the water height associated to the conserved variables `u` for a given set of
`equations`.

`u` is a vector of the conserved variables at a single node, i.e., a vector
of the correct length `nvariables(equations)`.

!!! note
    This function is defined in Trixi.jl to have a common interface for the
    methods implemented in the subpackages [TrixiAtmo.jl](https://github.com/trixi-framework/TrixiAtmo.jl)
    and [TrixiShallowWater.jl](https://github.com/trixi-framework/TrixiShallowWater.jl).

[docstring: waterheight_pressure (src/equations/equations.jl, line 797)]
signature: function waterheight_pressure end

    waterheight_pressure(u, equations)

Return the product of the [`waterheight`](@ref) and the [`pressure`](@ref)
associated to the conserved variables `u` for a given set of
`equations`.

`u` is a vector of the conserved variables at a single node, i.e., a vector
of the correct length `nvariables(equations)`.

!!! note
    This function is defined in Trixi.jl to have a common interface for the
    methods implemented in the subpackages [TrixiAtmo.jl](https://github.com/trixi-framework/TrixiAtmo.jl)
    and [TrixiShallowWater.jl](https://github.com/trixi-framework/TrixiShallowWater.jl).

[docstring: lake_at_rest_error (src/equations/equations.jl, line 809)]
signature: function lake_at_rest_error end

    lake_at_rest_error(u, equations)

Calculate the point-wise error for the lake-at-rest steady state solution.

!!! note
    This function is defined in Trixi.jl to have a common interface for the
    methods implemented in the subpackages [TrixiAtmo.jl](https://github.com/trixi-framework/TrixiAtmo.jl)
    and [TrixiShallowWater.jl](https://github.com/trixi-framework/TrixiShallowWater.jl).

[docstring: eachcomponent (src/equations/equations.jl, line 890)]
signature: @inline function eachcomponent(equations::AbstractCompressibleEulerMulticomponentEquations)

    eachcomponent(equations::AbstractCompressibleEulerMulticomponentEquations)

Return an iterator over the indices that specify the location in relevant data structures
for the components in `AbstractCompressibleEulerMulticomponentEquations`.
In particular, not the components themselves are returned.

[docstring: eachcomponent (src/equations/equations.jl, line 930)]
signature: @inline function eachcomponent(equations::AbstractIdealGlmMhdMulticomponentEquations)

    eachcomponent(equations::AbstractIdealGlmMhdMulticomponentEquations)

Return an iterator over the indices that specify the location in relevant data structures
for the components in `AbstractIdealGlmMhdMulticomponentEquations`.
In particular, not the components themselves are returned.

[docstring: eachcomponent (src/equations/equations.jl, line 951)]
signature: @inline function eachcomponent(equations::AbstractIdealGlmMhdMultiIonEquations)

    eachcomponent(equations::AbstractIdealGlmMhdMultiIonEquations)

Return an iterator over the indices that specify the location in relevant data structures
for the components in `AbstractIdealGlmMhdMultiIonEquations`.
In particular, not the components themselves are returned.
