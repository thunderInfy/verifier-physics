# Docstrings from src/equations/acoustic_perturbation_2d.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: AcousticPerturbationEquations2D (src/equations/acoustic_perturbation_2d.jl, line 50)]
signature: struct AcousticPerturbationEquations2D{RealT <: Real} <:

    AcousticPerturbationEquations2D(v_mean_global, c_mean_global, rho_mean_global)

Acoustic perturbation equations (APE) in two space dimensions. The equations are given by
```math
\begin{aligned}
  \frac{\partial\mathbf{v'}}{\partial t} + \nabla (\bar{\mathbf{v}}\cdot\mathbf{v'})
    + \nabla\left( \frac{\bar{c}^2 \tilde{p}'}{\bar{\rho}} \right) &= 0 \\
  \frac{\partial \tilde{p}'}{\partial t} +
    \nabla\cdot (\bar{\rho} \mathbf{v'} + \bar{\mathbf{v}} \tilde{p}') &= 0.
\end{aligned}
```
The bar ``\bar{(\cdot)}`` indicates time-averaged quantities. The unknowns of the APE are the
perturbed velocities ``\mathbf{v'} = (v_1', v_2')^T`` and the scaled perturbed pressure
``\tilde{p}' = \frac{p'}{\bar{c}^2}``, where ``p'`` denotes the perturbed pressure and the
perturbed variables are defined by ``\phi' = \phi - \bar{\phi}``.

In addition to the unknowns, Trixi.jl currently stores the mean values in the state vector,
i.e. the state vector used internally is given by
```math
\mathbf{u} =
  \begin{pmatrix}
    v_1' \\ v_2' \\ \tilde{p}' \\ \bar{v}_1 \\ \bar{v}_2 \\ \bar{c} \\ \bar{\rho}
  \end{pmatrix}.
```
This affects the implementation and use of these equations in various ways:
* The flux values corresponding to the mean values must be zero.
* The mean values have to be considered when defining initial conditions, boundary conditions or
  source terms.
* [`AnalysisCallback`](@ref) analyzes these variables too.
* Trixi.jl's visualization tools will visualize the mean values by default.

The constructor accepts a 2-tuple `v_mean_global` and scalars `c_mean_global` and `rho_mean_global`
which can be used to make the definition of initial conditions for problems with constant mean flow
more flexible. These values are ignored if the mean values are defined internally in an initial
condition.

The equations are based on the APE-4 system introduced in the following paper:
- Roland Ewert and Wolfgang Schröder (2003)
  Acoustic perturbation equations based on flow decomposition via source filtering
  [DOI: 10.1016/S0021-9991(03)00168-2](https://doi.org/10.1016/S0021-9991(03)00168-2)

[docstring: global_mean_vars (src/equations/acoustic_perturbation_2d.jl, line 113)]
signature: function global_mean_vars(equations::AcousticPerturbationEquations2D)

    global_mean_vars(equations::AcousticPerturbationEquations2D)

Returns the global mean variables stored in `equations`. This makes it easier
to define flexible initial conditions for problems with constant mean flow.

[docstring: initial_condition_constant (src/equations/acoustic_perturbation_2d.jl, line 125)]
signature: function initial_condition_constant(x, t, equations::AcousticPerturbationEquations2D)

    initial_condition_constant(x, t, equations::AcousticPerturbationEquations2D)

A constant initial condition where the state variables are zero and the mean flow is constant.
Uses the global mean values from `equations`.

[docstring: initial_condition_convergence_test (src/equations/acoustic_perturbation_2d.jl, line 139)]
signature: function initial_condition_convergence_test(x, t,

    initial_condition_convergence_test(x, t, equations::AcousticPerturbationEquations2D)

A smooth initial condition used for convergence tests in combination with
[`source_terms_convergence_test`](@ref). Uses the global mean values from `equations`.

[docstring: source_terms_convergence_test (src/equations/acoustic_perturbation_2d.jl, line 173)]
signature: function source_terms_convergence_test(u, x, t,

    source_terms_convergence_test(u, x, t, equations::AcousticPerturbationEquations2D)

Source terms used for convergence tests in combination with
[`initial_condition_convergence_test`](@ref).

References for the method of manufactured solutions (MMS):
- Kambiz Salari and Patrick Knupp (2000)
  Code Verification by the Method of Manufactured Solutions
  [DOI: 10.2172/759450](https://doi.org/10.2172/759450)
- Patrick J. Roache (2002)
  Code Verification by the Method of Manufactured Solutions
  [DOI: 10.1115/1.1436090](https://doi.org/10.1115/1.1436090)

[docstring: initial_condition_gauss (src/equations/acoustic_perturbation_2d.jl, line 202)]
signature: function initial_condition_gauss(x, t, equations::AcousticPerturbationEquations2D)

    initial_condition_gauss(x, t, equations::AcousticPerturbationEquations2D)

A Gaussian pulse in a constant mean flow. Uses the global mean values from `equations`.

[docstring: boundary_condition_wall (src/equations/acoustic_perturbation_2d.jl, line 218)]
signature: function boundary_condition_wall(u_inner, orientation, direction, x, t,

    boundary_condition_wall(u_inner, orientation, direction, x, t, surface_flux_function,
                            equations::AcousticPerturbationEquations2D)

Boundary conditions for a solid wall.

[docstring: boundary_condition_slip_wall (src/equations/acoustic_perturbation_2d.jl, line 254)]
signature: function boundary_condition_slip_wall(u_inner, normal_direction::AbstractVector, x, t,

    boundary_condition_slip_wall(u_inner, normal_direction, x, t, surface_flux_function,
                                 equations::AcousticPerturbationEquations2D)

Use an orthogonal projection of the perturbed velocities to zero out the normal velocity
while retaining the possibility of a tangential velocity in the boundary state.
Further details are available in the paper:
- Marcus Bauer, Jürgen Dierke and Roland Ewert (2011)
  Application of a discontinuous Galerkin method to discretize acoustic perturbation equations
  [DOI: 10.2514/1.J050333](https://doi.org/10.2514/1.J050333)

[docstring: have_constant_speed (src/equations/acoustic_perturbation_2d.jl, line 493)]
signature: @inline have_constant_speed(::AcousticPerturbationEquations2D)

    have_constant_speed(::AcousticPerturbationEquations2D)

Indicates whether the characteristic speeds are constant, i.e., independent of the solution.
Queried in the timestep computation [`StepsizeCallback`](@ref).

The acoustic perturbation equations are in principle linear for **constant** mean flow fields.
However, the mean flow variables are part of the solution vector in
[`AcousticPerturbationEquations2D`](@ref) and only the **global** mean flow variables are constant,
similar to the [`LinearizedEulerEquations2D`](@ref).

Moreover, when coupling to the [`CompressibleEulerEquations2D`](@ref) equations via
[`SemidiscretizationEulerAcoustics`](@ref), the mean field variables are updated
on the fly, see [`EulerAcousticsCouplingCallback`](@ref).

# Returns
- `False()`
